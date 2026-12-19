"""Run alternating field trials and keep every assignment, including failed runs."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from time import monotonic
from uuid import uuid4

from claim_cases import DEV, HOLDOUT
from eval_field_cases import PACKETS, PLAYBOOKS, PROMPTS, record_bytes, trial
from grade_claims import grade, scores
from pi_runner import SKILL
from route_evidence import SkillSnapshot


def assignments(cases, arms, repeats):
    for index in range(1, repeats + 1):
        for case in cases:
            for arm in arms if index % 2 else reversed(arms):
                yield f"{case}-{arm}-{index:03d}", case, arm


REQUIRED = {
    "selection": {"Transitions"},
    "interruption": {"Transitions", "Recovery", "Evidence"},
    "admission": {"Release checks"},
}


def missing_delivery(result, required_reference=None):
    """Keep the complete-file claim separate from the minimum instructions."""
    if not result.get("valid"):
        return ["unverified run"]
    missing = sorted(REQUIRED.get(result["case"], set()) - result["instructions"].keys())
    if required_reference and PLAYBOOKS[result["case"]]:
        files = {name for _, name in result["references"]} | set(result.get("included_references", []))
        if required_reference not in files:
            missing.append(required_reference)
    return missing


def receipt_matches(result, plan, name, case, arm):
    digest = plan["snapshots"][arm] if PLAYBOOKS[case] else None
    return (result.get("run_id") == plan["run_id"] and result.get("assignment") == name and result.get("case") == case
            and result.get("arm") == arm and result.get("harness") == plan["harness"]
            and result.get("record_sha256") == plan["records"][case]
            and result.get("skill_snapshot") == digest and result.get("request") == plan["requests"][case]
            and all(result.get(key) is True for key in
                    ("expected_input", "completed", "record_read", "scope_preserved")))


def rubric_digest(case):
    return sha256(json.dumps(asdict(PACKETS[case]), sort_keys=True).encode()).hexdigest()


def summarize(output, plan):
    totals = {}
    for name, case, arm in plan["assignments"]:
        counts = totals.setdefault(f"{arm}/{case}", Counter())
        counts["assigned"] += 1
        path = output / f"{name}.json"
        exists = path.is_file()
        result = json.loads(path.read_text()) if exists else {}
        verified = result.get("valid") and receipt_matches(result, plan, name, case, arm)
        if case in PACKETS:
            if plan["rubrics"][case] != rubric_digest(case):
                raise ValueError(f"Claim rubric changed for {case}")
            counts.update(scores(PACKETS[case], result if verified else {}))
        if not verified:
            counts["unverified" if exists else "interrupted"] += 1
            continue
        counts["complete"] += 1
        if PLAYBOOKS[case]:
            for score in ("first_action", "tolerant"):
                verdict = result["routing"][score]
                counts[score] += verdict == "pass"
                counts[score + "_miss"] += verdict == "miss"
                counts[score + "_unknown"] += verdict == "unknown"
            if case in REQUIRED or plan.get("require_reference"):
                counts["delivered"] += not missing_delivery(result, plan.get("require_reference"))
        for metric in ("input_tokens", "output_tokens", "cache_read_tokens", "seconds"):
            counts[metric] += result[metric]
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("cases", nargs="*")
    parser.add_argument("--claims", choices=("dev", "holdout"), help="Run all claim packets in one split")
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--skill", type=Path, default=SKILL)
    parser.add_argument("--harness", choices=("pi", "pi-pro", "opencode"), default="pi")
    parser.add_argument("--repeat", type=int, default=10)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--require-reference", help="Require complete delivery of this reference on invoked cases")
    args = parser.parse_args()
    if args.claims:
        if args.cases:
            parser.error("Choose named cases or --claims")
        args.cases = ["audit-" + name for name in (DEV if args.claims == "dev" else HOLDOUT)]
    if not args.cases or set(args.cases) - PLAYBOOKS.keys():
        parser.error("Choose from " + ", ".join(PLAYBOOKS))
    if min(args.repeat, args.workers) < 1 or len(set(args.cases)) != len(args.cases):
        parser.error("Use positive counts and unique case names")
    if args.require_reference and not any(PLAYBOOKS[c] for c in args.cases):
        parser.error("A no-invocation control cannot verify reference delivery")
    output = args.output.resolve()
    entries = {}
    if args.baseline:
        entries["base"] = args.baseline
    entries["candidate"] = args.skill
    if any(output.is_relative_to(entry.resolve().parent) for entry in entries.values()):
        parser.error("Use an output directory outside the skills under test")
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    snapshots = {}
    for arm, entry in entries.items():
        frozen = output / arm / "SKILL.md"
        shutil.copytree(entry.resolve().parent, frozen.parent)
        entries[arm] = frozen
        snapshots[arm] = SkillSnapshot.load(frozen).digest
    jobs = list(assignments(args.cases, list(entries), args.repeat))
    records = {case: sha256(record_bytes(case)).hexdigest()
               for case in args.cases}
    plan = {"run_id": uuid4().hex, "harness": args.harness, "snapshots": snapshots, "assignments": jobs,
            "require_reference": args.require_reference, "records": records,
            "rubrics": {case: rubric_digest(case) for case in args.cases if case in PACKETS},
            "requests": {case: PROMPTS[case] for case in args.cases}}
    (output / "plan.json").write_text(json.dumps(plan, indent=2))

    def execute(job):
        name, case, arm = job
        start = monotonic()
        try:
            with TemporaryDirectory(prefix="bstack-field-") as tmp:
                result = trial(case, Path(tmp), entries[arm], args.harness)
            result.update(run_id=plan["run_id"], assignment=name, arm=arm)
            valid = receipt_matches(result, plan, name, case, arm)
        except Exception as error:
            # Provider errors can contain request headers or environment data.
            result = {"error": type(error).__name__}
            valid = False
        result.update(seconds=round(monotonic() - start, 3), valid=valid, arm=arm)
        if case in PACKETS and valid:
            result["judgment"] = grade(PACKETS[case], result["answer"])
        result["missing"] = missing_delivery(result, args.require_reference)
        pending = output / f"{name}.tmp"
        pending.write_text(json.dumps(result, indent=2))
        pending.replace(output / f"{name}.json")
        print(name, "complete" if valid else "unverified", flush=True)
        return valid and (arm == "base" or not result["missing"])

    with ThreadPoolExecutor(args.workers) as pool:
        outcomes = list(pool.map(execute, jobs))
    summary = json.dumps(summarize(output, plan), indent=2)
    (output / "summary.json").write_text(summary)
    print(summary)
    if not all(outcomes):
        raise SystemExit("Unverified assignments or missing candidate instructions. Inspect the receipts.")


if __name__ == "__main__":
    main()

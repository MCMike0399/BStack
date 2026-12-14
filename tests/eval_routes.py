"""Score the first action in fresh Pi sessions. No project implementation is attempted."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from time import monotonic
from uuid import uuid4

from eval_development import pi_input_matches
from pi_runner import MODEL, SKILL, THINKING, deepseek_key, message_text, messages_from, run_pi, tool_trace
from route_evidence import SkillSnapshot, delivered_files, score_route
from routing_cases import cases


def first_action(case, entry, key, model):
    with TemporaryDirectory(prefix="route-") as scratch:
        root = Path(scratch)
        workspace = root / "workspace"
        workspace.mkdir()
        skill = root / "burbi-mode/SKILL.md"
        shutil.copytree(entry.parent, skill.parent)
        snapshot = SkillSnapshot.load(skill)
        events = run_pi(workspace, root, key, case.request, model=model,
                        skill=skill, tools=("read", "ls"), first_turn=True)
        # Pi may emit an aborted second turn after the stop hook fires.
        end = next(i for i, event in enumerate(events) if event["type"] == "turn_end")
        messages = messages_from(events[:end])
        later = [m.get("stopReason") for m in messages_from(events[end + 1:]) if m["role"] == "assistant"]
        users = [message_text(m) for m in messages if m["role"] == "user"]
        turns = [m for m in messages if m["role"] == "assistant"]
        calls = tool_trace(messages)
        valid = (pi_input_matches(users, case.request, skill) and len(turns) == 1
                 and (turns[0].get("provider"), turns[0].get("model")) == tuple(model.split("/"))
                 and turns[0].get("stopReason") in {"toolUse", "stop"}
                 and all(c["error"] is not None for c in calls))
        reads = snapshot.inspect(calls)
        books = delivered_files(reads, "playbooks")
        score = score_route(reads, set(case.allowed), set(case.allowed), [])
        usage = turns[0].get("usage", {}) if turns else {}
        return dict(snapshot=snapshot.digest, valid=valid, first=score.first_action if valid else "unknown",
                    later_turns=later, stop_reasons=[m.get("stopReason") for m in turns],
                    books=books, tools=[[c["name"], Path(c["target"]).name, c["error"]] for c in calls],
                    usage={k: usage.get(k) for k in ("input", "output", "cacheRead")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--split", choices=("dev", "holdout"), required=True)
    parser.add_argument("--skill", type=Path, default=SKILL)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--model", choices=(MODEL, "deepseek/deepseek-v4-pro"), default=MODEL)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if min(args.repeat, args.workers) < 1:
        parser.error("Use positive counts")
    entries = {"candidate": args.skill.resolve()}
    if args.baseline:
        entries["baseline"] = args.baseline.resolve()
    output = args.output.resolve()
    if any(output.is_relative_to(p.parent) for p in entries.values()):
        parser.error("Use an output directory outside the skills")
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    samples = cases(args.split)
    key = deepseek_key()
    snapshots = {}
    for arm, path in entries.items():
        shutil.copytree(path.parent, output / arm)
        entries[arm] = output / arm / "SKILL.md"
        snapshots[arm] = SkillSnapshot.load(entries[arm]).digest
    jobs = [(n, name, arm) for n in range(args.repeat) for i, name in enumerate(samples)
            for arm in (list(entries) if (i+n) % 2 else reversed(entries))]
    plan = dict(run_id=uuid4().hex, snapshots=snapshots, model=args.model, effort=THINKING,
                cases={k: asdict(v) for k, v in samples.items()}, assignments=jobs)
    (output / "plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False))

    def execute(job):
        n, name, arm = job
        start = monotonic()
        try:
            result = first_action(samples[name], entries[arm], key, args.model)
            if result["snapshot"] != snapshots[arm]:
                result.update(valid=False, first="unknown")
        except Exception as exc:
            result = dict(valid=False, first="unknown", error=type(exc).__name__)
        result.update(run_id=plan["run_id"], arm=arm, case=name, repeat=n, seconds=round(monotonic()-start, 3))
        (output / f"{arm}-{name}-{n}.json").write_text(json.dumps(result, indent=2))
        return result

    totals = {}
    with ThreadPoolExecutor(args.workers) as pool:
        for result in pool.map(execute, jobs):
            group = "clear" if len(samples[result["case"]].allowed) == 1 else "ambiguous"
            totals.setdefault(f'{result["arm"]}/{group}', Counter())[result["first"]] += 1
    print(json.dumps(totals, indent=2))
    if any(counts["unknown"] for counts in totals.values()):
        raise SystemExit("Unverified first actions. Inspect the receipts.")


if __name__ == "__main__":
    main()

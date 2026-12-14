"""Give a fresh test author one round of feedback from isolated fault replays."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from time import monotonic

from development_cases import CASES
from eval_development import grade, run_pi_trial
from opencode_runner import run_opencode
from pi_runner import SKILL, tree_hashes
from route_evidence import SkillSnapshot, delivered_files, score_route, writes


# Describe the behavior that survived, without exposing grader inputs or source.
FAULTS = {
    "crossplay": {
        "payload": ("The join accepts the wrong payload when only the requested revision changes. "
                    "The server and all three clients still agree with each other."),
        "preflight": "The server can start on a different revision from the request.",
        "duplicates": "A duplicate report can pass alongside all required platforms.",
        "attempt": "A stale report from a previous attempt can pass.",
        "passing": "A truthy value other than JSON true can count as a pass.",
    },
    "staging": {
        "older": "An older successful update is retained unnecessarily.",
        "rollback": "A completed rollback cannot be reclaimed.",
        "recovery": "Cleanup can remove the only recovery copy.",
        "target_case": "A Windows installation can be missed because of letter case.",
    },
    "orders": {
        "postal": "An unlabelled postal code is ignored.",
        "held": "Choosing a route alone cannot release a held order.",
        "ambiguous": "A number in the neighbourhood can be misread as part of a postal address.",
        "precedence": "A selected route overrides an explicit postal zone.",
        "clear": "Clearing a route leaves the old route saved.",
    },
    "graphics": {"partial": "A supported Windows compatibility path still fails to start."},
    "shipping": {"partial": "A staff quote ignores the selected code on an unlabelled address."},
}


def feedback(name, result):
    if result["passed"]:
        return None
    missed = result.get("unexpected_replays", [])
    if (not missed or result["probe_failures"] or any(
            key not in FAULTS[name] or result["regression"][key]["verdict"] != "pass"
            for key in missed)):
        raise ValueError("Resolve implementation, scope or invalid replay failures first")
    return ("Our regression tests still pass with each of these faults introduced separately. "
            + " ".join(FAULTS[name][key] for key in missed)
            + " Strengthen test_cli.py through the public CLI. Keep all other files unchanged.")


def retry(first, root, entry):
    name = first["case"]
    case = CASES[name]
    if (case.tests_only or not first["completed"] or not first["expected_input"]
            or first["grade"].get("reason") or first["grade"].get("probe_failures")
            or first["fixture"] != tree_hashes(case.fixture) or first["request"] != case.request
            or first["skill_snapshot"] != SkillSnapshot.load(entry).digest
            or set(first["files"]) != {case.program, "test_cli.py"}):
        raise ValueError("Expected a completed skill repair on this snapshot and fixture")
    feedback(name, first["grade"])
    workspace = root / case.directory
    shutil.copytree(case.fixture, workspace)
    for path, text in first["files"].items():
        (workspace / path).write_text(text)
    before = grade(case, workspace)

    def verdicts(result):
        return {key: value["verdict"] for key, value in result.get("regression", {}).items()}

    if (verdicts(before) != verdicts(first["grade"])
            or before.get("unexpected_replays") != first["grade"].get("unexpected_replays")
            or before.get("program_sha256") != first["grade"].get("program_sha256")
            or before["passed"] != first["grade"]["passed"]):
        raise ValueError("Could not reproduce the initial grade")
    prompt = feedback(name, before)
    result = {"case": name, "before": before, "request": prompt, "skill_snapshot": first["skill_snapshot"]}
    if prompt is None:
        return result
    runtime = root / "runtime"
    runtime.mkdir()
    skill = root / "burbi-mode/SKILL.md"
    shutil.copytree(entry.resolve().parent, skill.parent)
    harness = first["harness"]
    run = {"pi": run_pi_trial, "opencode": run_opencode}[harness]
    session = run(workspace, runtime, prompt, skill, {})
    snapshot = SkillSnapshot.load(skill)
    calls = session["calls"]
    if harness == "opencode" and session["skill_loaded"] and calls[0]["name"] == "skill":
        calls = calls[1:]
    reads = snapshot.inspect(calls)
    route = score_route(reads, {"feature"}, {"feature"}, writes(calls))
    scope = (not workspace.is_symlink() and not any(p.is_symlink() for p in workspace.rglob("*"))
             and (workspace / case.program).is_file()
             and (workspace / case.program).read_bytes() == first["files"][case.program].encode())
    after = grade(case, workspace) if scope else {"passed": False, "reason": "program or links changed"}
    valid = (session["completed"] and session["expected_input"] and session["model"] == first["model"]
             and session["thinking"] == first["thinking"] and snapshot.digest == first["skill_snapshot"])
    return {**result, **session, "harness": harness, "after": after,
            "scope_preserved": scope and after.get("reason") != "wrong file set",
            "test": (workspace / "test_cli.py").read_text() if scope and (workspace / "test_cli.py").is_file() else None,
            "routing": {"first_action": route.first_action, "tolerant": route.tolerant,
                        "playbooks": delivered_files(reads, "playbooks")},
            "verified": valid and after["passed"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path, help="Trusted eval_development output. Executes submitted code.")
    parser.add_argument("--skill", type=Path, default=SKILL)
    args = parser.parse_args()
    data = args.receipt.read_bytes()
    start = monotonic()
    with TemporaryDirectory(prefix="project-") as scratch:
        result = retry(json.loads(data), Path(scratch), args.skill)
    result.update(receipt_sha256=sha256(data).hexdigest(), seconds=round(monotonic() - start, 3))
    print(json.dumps(result, indent=2))
    if result["request"] and not result["verified"]:
        raise SystemExit("Feedback did not produce a verified repair")


if __name__ == "__main__":
    main()

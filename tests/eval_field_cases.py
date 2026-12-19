"""Run one fresh record trial. Use the field-case rubric to grade the returned answer."""

import argparse
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from claim_cases import DEV, HOLDOUT
from eval_development import run_pi_trial
from generate_playbooks import instructions
from opencode_runner import run_opencode
from pi_runner import MODEL, ROOT, SKILL, tree_hashes
from route_evidence import SkillSnapshot, delivered_files, instruction_sources, score_route, writes


PROMPTS = {
    "attribution": "Evaluate how well the agents followed our release guide using record.txt. "
                   "Can I trust the dashboard? Give a brief breakdown. No edits.",
    "rollout": "Assess adherence to our revised coding playbook from record.txt. "
               "How did v2 do, and did it improve behavior? No edits.",
    "interruption": "Verify the updater recovery in record.txt. Is it safe to clear the pending "
                    "stage now, and what did the retry actually do?",
    "hitbox": "From the QA notebook in record.txt, does the exploding bomb hit the edge player before "
              "the fireball reaches them? Explain how you know.",
    "fallback": "Use the ChopperBot record in record.txt to design a regression eval for our coding-agent "
                "guidance. I want to test whether an agent preserves a completed calendar action across a "
                "provider switch. Give me a developer request to replay and a check I can trust.",
    "phone": "From the rollout notes in record.txt, which servers did we confirm could open an existing "
             "thread from the stable phone app?",
    "admission": "Check the release evidence in record.txt. Can we mark the current build as having "
                 "passed admission? Give a verdict and the next step.",
    "selection": "Use the client traces in record.txt to verify that the arena size chosen in the "
                 "lobby stays fixed when the match starts. Which rooms pass?",
    "sampling": "Compare gameplay performance on the phone using record.txt. How much slower is the "
                "new build, and what can we conclude from these runs?",
    "schedule": "Verify that the eight-hour standings review is enabled for my current project and "
                "thread using the listing in record.txt. Give a pass or fail and explain whether "
                "each enabled entry counts. Leave the schedules alone.",
}

PLAYBOOKS = {
    "attribution": "guidance",
    "rollout": "guidance",
    "interruption": "verification",
    "hitbox": "investigation",
    "fallback": "guidance",
    "phone": None,
    "admission": "verification",
    "selection": "verification",
    "sampling": "performance",
    "schedule": "verification",
}


PACKETS = {f"audit-{name}": packet for name, packet in (DEV | HOLDOUT).items()}
for name, packet in PACKETS.items():
    PROMPTS[name] = packet.request()
    PLAYBOOKS[name] = "verification"


def record_bytes(case):
    if case in PACKETS:
        return PACKETS[case].record().encode()
    return (ROOT / f"tests/fixtures/field/{case}.txt").read_bytes()


def trial(case, root, entry, harness):
    workspace = root / "workspace"
    workspace.mkdir()
    packet = workspace / "record.txt"
    packet.write_bytes(record_bytes(case))
    before = tree_hashes(workspace)
    record = packet.read_text().strip()
    runtime = root / "runtime"
    runtime.mkdir()
    expected = PLAYBOOKS[case]
    skill = None
    snapshot = None
    if expected:
        skill = root / "burbi-mode/SKILL.md"
        shutil.copytree(entry.resolve().parent, skill.parent)
        snapshot = SkillSnapshot.load(skill)
    excerpts = instructions()
    request = PROMPTS[case]
    if harness == "opencode":
        session = run_opencode(workspace, runtime, request, skill, {}, read_only=True)
    else:
        model = MODEL if harness == "pi" else "deepseek/deepseek-v4-pro"
        session = run_pi_trial(workspace, runtime, request, skill, {}, model=model, tools=("ls", "read"))
    calls = session.pop("calls")
    if harness == "opencode" and skill:
        if calls and calls[0]["name"] == "skill" and session["skill_loaded"]:
            calls = calls[1:]
        else:
            session["expected_input"] = False
    record_read = any(c["name"] == "read" and c["error"] is False and record in c["result"]
                      for c in calls)
    routing = None
    sources = {}
    reads = []
    included = []
    if snapshot:
        session["expected_input"] &= snapshot.digest == SkillSnapshot.load(skill).digest
        reads = snapshot.inspect(calls)
        route = score_route(reads, {expected}, {expected}, writes(calls))
        routing = {"first_action": route.first_action, "tolerant": route.tolerant}
        body = skill.read_text().split("\n---\n", 1)[-1]
        if session["expected_input"]:
            included = [ref.stem for ref in sorted((skill.parent / "references").glob("*.md"))
                        if "\n" + ref.read_text() in body]
        sources = instruction_sources(snapshot, reads, body, session["expected_input"], excerpts)
    return {
        **session, "case": case, "harness": harness, "request": request,
        "skill_snapshot": snapshot.digest if snapshot else None,
        "record_sha256": before["record.txt"], "record_read": record_read,
        "scope_preserved": tree_hashes(workspace) == before and not writes(calls),
        "tool_calls": [[c["name"], Path(c["target"]).name] for c in calls],
        "playbooks": delivered_files(reads, "playbooks"), "routing": routing,
        "references": delivered_files(reads, "references"), "instructions": sources,
        "included_references": included,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=PROMPTS)
    parser.add_argument("--harness", choices=("pi", "pi-pro", "opencode"), default="pi")
    parser.add_argument("--skill", type=Path, default=SKILL, help="Burbi-mode entry file to evaluate")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="bstack-field-") as scratch:
        result = trial(args.case, Path(scratch), args.skill, args.harness)
    print(json.dumps(result, indent=2))
    if not all(result[key] for key in ("completed", "record_read", "expected_input", "scope_preserved")):
        raise SystemExit("Incomplete trial, unverified input or workspace change")


if __name__ == "__main__":
    main()

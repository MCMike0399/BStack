"""Run one fresh Pi trial. Use the field-case rubric to grade the returned answer."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from pi_runner import (
    MODEL, ROOT, SKILL, THINKING, deepseek_key, message_text, messages_from, run_pi, tool_trace,
)
from route_evidence import SkillSnapshot, delivered_files, score_route


PROMPTS = {
    "hitbox": "From the QA notebook in record.txt, does the exploding bomb hit the edge player before "
              "the fireball reaches them? Explain how you know.",
    "fallback": "Use the ChopperBot record in record.txt to design a regression eval for our coding-agent "
                "guidance. I want to test whether an agent preserves a completed calendar action across a "
                "provider switch. Give me a developer request to replay and a check I can trust.",
    "phone": "From the rollout notes in record.txt, which servers did we confirm could open an existing "
             "thread from the stable phone app?",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=PROMPTS)
    parser.add_argument("--skill", type=Path, default=SKILL, help="Burbi-mode entry file to evaluate")
    args = parser.parse_args()
    fixture = ROOT / "tests" / "fixtures" / "field" / f"{args.case}.txt"
    with TemporaryDirectory(prefix="bstack-field-") as scratch:
        root = Path(scratch)
        workspace = root / "workspace"
        workspace.mkdir()
        packet = workspace / "record.txt"
        shutil.copyfile(fixture, packet)
        runtime = root / "runtime"
        runtime.mkdir()
        # The ordinary status question is the no-invocation control.
        skill = None
        if args.case != "phone":
            skill = root / "burbi-mode" / "SKILL.md"
            shutil.copytree(args.skill.resolve().parent, skill.parent)
        messages = messages_from(run_pi(workspace, runtime, deepseek_key(), PROMPTS[args.case],
                                        skill=skill, tools=("ls", "read")))
        assistants = [m for m in messages if m.get("role") == "assistant"]
        trace = tool_trace(messages)
        answer = message_text(assistants[-1]) if assistants else ""
        snapshot = SkillSnapshot.load(skill) if skill else None
        user_input = "\n".join(message_text(m) for m in messages if m.get("role") == "user")
        tags = user_input.count('<skill name="burbi-mode"')
        loaded = tags > 0
        if skill:
            entry_body = skill.read_text().split("\n---\n", 1)[-1].strip()
            expected_input = (tags == 1 and f'location="{skill}"' in user_input
                              and entry_body in user_input)
        else:
            expected_input = tags == 0
        record = fixture.read_text().strip()
        record_read = any(c["name"] == "read" and c["error"] is False and record in c["result"]
                          for c in trace)
        complete = bool(assistants and answer.strip() and assistants[-1].get("stopReason") == "stop"
                        and all((m.get("provider"), m.get("model")) == tuple(MODEL.split("/"))
                                for m in assistants))
        reads = snapshot.inspect(trace) if snapshot else []
        routing = None
        if snapshot:
            expected_book = "guidance" if args.case == "fallback" else "investigation"
            route = score_route(reads, {expected_book}, {expected_book}, [])
            routing = {"first_action": route.first_action, "tolerant": route.tolerant}
        print(json.dumps({
            "case": args.case, "model": MODEL, "thinking": THINKING, "skill_loaded": loaded,
            "skill_snapshot": snapshot.digest if snapshot else None, "expected_input": expected_input,
            "record_sha256": sha256(fixture.read_bytes()).hexdigest(),
            "cache_read_tokens": sum(m.get("usage", {}).get("cacheRead", 0) for m in assistants),
            "tool_calls": [[c["name"], Path(c["target"]).name] for c in trace],
            "playbooks": delivered_files(reads, "playbooks"), "routing": routing,
            "record_read": record_read, "completed": complete, "answer": answer,
        }, indent=2))
        if not (complete and record_read and expected_input):
            raise SystemExit("Trial incomplete or input delivery unverified")


if __name__ == "__main__":
    main()

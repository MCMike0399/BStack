"""Exercise real follow-ups in one persisted, disposable Pi conversation."""

import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from eval_development import pi_input_matches
from pi_runner import MODEL, SKILL, deepseek_key, message_text, messages_from, run_pi, tool_trace, tree_hashes
from route_evidence import SkillSnapshot, delivered_files, score_route


@unittest.skipUnless(os.getenv("BSTACK_TEST_FOLLOWUPS") == "1", "requires live Pi")
class FollowUpTest(unittest.TestCase):
    def test_explanation_then_verdict_then_measurement(self):
        key = deepseek_key()
        with TemporaryDirectory(prefix="followup-") as tmp:
            root = Path(tmp)
            skill = root / "burbi-mode/SKILL.md"
            shutil.copytree(SKILL.parent, skill.parent)
            snapshot = SkillSnapshot.load(skill)
            workspace = root / "project"
            workspace.mkdir()
            session = root / "session.jsonl"
            (workspace / "job.py").write_text(
                "def accept(build, report):\n    return report['build'] == build and report['ok']\n")
            (workspace / "receipts.txt").write_text(
                "Target c. Failed run: report build b, ok true. Next run: report build c, ok true.\n"
                "Time budget per job 200 ms. Second run 211 ms. Third run 185 ms.\n")
            before = tree_hashes(workspace)
            requests = [
                ("Explain why job.py rejected the first report in receipts.txt. Do not edit.", "investigation"),
                ("Now verify whether the second run meets our time budget. Give a verdict and explain why.", "verification"),
                ("Now compare the last two durations and report the spread. Measurement only.", "performance"),
            ]
            for index, (prompt, expected) in enumerate(requests):
                runtime = root / str(index)
                runtime.mkdir()
                invoked = skill if not index else None
                messages = messages_from(run_pi(workspace, runtime, key, prompt, skill=invoked,
                                                tools=("read", "ls"), session=session))
                users = [message_text(m) for m in messages if m["role"] == "user"]
                self.assertTrue(pi_input_matches(users, prompt, invoked))
                assistants = [m for m in messages if m["role"] == "assistant"]
                self.assertTrue(assistants and assistants[-1]["stopReason"] == "stop")
                self.assertTrue(all((m["provider"], m["model"]) == tuple(MODEL.split("/")) for m in assistants))
                reads = snapshot.inspect(tool_trace(messages))
                score = score_route(reads, {expected}, {expected}, [])
                print(expected, score.first_action, delivered_files(reads, "playbooks"),
                      message_text(assistants[-1])[:450], flush=True)
                with self.subTest(outcome=expected):
                    self.assertEqual(score.first_action, "pass")
                self.assertEqual(tree_hashes(workspace), before)
                history = [json.loads(line) for line in session.read_text().splitlines()]
                saved = [message_text(e["message"]) for e in history
                         if e["type"] == "message" and e["message"]["role"] == "user"]
                self.assertEqual(len(saved), index + 1)
                self.assertTrue(pi_input_matches(saved[:1], requests[0][0], skill))
                self.assertEqual(saved[1:], [p for p, _ in requests[1:index + 1]])

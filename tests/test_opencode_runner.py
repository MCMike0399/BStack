from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from opencode_runner import MODEL, VARIANT, private_tmp, receipt
from pi_runner import SKILL
from route_evidence import SkillSnapshot, delivered_files


class OpenCodeReceiptTest(unittest.TestCase):
    def setUp(self):
        provider, model = MODEL.split("/")
        self.body = SKILL.read_text().split("\n---\n", 1)[-1].strip()
        self.info = dict(role="assistant", providerID=provider, modelID=model, variant=VARIANT,
                         tokens={"cache": {"read": 11}}, cost=0.01)
        self.prompt = "$burbi-mode Fix the quote."
        self.load = {"type": "tool", "tool": "skill", "state": {
            "status": "completed", "input": {"name": "burbi-mode"}, "output": self.body,
        }}
        self.messages = [
            {"info": {"role": "user"}, "parts": [{"type": "text", "text": self.prompt}]},
            {"info": dict(self.info, finish="tool-calls"), "parts": [self.load]},
            {"info": dict(self.info, finish="stop"), "parts": [{"type": "text", "text": "Done"}]},
        ]

    def trial(self):
        return receipt(self.messages, self.prompt, self.body)

    def test_checks_each_response_and_the_actual_skill_body(self):
        self.assertTrue(self.trial()["completed"])
        self.assertTrue(self.trial()["expected_input"])
        self.assertEqual(self.trial()["cache_read_tokens"], 22)
        for key in ("providerID", "modelID", "variant", "finish"):
            with self.subTest(key):
                self.messages[1]["info"][key] = "other"
                self.assertFalse(self.trial()["completed"])
                self.messages[1]["info"] = dict(self.info, finish="tool-calls")
        self.load["state"]["output"] = "# Burbi-mode"
        self.assertFalse(self.trial()["expected_input"])
        self.assertFalse(receipt(self.messages, self.prompt, None)["expected_input"])

    def test_bundled_content_cannot_pass_for_the_compact_entry(self):
        header = '<skill_content name="burbi-mode">\n# Skill: burbi-mode\n\n'
        footer = "\n\nBase directory for this skill: /test\n</skill_content>"
        self.load["state"]["output"] = header + self.body + footer
        self.assertTrue(self.trial()["expected_input"])
        self.load["state"]["output"] = header + self.body + "\n\n## Included references\nExtra" + footer
        self.assertFalse(self.trial()["expected_input"])

    def test_another_skill_cannot_count_as_burbi_activation(self):
        other = {"type": "tool", "tool": "skill", "state": {
            "status": "completed", "input": {"name": "other"}, "output": self.body}}
        self.messages[1]["parts"].insert(0, other)
        self.assertFalse(self.trial()["expected_input"])

    def test_quoted_prompt_must_still_match_exactly(self):
        self.messages[0]["parts"][0]["text"] = f'"{self.prompt}"'
        self.assertTrue(self.trial()["expected_input"])
        self.messages[0]["parts"][0]["text"] += " extra"
        self.assertFalse(self.trial()["expected_input"])

    def test_numbered_read_needs_complete_successful_output(self):
        path = SKILL.parent / "playbooks/bug-fix.md"
        lines = [f"{i}: {line}" for i, line in enumerate(path.read_text().splitlines(), 1)]
        state = {"input": {"filePath": str(path)}, "status": "completed"}
        self.messages[1]["parts"].append({"type": "tool", "tool": "read", "state": state})
        snapshot = SkillSnapshot.load(SKILL)
        for status, content, expected in (("completed", lines, [(1, "bug-fix")]),
                                          ("completed", lines[:-1], []), ("error", lines, [])):
            state.update(status=status, output="<content>\n" + "\n".join(content) + "\n</content>")
            reads = snapshot.inspect(self.trial()["calls"])
            self.assertEqual(delivered_files(reads, "playbooks"), expected)


@unittest.skipUnless(shutil.which("bwrap"), "requires bubblewrap")
class WorkspaceTest(unittest.TestCase):
    def test_one_trial_cannot_list_its_sibling(self):
        with TemporaryDirectory(dir="/tmp") as first, TemporaryDirectory(dir="/tmp") as second:
            root = Path(first)
            credential = Path(second) / "auth.json"
            credential.write_text("{}")
            (Path(second) / "test_cli.py").touch()
            executable = Path(sys.executable).resolve()
            prefix = private_tmp(root, executable, credential)
            result = subprocess.run(
                [*prefix, executable, "-c",
                 "from pathlib import Path; import sys; "
                 "print(sorted(p.name for p in Path(sys.argv[1]).iterdir())); Path('file').touch()",
                 second], cwd=root, capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), "['auth.json']")
            self.assertTrue((root / "file").exists())

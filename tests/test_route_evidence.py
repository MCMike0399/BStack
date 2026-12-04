from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from route_evidence import SkillSnapshot, delivered_files, score_route

SKILL = Path(__file__).resolve().parents[1] / "skills/burbi-mode"


class RouteEvidenceTest(unittest.TestCase):
    def setUp(self):
        self.snapshot = SkillSnapshot.load(SKILL / "SKILL.md")

    def shell(self, command, cwd=SKILL):
        run = subprocess.run(["sh", "-c", command], cwd=cwd, capture_output=True, text=True)
        return {"name": "bash", "target": command, "result": run.stdout, "error": bool(run.returncode)}

    def score(self, *calls, expected=("bug-fix",), writes=()):
        return score_route(self.snapshot.inspect(calls), set(expected), set(expected), writes)

    def test_filename_and_unrelated_numbered_steps_cannot_supply_a_route(self):
        call = self.shell("cat playbooks/verification.md && echo playbooks/bug-fix.md")
        self.assertEqual(self.score(call).tolerant, "miss")
        self.assertEqual(delivered_files(self.snapshot.inspect([call]), "playbooks"), [(0, "verification")])
        self.assertEqual(self.score(self.shell("echo playbooks/bug-fix.md")).tolerant, "unknown")

    def test_bundles_credit_only_a_selection_the_task_allows(self):
        call = self.shell("cat -n playbooks/bug-fix.md playbooks/feature.md")
        self.assertEqual(self.score(call, expected=("bug-fix", "feature")).first_action, "pass")
        self.assertEqual(self.score(call).first_action, "miss")
        self.assertEqual(self.score(self.shell("cat playbooks/*.md")).tolerant, "miss")

    def test_first_action_and_tolerated_route_are_independent(self):
        read = self.shell("cat playbooks/bug-fix.md")
        before = {"name": "read", "target": "HANDOFF.md", "result": "# Handoff\n\nProject notes.", "error": False}
        self.assertEqual(self.score(read).first_action, "pass")
        score = self.score(before, read)
        self.assertEqual((score.first_action, score.prior_calls, score.tolerant), ("miss", 1, "pass"))
        self.assertEqual(self.score(dict(before, name="bash", target="cat HANDOFF.md"), read).tolerant, "pass")
        self.assertEqual(self.score(before, before, before, read).tolerant, "pass")
        self.assertEqual(self.score(before, before, before, before, read).tolerant, "miss")
        self.assertEqual(self.score(before, read, writes=(0,)).tolerant, "miss")
        self.assertEqual(self.score(read, writes=(0,)).first_action, "miss")

    def test_incomplete_failed_and_missing_delivery_remain_unverified(self):
        partial = self.shell("head -4 playbooks/bug-fix.md")
        for call in [partial, self.shell("cat playbooks/bug-fix.md && false"),
                     {"name": "read", "target": "playbooks/bug-fix.md", "result": "", "error": None}]:
            with self.subTest(call=call["target"]):
                self.assertEqual(self.score(call).first_action, "unknown")
                self.assertEqual(self.score(call).tolerant, "unknown")
        self.assertEqual(self.score(partial, self.shell("tail -n +5 playbooks/bug-fix.md")).tolerant, "unknown")

    def test_alternate_snapshot_supplies_the_expected_content(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "burbi-mode"
            shutil.copytree(SKILL, root)
            file = root / "playbooks/bug-fix.md"
            file.write_text(file.read_text().replace("1. ", "1. Alternate wording. ", 1))
            alternate = SkillSnapshot.load(root / "SKILL.md")
            self.assertNotEqual(alternate.digest, self.snapshot.digest)
            trace = [self.shell("cat playbooks/bug-fix.md", root)]
            self.assertEqual(delivered_files(alternate.inspect(trace), "playbooks"), [(0, "bug-fix")])
            self.assertEqual(delivered_files(self.snapshot.inspect(trace), "playbooks"), [])

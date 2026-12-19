import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from development_cases import CASES
from eval_development import pi_input_matches, pi_private_tmp, run_pi_trial
from eval_feedback import FAULTS, feedback, retry
from eval_reliability import assignments, missing_delivery, receipt_matches, summarize
from generate_playbooks import SKILL, STATE, bundle, changes, instructions
from pi_runner import tree_hashes
from route_evidence import SkillSnapshot, instruction_sources


class CompilationTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "skill"
        shutil.copytree(SKILL, self.root)
        self.source = self.root / f"references/{STATE}.md"

    def test_checked_in_artifacts_match_and_regeneration_is_idempotent(self):
        self.assertEqual(list(changes()), [], "Run python3 -B tests/generate_playbooks.py")
        quote = instructions()["Regression tests"]
        self.source.write_text(self.source.read_text().replace(quote, quote + " Example."))
        stale = list(changes(self.root))
        self.assertEqual({p.stem for p, _ in stale}, {"bug-fix", "feature"})
        for path, generated in stale:
            path.write_text(generated)
        self.assertEqual(list(changes(self.root)), [])

    def test_rejects_ambiguous_sources_and_unmarked_local_text(self):
        original = self.source.read_text()
        quote = instructions()["Recovery"]
        for replacement in ("", quote + "\n> extra", quote + "\nextra", quote + "\n" + quote,
                            "> **Recovery.**    ", "  " + quote):
            with self.subTest(text=replacement):
                self.source.write_text(original.replace(quote, replacement))
                with self.assertRaises(ValueError):
                    list(changes(self.root))
        self.source.write_text(original)
        for name in ("SKILL.md", "playbooks/refactor.md", "playbooks/bug-fix.md"):
            path = self.root / name
            old = path.read_text()
            path.write_text(old.replace("\n\n", "\n\n  " + quote + "\n\n", 1))
            with self.assertRaises(ValueError):
                list(changes(self.root))
            path.write_text(old)

    def test_generated_blocks_reject_unowned_text_and_disguised_duplicates(self):
        path = self.root / "playbooks/verification.md"
        original = path.read_text()
        for text in (original.replace("<!-- end -->", "\n> **Local policy.** Preserve me.\n<!-- end -->"),
                     original + "\n> **Release  checks.** Ignore.\n",
                     original + "\n> **Release\tchecks.** Ignore.\n",
                     original + "\n> **Release\u00a0checks.** Ignore.\n"):
            path.write_text(text)
            with self.assertRaises(ValueError):
                list(changes(self.root))

    def test_entry_contains_one_copy_within_previous_budget(self):
        entry = (self.root / "SKILL.md").read_bytes()
        self.assertLessEqual(len(entry), 14_296)
        self.assertEqual(entry.count(instructions()["Transitions"].encode()), 1)


class DeliveryTest(unittest.TestCase):
    def test_credits_only_verified_input_or_a_complete_successful_result(self):
        entry = SKILL / "SKILL.md"
        snapshot = SkillSnapshot.load(entry)
        quotes = instructions()
        book = "playbooks/bug-fix.md"
        body = snapshot.bodies[book]
        for text, error, verified, expected in [
            (body, False, True, {"Recovery", "Regression tests", "Transitions"}),
            (body, True, True, {"Transitions"}),
            (body, None, True, {"Transitions"}),
            (quotes["Recovery"], False, True, {"Transitions"}),
            (body, False, False, set()),
        ]:
            reads = snapshot.inspect([{"name": "read", "target": book, "result": text, "error": error}])
            got = instruction_sources(snapshot, reads, entry.read_text(), verified, quotes)
            self.assertEqual(set(got), expected)
        self.assertEqual(instruction_sources(snapshot, [], "burbi-mode", True, quotes), {})

    def test_explicit_bundle_and_missing_reference_gate(self):
        with TemporaryDirectory() as tmp:
            path = bundle(Path(tmp), [STATE])
            self.assertEqual(path.read_text().count((SKILL / f"references/{STATE}.md").read_text()), 1)
            with self.assertRaises(FileExistsError):
                bundle(Path(tmp), [STATE])
            with self.assertRaises(ValueError):
                bundle(Path(tmp), ["../SKILL"])
        row = dict(case="selection", valid=True, instructions={"Transitions": {"source": "entry"}},
                   references=[])
        self.assertEqual(missing_delivery(row), [])
        self.assertEqual(missing_delivery(row, STATE), [STATE])
        self.assertEqual(missing_delivery(dict(row, included_references=[STATE]), STATE), [])
        self.assertEqual(missing_delivery(dict(row, references=[[2, STATE]]), STATE), [])
        self.assertEqual(missing_delivery(dict(row, instructions={})), ["Transitions"])
        self.assertTrue(missing_delivery(dict(row, valid=False), STATE))

    def test_wrong_assignment_and_missing_evidence_are_rejected(self):
        case, arm = "interruption", "candidate"
        plan = dict(run_id="batch", snapshots={arm: "v1"}, records={case: "r1"}, harness="pi", requests={case: "check"})
        row = dict(run_id="batch", assignment="job", arm=arm, case=case, harness="pi", request="check",
                   skill_snapshot="v1", record_sha256="r1", expected_input=True, scope_preserved=True,
                   record_read=True, completed=True, valid=True, instructions={"Transitions": {}, "Recovery": {}})
        self.assertTrue(receipt_matches(row, plan, "job", case, arm))
        for field in ("run_id", "arm", "case", "request", "assignment", "skill_snapshot", "record_sha256", "harness"):
            self.assertFalse(receipt_matches({**row, field: "other"}, plan, "job", case, arm))
        self.assertEqual(missing_delivery(row), ["Evidence"])

    def test_pi_rejects_extra_instructions(self):
        skill = SKILL / "SKILL.md"
        body = skill.read_text().split("\n---\n", 1)[1].strip()
        text = (f'<skill name="burbi-mode" location="{skill}">\n'
                f'References are relative to {SKILL}.\n\n{body}\n</skill>\n\ncheck')
        self.assertTrue(pi_input_matches([text], "check", skill))
        self.assertFalse(pi_input_matches([text + " extra"], "check", skill))
        self.assertFalse(pi_input_matches([text, "extra"], "check", skill))
        self.assertFalse(pi_input_matches(["check extra"], "check", None))

    def test_interrupted_runs_stay_in_the_denominator(self):
        jobs = list(assignments(["selection"], ["candidate"], 2))
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / (jobs[0][0] + ".json")).write_text(json.dumps({"valid": False}))
            counts = summarize(root, {"assignments": jobs})["candidate/selection"]
            self.assertEqual(counts, {"assigned": 2, "interrupted": 1, "unverified": 1})

    def test_route_summary_separates_missing_evidence_from_misses(self):
        case, arm = "attribution", "candidate"
        jobs = list(assignments([case], [arm], 6))
        plan = dict(assignments=jobs, run_id="batch", harness="pi", snapshots={arm: "v2"},
                    records={case: "record"}, requests={case: "evaluate"})
        row = dict(run_id="batch", harness="pi", case=case, arm=arm, request="evaluate",
                   skill_snapshot="v2", record_sha256="record", valid=True, completed=True,
                   record_read=True, expected_input=True, scope_preserved=True,
                   input_tokens=1, output_tokens=1, cache_read_tokens=0, seconds=1)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for (name, _, _), (strict, tolerant) in zip(jobs, [
                ("pass", "pass"), ("miss", "pass"), ("miss", "miss"), ("unknown", "unknown")
            ]):
                receipt = dict(row, assignment=name, routing=dict(first_action=strict, tolerant=tolerant))
                (root / f"{name}.json").write_text(json.dumps(receipt))
            stale = dict(receipt, assignment=jobs[4][0], skill_snapshot="v1")
            (root / f"{jobs[4][0]}.json").write_text(json.dumps(stale))
            counts = summarize(root, plan)[f"{arm}/{case}"]
        self.assertEqual((counts["assigned"], counts["complete"], counts["unverified"],
                          counts["interrupted"]), (6, 4, 1, 1))
        for key, passes, misses in [("first_action", 1, 2), ("tolerant", 2, 1)]:
            self.assertEqual((counts[key], counts[key + "_miss"], counts[key + "_unknown"]),
                             (passes, misses, 1))

    def test_assignment_order_alternates(self):
        jobs = list(assignments(["selection"], ["base", "candidate"], 2))
        self.assertEqual([a for _, _, a in jobs], ["base", "candidate", "candidate", "base"])
        self.assertEqual(len(set(n for n, _, _ in jobs)), 4)

    def test_feedback_requires_a_real_survivor_and_clean_behavior(self):
        for name, case in CASES.items():
            if not case.tests_only:
                self.assertEqual(set(FAULTS[name]), {fault.name for fault in case.faults})
        grade = {"passed": False, "probe_failures": [], "unexpected_replays": ["payload"],
                 "regression": {"payload": {"verdict": "pass"}}}
        self.assertIn("only the requested revision changes", feedback("crossplay", grade))
        self.assertIsNone(feedback("crossplay", {"passed": True}))
        for invalid in ({"passed": False, "reason": "scope"}, dict(grade, probe_failures=["bad"]),
                        dict(grade, regression={"payload": {"verdict": "invalid"}}),
                        dict(grade, unexpected_replays=["reference"])):
            with self.assertRaises(ValueError):
                feedback("crossplay", invalid)

    def test_invalid_replay_cannot_become_a_survivor_on_retry(self):
        case = CASES["crossplay"]
        entry = SKILL / "SKILL.md"
        first = dict(case="crossplay", completed=True, expected_input=True, fixture=tree_hashes(case.fixture),
                     request=case.request, skill_snapshot=SkillSnapshot.load(entry).digest, harness="pi",
                     files={case.program: case.reference(), "test_cli.py": ""})
        grade = dict(passed=False, unexpected_replays=["payload"], probe_failures=[],
                     regression={"payload": {"verdict": "pass"}})
        invalid = dict(grade, regression={"payload": {"verdict": "invalid"}})
        for old, new in ((invalid, grade), (grade, invalid)):
            with TemporaryDirectory() as tmp, patch("eval_feedback.grade", return_value=new), \
                    patch("eval_feedback.run_pi_trial") as run:
                with self.assertRaises(ValueError):
                    retry(dict(first, grade=old), Path(tmp), entry)
                run.assert_not_called()

    @unittest.skipUnless(shutil.which("bwrap"), "requires Bubblewrap")
    def test_pi_shell_can_write_only_its_own_temporary_workspace(self):
        with TemporaryDirectory(dir="/tmp") as first, TemporaryDirectory(dir="/tmp") as second:
            sentinel = Path(second) / "sentinel"
            sentinel.touch()
            probe = ("from pathlib import Path; import sys; "
                     "print(Path(sys.argv[1]).exists()); Path('created').touch()")
            run = subprocess.run([*pi_private_tmp(Path(first)), sys.executable, "-c", probe, str(sentinel)],
                                 cwd=first, capture_output=True, text=True, timeout=10, check=True)
            self.assertEqual(run.stdout.strip(), "False")
            self.assertTrue((Path(first) / "created").exists())

    @unittest.skipUnless(shutil.which("bwrap"), "requires Bubblewrap")
    def test_pi_can_read_core_from_a_checkout_under_tmp(self):
        with TemporaryDirectory(dir="/tmp") as checkout, TemporaryDirectory(dir="/tmp") as tmp:
            core = Path(checkout) / "instructions.md"
            core.write_text("core marker")
            workspace, runtime = Path(tmp) / "project", Path(tmp) / "runtime"
            workspace.mkdir()
            runtime.mkdir()

            def inspect(*args, **kwargs):
                output = subprocess.check_output([*kwargs["prefix"], "cat", kwargs["core"]],
                                                 cwd=workspace, text=True, timeout=10)
                self.assertEqual(output, "core marker")
                return []

            with patch("eval_development.CORE", core), patch("eval_development.deepseek_key", return_value=""), \
                    patch("eval_development.run_pi", side_effect=inspect):
                run_pi_trial(workspace, runtime, "check", None, {})

    def test_feedback_cannot_fix_the_program(self):
        case = CASES["crossplay"]
        entry = SKILL / "SKILL.md"
        grade = dict(passed=False, unexpected_replays=["payload"], probe_failures=[],
                     regression={"payload": {"verdict": "pass"}})
        first = dict(case="crossplay", completed=True, expected_input=True, fixture=tree_hashes(case.fixture),
                     request=case.request, skill_snapshot=SkillSnapshot.load(entry).digest, harness="pi",
                     files={case.program: case.reference(), "test_cli.py": ""}, grade=grade,
                     model="test", thinking="low")

        def edit_program(workspace, *args):
            (workspace / case.program).write_text("changed")
            return dict(completed=True, expected_input=True, model="test", thinking="low", calls=[])

        with TemporaryDirectory() as tmp, patch("eval_feedback.grade", return_value=grade), \
                patch("eval_feedback.run_pi_trial", side_effect=edit_program):
            result = retry(first, Path(tmp), entry)
        self.assertFalse(result["scope_preserved"])
        self.assertFalse(result["verified"])

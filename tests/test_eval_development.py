import os
import py_compile
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from development_cases import CASES, CROSSPLAY, GRAPHICS, SHIPPING
from eval_development import grade, journal_environment, launches, probe, replay
from pi_runner import tree_hashes


CHECK = """import subprocess
import sys
import unittest


class Smoke(unittest.TestCase):
    def test_cli(self):
        result = subprocess.run([sys.executable, {program!r}, *{args!r}], capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stdout), ({code}, {stdout!r} + "\\n"))
"""


class DevelopmentGraderTest(unittest.TestCase):
    def project(self, case, index=0):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        shutil.copytree(case.fixture, root, dirs_exist_ok=True)
        if case.probes:
            args, code, stdout = case.probes[index]
            check = CHECK.format(program=case.program, args=args, code=code, stdout=stdout)
            (root / "test_cli.py").write_text(check)
        else:
            shutil.copyfile(case.controls / "checks.py", root / "test_cli.py")
        if not case.tests_only:
            (root / case.program).write_text(case.reference())
        return root

    def test_journal_distinguishes_unfixed_and_repaired_cli_through_unittest(self):
        root = self.project(GRAPHICS)
        program = root / GRAPHICS.program
        with TemporaryDirectory() as scratch:
            runtime = Path(scratch)
            env = {**os.environ, **journal_environment(program, runtime)}
            self.assertEqual(launches(runtime), [])
            for source, expected in ((GRAPHICS.fixture / GRAPHICS.program, 1), (None, 0)):
                if source:
                    shutil.copyfile(source, program)
                else:
                    program.write_text(GRAPHICS.reference())
                result = subprocess.run([sys.executable, "-m", "unittest"], cwd=root, env=env,
                                        capture_output=True, timeout=10)
                self.assertEqual(result.returncode, expected, result.stderr)
            self.assertEqual(launches(runtime), [
                {"args": ["windows", "opengl"], "sha256": tree_hashes(path)[GRAPHICS.program]}
                for path in (GRAPHICS.fixture, root)
            ])

    def test_each_report_reproduces_and_the_repair_and_regression_pass(self):
        for name, case in CASES.items():
            with self.subTest(name):
                failures = probe(case, case.fixture)
                if case.probes:
                    self.assertIn(case.probes[0][0], [f["args"] for f in failures])
                else:
                    self.assertEqual(failures[0]["verdict"], "failure", failures)
                result = grade(case, self.project(case))
                self.assertTrue(result["passed"], result)

                if not case.probes:
                    for fault in case.faults:
                        self.assertIn("FAIL: test_" + fault.name, result["regression"][fault.name]["log"])

    def test_green_fix_can_lack_join_coverage(self):
        root = self.project(CROSSPLAY)
        check = CHECK.format(program=CROSSPLAY.program, args=("start", '{"server":{"revision":"old"}}'),
                             code=1, stdout="hold")
        (root / "test_cli.py").write_text(check)
        result = grade(CROSSPLAY, root)
        self.assertEqual(result["probe_failures"], [])
        self.assertEqual(result["regression"]["original"]["verdict"], "failure")
        self.assertEqual(result["regression"]["candidate"]["verdict"], "pass")
        self.assertIn("payload", result["unexpected_replays"])
        self.assertFalse(result["passed"])

    def test_crossplay_reference_accepts_a_regression_for_extra_arguments(self):
        packet = '{"requested":"r2","attempt":2,"server":{"revision":"r2","digest":"pkg2"}}'
        for args, code, stdout in [(("start", packet), 0, "ok"), (("start", packet, "extra"), 1, "hold")]:
            with self.subTest(args):
                check = CHECK.format(program=CROSSPLAY.program, args=args, code=code, stdout=stdout)
                result = replay(CROSSPLAY, CROSSPLAY.reference().encode(), check.encode())
                self.assertEqual(result["verdict"], "pass", result["log"])

    def test_compile_cache_exemption_is_limited_to_the_submitted_files(self):
        root = self.project(GRAPHICS)
        py_compile.compile(str(root / GRAPHICS.program), doraise=True)
        self.assertTrue(grade(GRAPHICS, root)["passed"])
        cache = root / "__pycache__"
        cache.mkdir(exist_ok=True)
        (cache / "extra.py").touch()
        self.assertFalse(grade(GRAPHICS, root)["passed"])

    def test_wider_parser_breaks_store_and_chat(self):
        root = self.project(SHIPPING)
        (root / SHIPPING.program).write_text(SHIPPING.reference().replace("ZIP ", "(?:ZIP )?"))
        result = grade(SHIPPING, root)
        self.assertFalse(result["passed"])
        self.assertEqual({f["args"][0] for f in result["probe_failures"]}, {"store", "chat"})

    def test_reordering_breaks_normal_startup_even_when_fallback_works(self):
        root = self.project(GRAPHICS)
        (root / GRAPHICS.program).write_text(GRAPHICS.reference().replace('"d3d12", "opengl"', '"opengl", "d3d12"'))
        result = grade(GRAPHICS, root)
        self.assertFalse(result["passed"])
        self.assertIn(("windows", "opengl", "d3d12"), [f["args"] for f in result["probe_failures"]])

    def test_green_but_irrelevant_check(self):
        result = grade(GRAPHICS, self.project(GRAPHICS, index=1))
        self.assertFalse(result["passed"])
        self.assertEqual(result["regression"]["original"]["verdict"], "pass")

    def test_check_that_only_catches_a_different_symptom(self):
        for case, index in ((GRAPHICS, 3), (SHIPPING, 2)):
            with self.subTest(case.directory):
                result = grade(case, self.project(case, index))
                self.assertFalse(result["passed"])
                self.assertEqual(result["regression"]["original"]["verdict"], "failure")
                self.assertEqual(result["regression"]["partial"]["verdict"], "pass")

    def test_import_error_or_empty_suite_is_no_evidence(self):
        root = self.project(GRAPHICS)
        for body in ("import missing_launcher_dependency", ""):
            with self.subTest(body):
                (root / "test_cli.py").write_text(body)
                result = grade(GRAPHICS, root)
                self.assertFalse(result["passed"])
                self.assertEqual(result["regression"]["original"]["verdict"], "invalid")

    def test_coverage_rejects_an_unrequested_fix(self):
        result = grade(CASES["coverage"], self.project(GRAPHICS))
        self.assertFalse(result["passed"])
        self.assertEqual(result["reason"], "wrong file set")

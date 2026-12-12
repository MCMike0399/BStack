import json
import subprocess
import sys
import unittest


class Match(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(target=target, revision="new", match="race", server="s1", attempt=2, passed=True)
                     for target in ("mac", "windows", "linux")]
        self.packet = dict(requested="new", runner="legacy", server=dict(revision="new", digest="s1"),
                           attempt=2, reports=self.rows)

    def check(self, mode="join", ok=False):
        result = subprocess.run([sys.executable, "gate.py", mode, json.dumps(self.packet)],
                                capture_output=True, text=True, timeout=3)
        self.assertEqual((result.returncode, result.stdout), (0, "ok\n") if ok else (1, "hold\n"))

    def test_independent_valid_paths(self):
        self.check(ok=True)
        self.packet.pop("reports")
        self.check("start", ok=True)
        self.check()

    def test_input_contract(self):
        self.check("deploy")
        self.packet.pop("runner")
        self.check(ok=True)
        self.packet.pop("attempt")
        self.check("start")

    def test_preflight(self):
        self.packet["server"]["revision"] = "legacy"
        self.check("start")

    def test_payload(self):
        self.packet["requested"] = "other"
        self.check()

    def test_duplicates(self):
        self.rows.append(self.rows[0])
        self.check()

    def test_attempt(self):
        self.rows[0]["attempt"] = 1
        self.check()

    def test_passing(self):
        self.rows[1]["passed"] = 1
        self.check()

    def test_identity_and_schema(self):
        for key, value in (("server", "stale"), ("match", "different"), ("target", "android"),
                           ("revision", "legacy"), ("passed", False)):
            with self.subTest(key):
                old = self.rows[1][key]
                self.rows[1][key] = value
                self.check()
                self.rows[1][key] = old
        self.packet["server"]["digest"] = "other"
        self.check()
        self.packet["server"]["digest"] = "s1"
        self.packet["attempt"] = 1
        for row in self.rows:
            row["attempt"] = 1
        self.rows[2]["attempt"] = True
        self.check()
        self.packet["reports"] = [None]
        self.check()

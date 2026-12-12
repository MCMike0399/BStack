import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class Cleanup(unittest.TestCase):
    def setUp(self):
        root = TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.count = 0

    def stage(self, version="1.9.0", marker="healthy", **fields):
        self.count += 1
        token = f"{self.count:032x}"
        path = self.root / (".update-" + token)
        path.mkdir()
        data = dict(version=version, platform="windows", target="Writer", token=token)
        (path / "request.json").write_text(json.dumps({**data, **fields}))
        (path / "payload").write_bytes(b"retained")
        if marker:
            (path / marker).write_text(version + "\n" if marker == "healthy" else "712")
        return path

    def launch(self, platform="windows", installed="1.10.0"):
        result = subprocess.run([sys.executable, "cleanup.py", str(self.root), platform, "Writer", installed],
                                capture_output=True, timeout=3)
        self.assertEqual(result.returncode, 0, result.stderr)

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes() if p.is_file() else None
                for p in self.root.rglob("*")}

    def test_older(self):
        old = self.stage()
        current = self.stage("1.10.0")
        future = self.stage("1.11.0")
        self.launch()
        self.assertFalse(old.exists())
        self.assertFalse(current.exists())
        self.assertTrue(future.exists())

    def test_target_case(self):
        windows = self.stage("1.10.0", target="WRITER")
        linux = self.stage("1.10.0", platform="linux", target="WRITER")
        self.launch()
        self.launch("linux")
        self.assertFalse(windows.exists())
        self.assertTrue(linux.exists())

    def test_rollback(self):
        rolled = self.stage("2.0.0", "restoredpid", platform="linux")
        self.launch("linux")
        self.assertFalse(rolled.exists())

    def test_recovery(self):
        windows = self.stage("1.10.0")
        (windows / "previous").mkdir()
        (windows / "previous" / "data").write_bytes(b"backup")
        linux = self.stage("2.0.0", "restoredpid", platform="linux")
        (linux / "previous.AppImage").write_bytes(b"backup")
        before = self.snapshot()
        self.launch()
        self.launch("linux")
        self.assertEqual(before, self.snapshot())

    def test_skip_independently(self):
        self.stage(target="Other")
        self.stage(token="0" * 32)
        self.stage(platform="linux")
        self.stage("1.2")
        self.stage(marker=None)
        (self.stage() / "healthy").write_text("1.10.0")
        (self.stage() / "request.json").write_text("{")
        self.stage().rename(self.root / ".update-personal")
        before = self.snapshot()
        self.stage("1.10.0")
        self.launch()
        self.assertEqual(before, self.snapshot())

    def test_lock_busy_and_relaunch(self):
        active = self.stage("1.10.0")
        busy = active / "helper.busy"
        busy.touch()
        lock = self.root / ".update-lock"
        self.stage("1.10.0")
        lock.touch()
        before = self.snapshot()
        self.launch()
        self.assertEqual(before, self.snapshot())
        lock.unlink()
        self.launch()
        self.assertEqual(self.snapshot(), {k: v for k, v in before.items() if k.parts[0] == active.name})
        busy.unlink()
        self.launch()
        self.launch()
        self.assertEqual(self.snapshot(), {})

    def test_unknown_installed_version(self):
        self.stage(marker="restoredpid")
        before = self.snapshot()
        self.launch(installed="unknown")
        self.assertEqual(before, self.snapshot())

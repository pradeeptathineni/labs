# tests/test_integrity.py - Exercise the public command on disposable log trees.

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


# Drive the CLI instead of duplicating its implementation
class IntegrityTest(unittest.TestCase):
    # Keep baselines and monitored data isolated from real logs
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.logs = self.root / "logs"
        self.logs.mkdir()
        (self.logs / "app.log").write_text("first\n")
        self.baseline = self.root / "baseline.json"

    # Capture status and report together for each operation
    def command(self, action, expected=0, target=None):
        script = Path(__file__).resolve().parents[1] / "integrity.py"
        result = subprocess.run([sys.executable, str(script), action,
                                 str(target or self.logs), "--baseline", str(self.baseline)],
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    # Changes remain visible until an explicit update accepts them
    def test_directory_lifecycle(self):
        (self.logs / "nested").mkdir()
        (self.logs / "nested" / "old.log").write_text("old")
        self.command("init")
        self.assertEqual(self.baseline.stat().st_mode & 0o777, 0o600)
        self.assertIn("Unmodified: 2", self.command("check"))
        original = self.baseline.read_bytes()
        (self.logs / "app.log").write_text("changed")
        (self.logs / "nested" / "old.log").unlink()
        (self.logs / "new\n.log").write_text("new")
        report = self.command("check", 1)
        self.assertIn('Modified: "app.log"', report)
        self.assertIn('Missing: "nested/old.log"', report)
        self.assertIn('Added: "new\\n.log"', report)
        self.assertEqual(self.baseline.read_bytes(), original)
        self.command("init", 2)
        self.assertEqual(self.baseline.read_bytes(), original)
        self.command("update")
        self.assertIn("Unmodified: 2", self.command("check"))

    # Verify the stored hash against the standard SHA-256 abc vector
    def test_digest(self):
        (self.logs / "app.log").write_bytes(b"abc")
        self.command("init")
        hashes = json.loads(self.baseline.read_text())["hashes"]
        self.assertEqual(hashes["app.log"],
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    # A missing target and target replacement must not silently match
    def test_file_and_missing_target(self):
        log = self.logs / "app.log"
        self.command("init", target=log)
        self.command("check", target=log)
        self.command("check", 2, self.logs)
        log.unlink()
        self.assertIn("Missing target", self.command("check", 1, log))
        log.mkdir()
        self.assertIn("Changed target type", self.command("check", 1, log))

    # Unsafe paths and corrupt baselines fail without rewriting evidence
    def test_refusals(self):
        self.baseline = self.logs / "baseline.json"
        self.command("init", 2)
        self.baseline = self.root / "baseline.json"
        (self.logs / "link.log").symlink_to(self.logs / "app.log")
        self.command("init", 2)
        (self.logs / "link.log").unlink()
        self.command("init")
        self.baseline.chmod(0o644)
        self.command("check", 2)
        self.baseline.chmod(0o600)
        self.baseline.write_text("null")
        self.command("check", 2)
        self.baseline.write_text(json.dumps({"version": 3}))
        self.command("update", 2)
        self.baseline.unlink()
        self.baseline.symlink_to(self.logs / "app.log")
        self.command("init", 2)
        self.assertEqual((self.logs / "app.log").read_text(), "first\n")

    # Empty directories are valid snapshots and special files never block hashing
    def test_empty_and_fifo(self):
        import os
        (self.logs / "app.log").unlink()
        self.command("init")
        self.assertIn("Unmodified: 0", self.command("check"))
        os.mkfifo(self.logs / "pipe")
        self.command("check", 2)


# Permit both discovery and direct execution
if __name__ == "__main__":
    unittest.main()

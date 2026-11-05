# tests/test_analyse.py - Check complete reports and explicit refusal.
# Usage: python3 -m unittest discover -s tests -v

from pathlib import Path
import subprocess
import tempfile
import unittest


# Exercise the actual Bash command with a bounded local file
class AnalyseTests(unittest.TestCase):
    # Use a fresh directory, including spaces, for each input
    def setUp(self):
        self.lab = Path(__file__).resolve().parents[1]
        temporary = tempfile.TemporaryDirectory(prefix="labs nginx ")
        self.addCleanup(temporary.cleanup)
        self.input = Path(temporary.name) / "access log.txt"

    # Keep command failures available to each assertion
    def run_log(self, text):
        self.input.write_text(text)
        return subprocess.run(
            ["bash", str(self.lab / "src/analyse.sh"), str(self.input)],
            capture_output=True,
            text=True,
            timeout=10,
        )

    # Verify all counts, quote-aware user agents, ties, and five-row cutoff
    def test_sample(self):
        sample = (self.lab / "tests/sample-access.txt").read_text()
        result = self.run_log(sample)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (self.lab / "tests/expected.txt").read_text())
        self.assertEqual(self.input.read_text(), sample)

    # A malformed or custom-format record must not yield a partial ranking
    def test_bad_record(self):
        first = (self.lab / "tests/sample-access.txt").read_text().splitlines()[0]
        for bad in ("bad line", first + " extra", first.replace("200 12", "oops 12")):
            with self.subTest(bad=bad):
                result = self.run_log(first + "\n" + bad + "\n")
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("1 of 2 lines unsupported", result.stderr)

    # Empty inputs have a denominator of zero; absent inputs are errors
    def test_empty_and_missing(self):
        result = self.run_log("")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Requests: 0\n")
        self.input.unlink()
        result = subprocess.run(
            ["bash", str(self.lab / "src/analyse.sh"), str(self.input)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")

    # Default Nginx escaping keeps quotes inside agents out of field boundaries
    def test_escaped_agent_and_missing_request(self):
        first = (self.lab / "tests/sample-access.txt").read_text().splitlines()[0]
        line = first.replace("GET / HTTP/1.1", "-").replace("Browser One", r"Agent \x22quoted\x22")
        result = self.run_log(line + "\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- - 1 requests", result.stdout)
        self.assertIn(r"Agent \x22quoted\x22 - 1 requests", result.stdout)


# Allow direct execution as well as unittest discovery
if __name__ == "__main__":
    unittest.main()

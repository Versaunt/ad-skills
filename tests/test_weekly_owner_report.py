import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/weekly-owner-report"


def run(*args):
    return subprocess.run([sys.executable, "scripts/weekly.py", *args], cwd=HERE, capture_output=True, text=True)


class Weekly(unittest.TestCase):
    def test_numbers_and_the_one_thing(self):
        out = run("sample/last_week.csv", "sample/this_week.csv").stdout
        self.assertIn("| Spent | $820.00 | $875.00 | +7% |", out)
        self.assertIn("| Cost per result | $9.76 | $10.80 | +11% |", out)
        self.assertIn("ONE THING TO DO: Look at 'Video test'", out)
        self.assertNotIn("Look at 'Brand search'", out)

    def test_quiet_week_changes_nothing(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv") as f:
            f.write("Campaign,Cost,Results\nA,$400,40\n")
            f.flush()
            self.assertIn("ONE THING TO DO: Change nothing.", run(f.name, f.name).stdout)

    def test_missing_column_stops(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv") as f:
            f.write("Campaign,Cost\nA,$10\n")
            f.flush()
            r = run(f.name, f.name)
        self.assertEqual(r.returncode, 2)
        self.assertIn("conversions", r.stderr)


if __name__ == "__main__":
    unittest.main()

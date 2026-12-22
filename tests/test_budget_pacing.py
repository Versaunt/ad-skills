import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/budget-pacing"


def run(*args):
    return subprocess.run([sys.executable, "scripts/pacing.py", *args], cwd=HERE, capture_output=True, text=True)


def temp(text, suffix=".csv", encoding="utf-8"):
    f = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding=encoding)
    f.write(text)
    f.close()
    return f.name

ARGS = ("sample/daily_spend.csv", "--budget", "3000", "--today", "2026-12-22")


class BudgetPacing(unittest.TestCase):
    def test_over_pace(self):
        out = run(*ARGS).stdout
        self.assertIn("OVER: at this pace December ends near $3,810.00", out)
        self.assertIn("$69.00 a day", out)
        self.assertIn("runs out on December 26", out)
        self.assertNotIn("CHECK", out)

    def test_on_track_is_not_flagged(self):
        out = run("sample/daily_spend.csv", "--budget", "3800", "--today", "2026-12-22").stdout
        self.assertTrue(out.startswith("ON TRACK"), out)

    def test_short_month_and_old_export_stop(self):
        days = "Day,Cost\n" + "".join(f"2027-02-{d:02},10\n" for d in range(1, 15))
        self.assertIn("14 of 28", run(temp(days), "--budget", "280", "--today", "2027-02-15").stdout)
        self.assertEqual(run(temp(days), "--budget", "280", "--today", "2027-02-20").returncode, 2)

    def test_missing_column_stops(self):
        r = run(temp("Day,Clicks\n2026-12-01,5\n"), "--budget", "10", "--today", "2026-12-02")
        self.assertEqual(r.returncode, 2)
        self.assertIn("cost", r.stderr)


if __name__ == "__main__":
    unittest.main()

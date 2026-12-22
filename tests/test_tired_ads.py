import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/tired-ads"


def run(*args):
    return subprocess.run([sys.executable, "scripts/tired.py", *args], cwd=HERE, capture_output=True, text=True)


class TiredAds(unittest.TestCase):
    def test_verdicts(self):
        out = run("sample/ads_by_day.csv").stdout
        verdicts = {l.split("|")[1].strip(): l.split("|")[2].strip() for l in out.splitlines() if l.startswith("| ")}
        self.assertEqual(verdicts["Kettle demo video"], "TIRED")
        self.assertEqual(verdicts["Morning routine photo"], "FINE")
        self.assertEqual(verdicts["Discount banner"], "NEVER WORKED")
        self.assertEqual(verdicts["Founder story"], "TOO EARLY")
        self.assertIn("1.80% to 0.91%", out)

    def test_missing_column_stops(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv") as f:
            f.write("Ad name,Day,Cost,Impressions\nA,2026-12-01,$10,500\n")
            f.flush()
            r = run(f.name)
        self.assertEqual(r.returncode, 2)
        self.assertIn("clicks", r.stderr)


if __name__ == "__main__":
    unittest.main()

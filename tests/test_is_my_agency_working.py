import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/is-my-agency-working"


def run(*args):
    return subprocess.run([sys.executable, "scripts/changes.py", *args], cwd=HERE, capture_output=True, text=True)


def temp(text):
    f = tempfile.NamedTemporaryFile("w", suffix=".csv")
    f.write(text)
    f.flush()
    return f


class Agency(unittest.TestCase):
    def test_finds_the_gap_and_the_automation(self):
        out = run("sample/history.csv", "sample/results.csv").stdout
        self.assertIn("23 changes, 12 by people, 11 automatic", out)
        self.assertIn("GAP: 2026-10-02 to 2026-11-09, 39 days, 11 automatic", out)
        self.assertEqual(out.count("GAP:"), 1)
        self.assertIn("No clear difference", out)

    def test_meta_style_headers_and_short_history_is_small(self):
        with temp("Activity,Changed by,Date and time\nAd set paused,Ana,\"9/9/2026 3:00 PM\"\n") as h, \
             temp("Day,Amount spent (USD),Results\n2026-09-07,20,1\n2026-09-20,20,1\n") as r:
            out = run(h.name, r.name).stdout
        self.assertIn("1 changes, 1 by people", out)
        self.assertIn("SMALL SAMPLE", out)

    def test_missing_column_stops(self):
        with temp("Date & time,Changes\n\"Sep 9, 2026\",Budget changed\n") as h:
            r = run(h.name, "sample/results.csv")
        self.assertEqual(r.returncode, 2)
        self.assertIn("who made the change", r.stderr)


if __name__ == "__main__":
    unittest.main()

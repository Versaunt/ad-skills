import pathlib
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/numbers-dont-match"
DAYS = [date(2026, 11, 1) + timedelta(i) for i in range(21)]


def run(*args):
    return subprocess.run([sys.executable, "scripts/mismatch.py", *args], cwd=HERE, capture_output=True, text=True)


def on_files(store, platform):
    with tempfile.TemporaryDirectory() as d:
        a, b = pathlib.Path(d, "store.csv"), pathlib.Path(d, "platform.csv")
        a.write_text(store)
        b.write_text(platform)
        return run(str(a), str(b))


class Mismatch(unittest.TestCase):
    def test_finds_the_broken_day_only(self):
        out = run("sample/store.csv", "sample/platform.csv").stdout
        self.assertIn("Store: 870 orders. Ad platform claims: 550.", out)
        self.assertIn("STEADY", out)
        self.assertIn("| 2026-12-09 | 34 | 2 | tracking may have dropped |", out)
        self.assertEqual(out.count("| 2026-"), 1)

    def test_order_rows_and_a_new_gap(self):
        store = "Name,Created at\n" + "".join(f"#{d.day}-{i},{d} 10:00:00 -0500\n#{d.day}{i},\n" for d in DAYS for i in range(20))
        platform = "Day,Purchases\n" + "".join(f"{d},{16 if i < 14 else 9}\n" for i, d in enumerate(DAYS))
        out = on_files(store, platform).stdout
        self.assertIn("Store: 420 orders", out)
        self.assertIn("NEW: claimed per 100 orders was 80 before and 45", out)

    def test_missing_column_stops(self):
        r = on_files("Day,Orders\n2026-11-01,5\n", "Day,Cost\n2026-11-01,$5\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("conversions", r.stderr)


if __name__ == "__main__":
    unittest.main()

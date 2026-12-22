import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/break-even"
ORDER = "--price 40 --cost 10 --shipping 5 --fee-pct 2.9 --fee-flat 0.30 --refunds 5"


def run(text):
    return subprocess.run([sys.executable, "scripts/break_even.py", *text.split()], cwd=HERE, capture_output=True, text=True)


class BreakEven(unittest.TestCase):
    def test_sales_by_hand(self):
        # 38 kept after refunds - 10 - 5 - (1.16 + 0.30) = 21.54; 40 / 21.54 = 1.86
        out = run(ORDER + " --orders 1.5 --cpa 25").stdout
        for bit in ("$21.54", "1.86", "$32.31", "-$3.46", "$7.31"):
            self.assertIn(bit, out)

    def test_leads(self):
        out = run("--close-rate 20 --job-profit 900 --cpl 60").stdout
        for bit in ("$180.00", "$300.00", "$600.00"):
            self.assertIn(bit, out)

    def test_loses_before_ads(self):
        self.assertIn("You lose $4.25", run(ORDER.replace("--price 40", "--price 12")).stdout)

    def test_missing_number_stops(self):
        r = run("--price 40 --cost 10")
        self.assertEqual(r.returncode, 2)
        self.assertIn("--shipping", r.stderr)


if __name__ == "__main__":
    unittest.main()

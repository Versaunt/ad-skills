import pathlib
import subprocess
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/roast-my-ad"


def run(*args, text=None):
    return subprocess.run([sys.executable, "scripts/count.py", *args], cwd=HERE, input=text, capture_output=True, text=True)


def row(out, name):
    return [c.strip() for c in next(l for l in out.splitlines() if l.startswith(f"| {name}")).split("|")[2:4]]


class RoastMyAd(unittest.TestCase):
    def test_counts_the_planted_faults(self):
        out = run("sample/ad.txt", "--brand", "Bean There").stdout
        self.assertEqual(row(out, "Talks about itself")[0], "7")
        self.assertEqual(row(out, "Talks to the reader")[0], "0")
        self.assertEqual(row(out, "Vague words")[0], "6")

    def test_healthy_ad_is_not_flagged(self):
        out = run("-", text="Your bread, baked at 5 a.m. Two loaves $9. Order yours.").stdout
        self.assertEqual(row(out, "Talks about itself")[0], "0")
        self.assertEqual(row(out, "Vague words")[0], "0")

    def test_empty_ad_stops(self):
        r = run("-", text="   ")
        self.assertEqual(r.returncode, 2)
        self.assertIn("no ad text", r.stderr)


if __name__ == "__main__":
    unittest.main()

import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/why-cpa-changed"


def run(*args):
    return subprocess.run([sys.executable, "scripts/why_cpa.py", *args], cwd=HERE, capture_output=True, text=True)


class WhyCpa(unittest.TestCase):
    def test_finds_the_page_as_the_cause(self):
        out = run("sample/before.csv", "sample/after.csv").stdout
        self.assertIn("from $20.00 to $30.77", out)
        first = [l for l in out.splitlines() if l.startswith("| ")][2]
        self.assertTrue(first.startswith("| Results per click"), first)

    def test_parts_add_up(self):
        out = run("sample/before.csv", "sample/after.csv").stdout
        parts = [float(l.split("|")[5]) for l in out.splitlines() if l.startswith(("| Results per", "| Price", "| Click"))]
        self.assertAlmostEqual(sum(parts), 30.77 - 20.00, delta=0.02)

    def test_missing_column_stops(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv") as f:
            f.write("Campaign,Cost,Clicks\nA,$10,5\n")
            f.flush()
            r = run(f.name, f.name)
        self.assertEqual(r.returncode, 2)
        self.assertIn("impressions", r.stderr)


if __name__ == "__main__":
    unittest.main()

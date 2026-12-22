import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/negative-conflicts"


def run(*args):
    return subprocess.run([sys.executable, "scripts/negative_conflicts.py", *args], cwd=HERE, capture_output=True, text=True)


def temp(text, suffix=".csv", encoding="utf-8"):
    f = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding=encoding)
    f.write(text)
    f.close()
    return f.name


class NegativeConflicts(unittest.TestCase):
    def test_finds_the_two_conflicts(self):
        out = run("sample/negatives.csv", "sample/search_terms.csv").stdout
        self.assertIn("2 negatives block 3 of them", out)
        self.assertIn("| trail | broad | Shoes |", out)
        self.assertIn("| 11 | change to [trail] |", out)
        self.assertIn("change to [free shipping]", out)
        for healthy in ("| repair |", "| shoe |", "| kids shoes |", "| road running |"):
            self.assertNotIn(healthy, out)

    def test_match_rules(self):
        neg = temp('running shoes\n"trail boots"\n[red hat]\n', ".txt")
        kw = temp("Keyword\nshoes for running\nrunning shoe\nboots trail\nbig red hat\n")
        out = run(neg, kw).stdout
        self.assertIn("1 negatives block 1 of them", out)
        self.assertIn("shoes for running", out)

    def test_missing_column_stops(self):
        r = run("sample/negatives.csv", temp("Query,Cost\nboots,$1\n"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("Search term", r.stderr)


if __name__ == "__main__":
    unittest.main()

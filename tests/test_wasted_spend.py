import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/wasted-spend"


def run(*args):
    return subprocess.run([sys.executable, "scripts/wasted_spend.py", *args], cwd=HERE, capture_output=True, text=True)


def temp(text, suffix=".csv", encoding="utf-8"):
    f = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding=encoding)
    f.write(text)
    f.close()
    return f.name


class WastedSpend(unittest.TestCase):
    def test_finds_the_waste(self):
        out = run("sample/search_terms.csv", "--brand", "north peak").stdout
        self.assertIn("$300.00 (27% of spend)", out)
        self.assertIn("| free | $116.00 | 3 |", out)
        self.assertIn("| repair | $88.00 | 2 |", out)
        self.assertIn("[how to clean running shoes]", out)

    def test_leaves_healthy_words_and_brand_alone(self):
        out = run("sample/search_terms.csv", "--brand", "north peak").stdout
        for bad in ('"shoe"', '"shoes"', '"running"', '"trail"', "north peak"):
            self.assertNotIn(bad, out)

    def test_asks_for_brand(self):
        r = run("sample/search_terms.csv")
        self.assertEqual(r.returncode, 2)
        self.assertIn("--brand", r.stderr)

    def test_missing_column_stops(self):
        r = run(temp("Search term,Cost\nfree boots,$10\n"), "--brand", "none")
        self.assertEqual(r.returncode, 2)
        self.assertIn("conversions", r.stderr)


if __name__ == "__main__":
    unittest.main()

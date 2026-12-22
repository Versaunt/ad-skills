import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/search-ad-length-check"


def run(*args):
    return subprocess.run([sys.executable, "scripts/ad_length.py", *args], cwd=HERE, capture_output=True, text=True)


def temp(text, suffix=".csv", encoding="utf-8"):
    f = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding=encoding)
    f.write(text)
    f.close()
    return f.name


class AdLength(unittest.TestCase):
    def test_finds_the_failing_lines_only(self):
        out = run("sample/ads.csv").stdout
        self.assertIn("4 lines to rewrite", out)
        for found in ("34/30", "95/90", "near-duplicate of headline 1", "shouting: HUGE, SALE"):
            self.assertIn(found, out)
        self.assertNotIn("Soft Wool Beanies", out)

    def test_counting_and_too_few(self):
        out = run(temp("Headline: " + "冬" * 16 + "\nHeadline: Buy {KeyWord:Warm Winter Boots}\nDescription: ok\n", ".txt")).stdout
        self.assertIn("32/30", out)
        self.assertNotIn("{KeyWord", out)
        self.assertIn("only 2 headlines", out)
        self.assertIn("only 1 descriptions", out)

    def test_missing_column_stops(self):
        r = run(temp("Title,Body\nBoots,Warm\n"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("Headline 1", r.stderr)
        renamed = run(temp("Title 1,Description 1\nBoots,Warm\n"))
        self.assertEqual(renamed.returncode, 2)


if __name__ == "__main__":
    unittest.main()

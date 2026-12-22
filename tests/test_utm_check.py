import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/utm-check"


def run(*args):
    return subprocess.run([sys.executable, "scripts/utm_check.py", *args], cwd=HERE, capture_output=True, text=True)


def temp(text, suffix=".csv", encoding="utf-8"):
    f = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding=encoding)
    f.write(text)
    f.close()
    return f.name


class UtmCheck(unittest.TestCase):
    def test_fixes_the_planted_problems(self):
        out = run("sample/links.csv").stdout
        self.assertIn("6 links checked, 4 with problems", out)
        for found in ("misspelled tag utm_sorce", "more than one ?", "missing utm_medium", "utm_campaign is written 2 ways"):
            self.assertIn(found, out)
        self.assertIn("8\thttps://example.com/hats?utm_source=google&utm_medium=cpc&utm_campaign=winter_sale", out)
        self.assertNotIn("\n4\t", out)

    def test_text_list_keeps_other_parts(self):
        link = "https://example.com/A?Id=AbC&utm_source={site}&utm_medium=cpc&utm_campaign=x#Top\n"
        self.assertIn("1 links checked, 0 with problems", run(temp(link, ".txt")).stdout)

    def test_missing_column_stops(self):
        r = run(temp("Ad,Address\nA,https://example.com\n"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("no link column", r.stderr)


if __name__ == "__main__":
    unittest.main()

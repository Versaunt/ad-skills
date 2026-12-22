import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/brief-from-reviews"


def run(*args):
    return subprocess.run([sys.executable, "scripts/quotes.py", *args], cwd=HERE, capture_output=True, text=True)


def checked(brief):
    with tempfile.NamedTemporaryFile("w", suffix=".md") as f:
        f.write(brief)
        f.flush()
        return run("check", "sample/reviews.csv", f.name)


class BriefFromReviews(unittest.TestCase):
    def test_sample_brief_passes_and_is_called_small(self):
        r = run("check", "sample/reviews.csv", "sample/brief.md")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("All 6 quotes", r.stdout)
        self.assertIn("SMALL SAMPLE: 12", r.stdout)

    def test_catches_changed_words_wrong_row_and_missing_row(self):
        r = checked('"Stiff neck vanished" (row 13)\n"Stays cool." (row 2)\n"Stays cool."\n"Stays cool." (row 10)\n')
        self.assertEqual(r.returncode, 1)
        self.assertIn("3 of 4 quotes are wrong", r.stdout)
        self.assertIn("not in row 2, it is in row 10", r.stdout)
        self.assertIn("not in any row", r.stdout)

    def test_part_of_a_word_does_not_count(self):
        self.assertEqual(checked('"tire for two day" (row 5)').returncode, 1)

    def test_missing_column_stops(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv") as f:
            f.write("Rating,Name\n5,A\n")
            f.flush()
            r = run("list", f.name)
        self.assertEqual(r.returncode, 2)
        self.assertIn("review", r.stderr)


if __name__ == "__main__":
    unittest.main()

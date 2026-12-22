import importlib.util
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent.parent / "skills/read-ab-test"
sys.path.insert(0, str(HERE / "scripts"))
spec = importlib.util.spec_from_file_location("read_test_script", HERE / "scripts/read_test.py")
script = importlib.util.module_from_spec(spec)
spec.loader.exec_module(script)


def run(text=None, *args):
    with tempfile.NamedTemporaryFile("w", suffix=".csv") as f:
        f.write(text or (HERE / "sample/test.csv").read_text())
        f.flush()
        return subprocess.run([sys.executable, "scripts/read_test.py", f.name, *args], cwd=HERE, capture_output=True, text=True)


class ReadAbTest(unittest.TestCase):
    def test_textbook_z_test(self):
        # OpenIntro Statistics, mammogram study: 500 of 44,925 against 505 of 44,910; Z = -0.17, p = 0.865.
        # The book rounds its middle steps, so allow a little.
        self.assertAlmostEqual(script.p_value(500, 44925, 505, 44910), 0.865, delta=0.01)

    def test_textbook_sample_size(self):
        # Telling 10% from 15% at 5% two-sided with 80% power takes 686 per group.
        self.assertEqual(script.views_needed(0.10, 0.15), 686)

    def test_sample(self):
        out = run().stdout
        self.assertIn("NO WINNER YET", out)
        self.assertIn("Safe to switch off: Price opening.", out)

    def test_clear_winner(self):
        self.assertIn("WINNER: A.", run("Version,Views,Results\nA,10000,200\nB,10000,100\n").stdout)

    def test_refuses_early(self):
        out = run("Version,Views,Results\nA,300,9\nB,300,1\n").stdout
        self.assertIn("TOO EARLY", out)
        self.assertNotIn("WINNER:", out)

    def test_missing_column_stops(self):
        r = run("Version,Views\nA,10\nB,10\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("conversions", r.stderr)


if __name__ == "__main__":
    unittest.main()

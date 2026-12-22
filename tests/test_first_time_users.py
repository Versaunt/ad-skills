"""Problems a first-time user ran into. Each one stays fixed."""
import pathlib
import subprocess
import sys
import tempfile
import unittest

SKILLS = pathlib.Path(__file__).resolve().parent.parent / "skills"


def run(script, *args):
    """args that are (text,) tuples are written to a file first."""
    with tempfile.TemporaryDirectory() as d:
        paths = []
        for i, a in enumerate(args):
            if isinstance(a, tuple):
                p = pathlib.Path(d, f"{i}.csv")
                p.write_text(a[0], encoding="utf-8")
                a = str(p)
            paths.append(a)
        return subprocess.run([sys.executable, str(SKILLS / script), *paths], capture_output=True, text=True)


DAILY = "Campaign,Day,Cost,Impr.,Clicks,Conversions\n" + "".join(f"Leads,{d:02d}/12/2026,£{100 if d < 8 else 150}.00,5000,100,8\n" for d in range(1, 15))
RESULTS = "Day,Cost,Conversions\n" + "".join(f"2026-11-{d:02d},$50,2\n" for d in range(1, 29))
HISTORY = """Date & time,User,Changes
"Nov 2, 2026, 9:14 AM",priya@autopilotmedia.example,Budget raised
"Nov 3, 2026, 5:02 PM",desk@dentist.example,Ad paused
"Nov 20, 2026, 8:30 AM",desk@dentist.example,Ad enabled
"Nov 21, 2026, 1:00 AM",Auto-apply recommendations,Bid changed
"""


class FirstTimeUsers(unittest.TestCase):
    def test_day_first_dates_and_pounds(self):
        out = run("why-cpa-changed/scripts/why_cpa.py", (DAILY,), "2026-12-08")
        self.assertIn("from £12.50 to £18.75", out.stdout, out.stderr)
        self.assertNotIn("$", out.stdout)

    def test_front_desk_is_not_the_agency(self):
        script = "is-my-agency-working/scripts/changes.py"
        everyone = run(script, (HISTORY,), (RESULTS,)).stdout
        agency = run(script, (HISTORY,), (RESULTS,), "--agency", "autopilotmedia").stdout
        self.assertIn("no change by a person: 16 days", everyone)
        self.assertIn("no change by the agency: 26 days", agency)
        self.assertIn("| priya@autopilotmedia.example | agency |", agency)
        self.assertIn("| desk@dentist.example | someone else |", agency)
        self.assertEqual(run(script, (HISTORY,), (RESULTS,), "--agency", "nobody").returncode, 2)

    def test_words_with_vowel_marks_stay_whole(self):
        terms = "Search term,Cost,Conversions\nเทียนหอม ฟรี,$60,0\nเทียนไข ฟรี,$60,0\ncandles,$80,4\n"
        out = run("wasted-spend/scripts/wasted_spend.py", (terms,), "--brand", "none").stdout
        self.assertIn('"ฟรี"', out)
        self.assertNotIn('"เท"', out)

    def test_small_junk_is_mentioned(self):
        terms = "Search term,Cost,Conversions\nfree candles,$9,0\ncandles,$80,4\n"
        self.assertIn("free candles ($9.00)", run("wasted-spend/scripts/wasted_spend.py", (terms,), "--brand", "none").stdout)

    def test_returns_with_postage_and_resale(self):
        base = ["--price", "£45", "--cost", "14", "--shipping", "4.95", "--fee-pct", "1.5", "--fee-flat", "0.20", "--refunds", "30"]
        plain = run("break-even/scripts/break_even.py", *base).stdout
        resold = run("break-even/scripts/break_even.py", *base, "--resell", "100", "--return-cost", "3").stdout
        self.assertIn("£11.67", plain)  # 31.50 - 14 - 4.95 - 0.675 - 0.20
        self.assertIn("ASK", plain)
        self.assertIn("£14.97", resold)  # + 0.3 x (14 - 3)

    def test_a_stopped_ad_spent_nothing_lately(self):
        rows = "Ad name,Day,Amount spent (USD),Impressions,Link clicks\n"
        rows += "".join(f"Old ad,2026-12-{d:02d},10,2000,30\n" for d in range(1, 6)) + "".join(f"New ad,2026-12-{d:02d},10,2000,30\n" for d in range(1, 21))
        line = next(l for l in run("tired-ads/scripts/tired.py", (rows,)).stdout.splitlines() if l.startswith("| Old ad"))
        self.assertTrue(line.endswith("| $0.00 |"), line)


if __name__ == "__main__":
    unittest.main()

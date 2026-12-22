import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))
import adcsv  # noqa: E402


def read(text, need, want=(), encoding="utf-8"):
    with tempfile.NamedTemporaryFile("wb", suffix=".csv") as f:
        f.write(text.encode(encoding))
        f.flush()
        return adcsv.read(f.name, need, want)


class Shared(unittest.TestCase):
    def test_only_real_totals_rows_are_skipped(self):
        rows = read("Search term,Cost\ntotal gym parts,$5\nTotal: Search terms,$9\nTotals,$9\nTotal,$9\n", ["search_term", "cost"])
        self.assertEqual([r["search_term"] for r in rows], ["total gym parts"])

    def test_numbers(self):
        for text, want in {"$1,234.50": 1234.5, "1.234,50 €": 1234.5, "12,5": 12.5, "1,234": 1234, "12.3%": 0.123, "--": None, "": None, "(5.00)": -5}.items():
            got = adcsv.number(text)
            self.assertEqual(got if got is None else round(got, 6), want, text)

    def test_utf16_tab_export_with_title_lines(self):
        rows = read("Report\nDec 1\nCampaign\tCost\nA\t$10\n", ["campaign", "cost"], encoding="utf-16")
        self.assertEqual(rows, [{"campaign": "A", "cost": 10.0}])

    def test_link_clicks_win_over_all_clicks(self):
        rows = read("Campaign name,Clicks (all),Link clicks\nA,90,40\n", ["campaign", "clicks"])
        self.assertEqual(rows[0]["clicks"], 40)
        self.assertEqual(read("Campaign name,Clicks (destination)\nA,7\n", ["clicks"], ["campaign"])[0]["clicks"], 7)

    def test_currency_in_header(self):
        self.assertEqual(read("Campaign name,Amount spent (EUR)\nA,5\n", ["cost"], ["campaign"])[0]["cost"], 5)

    def test_summary_row_without_a_name_is_skipped(self):
        rows = read("Campaign name,Reporting starts,Amount spent (USD)\n,2026-12-01,30\nA,2026-12-01,10\nB,2026-12-01,20\n", ["campaign", "cost"], ["date"])
        self.assertEqual(sum(r["cost"] for r in rows), 30)

    def test_nothing_reported_is_not_zero(self):
        self.assertIsNone(adcsv.total([{"value": None}], "value"))

    def test_copies_match(self):
        self.assertEqual(subprocess.run([sys.executable, str(ROOT / "shared/sync.py"), "--check"], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()

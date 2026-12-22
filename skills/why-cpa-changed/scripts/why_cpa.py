"""Split a change in cost per result into price of views, click rate and conversion rate.

usage: why_cpa.py before.csv after.csv     two exports, one per period
       why_cpa.py daily.csv 2026-12-08     one export with a day column, and the day the second period starts
"""
import math
import sys

from adcsv import BadInput, money, ratio, read, run, table, total

NEED = ["cost", "impressions", "clicks", "conversions"]


def shape(rows):
    t = {f: total(rows, f) for f in NEED}
    if not all(t.values()):
        raise BadInput("one period has no cost, views, clicks or results, so there is no cost per result to compare. Pick a longer period.")
    return {**t, "cpm": t["cost"] / t["impressions"] * 1000, "ctr": t["clicks"] / t["impressions"], "cvr": t["conversions"] / t["clicks"], "cpa": t["cost"] / t["conversions"]}


def split(a, b):
    """Shares of the change that add up exactly: cost per result = price of views / (click rate x conversion rate)."""
    whole = math.log(b["cpa"] / a["cpa"])
    parts = {"cpm": math.log(b["cpm"] / a["cpm"]), "ctr": -math.log(b["ctr"] / a["ctr"]), "cvr": -math.log(b["cvr"] / a["cvr"])}
    scale = (b["cpa"] - a["cpa"]) / whole if abs(whole) > 1e-9 else 0
    return {k: v * scale for k, v in parts.items()}


def main():
    if len(sys.argv) != 3:
        raise BadInput(__doc__)
    first, second = sys.argv[1:]
    if second.lower().endswith((".csv", ".tsv", ".txt")):
        before, after = read(first, NEED, ["campaign"]), read(second, NEED, ["campaign"])
    else:
        rows = read(first, [*NEED, "date"], ["campaign"])
        before, after = [r for r in rows if r["date"] < second], [r for r in rows if r["date"] >= second]
        if not before or not after:
            raise BadInput(f"{second} leaves one side empty. Use a day inside the export, written like 2026-12-08.")
    a, b = shape(before), shape(after)
    parts = split(a, b)
    print(f"Cost per result went from {money(a['cpa'])} to {money(b['cpa'])} ({b['cpa'] / a['cpa'] - 1:+.0%}).\n")
    names = {"cpm": "Price of 1,000 views", "ctr": "Click rate", "cvr": "Results per click"}
    show = {"cpm": money, "ctr": lambda n: f"{n:.2%}", "cvr": lambda n: f"{n:.2%}"}
    print(table(["What moved", "Before", "After", "Change", "Its share of the cost change"],
                [[names[k], show[k](a[k]), show[k](b[k]), f"{b[k] / a[k] - 1:+.0%}", f"{parts[k]:+.2f}"] for k in sorted(parts, key=lambda k: -abs(parts[k]))]))
    print(f"\nResults: {a['conversions']:g} before, {b['conversions']:g} after. Cost: {money(a['cost'])} before, {money(b['cost'])} after.")
    if min(a["conversions"], b["conversions"]) < 30:
        print("SMALL SAMPLE: under 30 results in a period. This much change can be luck. Say so, and don't recommend a big move.")
    camps = {r.get("campaign") for r in before + after} - {None, ""}
    if len(camps) > 1:
        moved = []
        for c in camps:
            x, y = [r for r in before if r.get("campaign") == c], [r for r in after if r.get("campaign") == c]
            moved.append([c, ratio(total(x, "cost"), a["cost"]) or 0, ratio(total(y, "cost"), b["cost"]) or 0, ratio(total(x, "cost"), total(x, "conversions")), ratio(total(y, "cost"), total(y, "conversions"))])
        moved.sort(key=lambda m: -abs(m[2] - m[1]))
        print("\nWhere the money went:\n" + table(["Campaign", "Share before", "Share after", "Cost per result before", "After"], [[m[0], f"{m[1]:.0%}", f"{m[2]:.0%}", money(m[3]), money(m[4])] for m in moved[:10]]))


if __name__ == "__main__":
    run(main)

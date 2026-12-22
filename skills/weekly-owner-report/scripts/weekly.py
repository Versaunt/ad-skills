"""The numbers for a busy owner's weekly half page, and the one thing to do.

usage: weekly.py last_week.csv this_week.csv
       weekly.py two_weeks_by_day.csv 2026-12-14     the day this week starts
"""
import sys
from datetime import date

from adcsv import BadInput, money, ratio, read, run, table, total

NEED, WANT = ["cost", "conversions"], ["value", "campaign", "date"]
SMALL, WORSE, CHEAP = 30, 0.25, 0.7


def clean(rows):
    """Drop summary rows: once rows name a campaign, a row without one is a total."""
    return [r for r in rows if r.get("campaign")] if any(r.get("campaign") for r in rows) else rows


def weeks(first, second):
    if not second.lower().endswith((".csv", ".tsv", ".txt")):
        try:
            start = date.fromisoformat(second)
            rows = clean(read(first, [*NEED, "date"], WANT))
            before = [r for r in rows if date.fromisoformat(r["date"][:10]) < start]
            after = [r for r in rows if date.fromisoformat(r["date"][:10]) >= start]
        except ValueError:
            raise BadInput("dates must be written like 2026-12-14, both in the file and in the command.")
        if not before or not after:
            raise BadInput(f"{second} leaves one week empty. Use the first day of this week.")
    else:
        before, after = clean(read(first, NEED, WANT)), clean(read(second, NEED, WANT))
    lengths = [len({r.get("date") for r in week}) for week in (before, after)]
    if min(lengths) > 1 and lengths[0] != lengths[1]:
        raise BadInput(f"the two periods are {lengths[0]} and {lengths[1]} days long. Export two full weeks.")
    return before, after


def summary(rows):
    cost, results, value = total(rows, "cost"), total(rows, "conversions"), total(rows, "value")
    return {"cost": cost, "results": results, "value": value, "cpa": ratio(cost, results), "back": ratio(value, cost)}


def change(a, b):
    return f"{b / a - 1:+.0%}" if a and b is not None else "no comparison"


def one_thing(a, b, camps):
    """First rule that fits wins. The rules are written out in SKILL.md."""
    if b["cost"] and not b["results"]:
        return "Check tracking today: place a test order or lead and see that it shows up. Money was spent and no results are reported."
    limit = 2 * (a["cpa"] or b["cpa"] or 0)
    empty = [(y["cost"], c) for c, (x, y) in camps.items() if limit and not y["results"] and (y["cost"] or 0) >= limit]
    if empty:
        cost, name = max(empty)
        return f"Look at '{name}': it spent {money(cost)} and shows no results. Check its link and tracking, then pause it if both work."
    small = min(a["results"] or 0, b["results"] or 0) < SMALL
    if a["cpa"] and b["cpa"] and b["cpa"] >= (1 + WORSE) * a["cpa"]:
        if small:
            return "Change nothing yet. Results cost more, but there are too few to rule out luck. Look again next week."
        return "Find out why results cost more before touching budgets (the why-cpa-changed skill splits it up)."
    stars = [(y["results"], c, y["cpa"]) for c, (x, y) in camps.items() if len(camps) > 1 and (y["results"] or 0) >= SMALL and y["cpa"] <= CHEAP * b["cpa"]]
    if stars:
        _, name, cpa = max(stars)
        return f"Give '{name}' about 20% more daily budget: its results cost {money(cpa)} against {money(b['cpa'])} overall."
    return "Change nothing. Look again next week."


def main():
    if len(sys.argv) != 3:
        raise BadInput(__doc__)
    before, after = weeks(*sys.argv[1:])
    a, b = summary(before), summary(after)
    if a["cost"] is None or b["cost"] is None:
        raise BadInput("one week has no cost numbers. Add the cost or amount spent column.")
    count = lambda n: "not reported" if n is None else f"{n:g}"
    back = lambda n: "not reported" if n is None else money(n)
    print(table(["", "Last week", "This week", "Change"], [
        ["Spent", money(a["cost"]), money(b["cost"]), change(a["cost"], b["cost"])],
        ["Results", count(a["results"]), count(b["results"]), change(a["results"], b["results"])],
        ["Cost per result", money(a["cpa"]), money(b["cpa"]), change(a["cpa"], b["cpa"])],
        ["Sales the ad platform claims", money(a["value"]), money(b["value"]), change(a["value"], b["value"])],
        ["Claimed back per $1 spent", back(a["back"]), back(b["back"]), change(a["back"], b["back"])]]))
    names = sorted({r.get("campaign") for r in before + after} - {None, ""})
    camps = {c: tuple(summary([r for r in week if r.get("campaign") == c]) for week in (before, after)) for c in names}
    if len(camps) > 1:
        top = sorted(camps, key=lambda c: -abs((camps[c][1]["results"] or 0) - (camps[c][0]["results"] or 0)))[:5]
        print("\nBiggest changes by campaign:\n" + table(["Campaign", "Spent", "Results last week", "This week", "Cost per result last week", "This week"],
              [[c, money(camps[c][1]["cost"]), count(camps[c][0]["results"]), count(camps[c][1]["results"]), money(camps[c][0]["cpa"]), money(camps[c][1]["cpa"])] for c in top]))
    if min(a["results"] or 0, b["results"] or 0) < SMALL:
        print(f"\nSMALL SAMPLE: under {SMALL} results in a week. Changes this size can be luck.")
    print("\nONE THING TO DO: " + one_thing(a, b, camps))


if __name__ == "__main__":
    run(main)

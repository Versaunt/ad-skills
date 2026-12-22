"""Lay an ad account's change history next to its results, week by week.

Usage: python3 scripts/changes.py history.csv results.csv [--agency "sam@agency.example,Priya"]
--agency: whose work to judge. Everyone else, like your own front desk, is counted apart.
history: Google Ads change history or Meta activity history. results: one row per day with cost and results.
"""
import csv
import datetime as dt
import io
import re
import sys
from collections import Counter

from adcsv import BadInput, _decode, dates, money, ratio, read, run, table, total

WHEN = ["date & time", "date and time", "date/time", "date", "day", "time"]
WHO = ["user", "changed by", "actor", "made by"]
WHAT = ["changes", "change", "activity", "event", "activity details", "change details"]
AUTO = r"auto|\brule|script|system|recommendation|^meta$|^facebook$|^google( ads)?$"
KINDS = [("budget", r"budget"), ("bidding", r"bid|target cpa|target roas|cost cap"), ("on/off", r"paus|enabl|turned|status|resum|remov"),
         ("who sees it", r"keyword|audience|target|location|placement|negative|age|schedule"), ("ads", r"\bads?\b|creative|headline|asset|image|video")]
def automatic(who):
    return "@" not in who and bool(re.search(AUTO, who, re.I))  # an address is a person, even at autopilotmedia.example


GAP, FEW_WEEKS, FEW_RESULTS, CLEAR = 14, 4, 30, 0.2  # days; weeks and results per side; a 20% difference


def history(path):
    lines = list(csv.reader(io.StringIO(_decode(path)), delimiter="\t" if "\t" in _decode(path)[:2000] else ","))
    for i, line in enumerate(lines[:15]):
        heads = [h.strip().lower() for h in line]
        col = [next((heads.index(a) for a in names if a in heads), None) for names in (WHEN, WHO, WHAT)]
        if None not in col:
            break
    else:
        raise BadInput(f"{path}: need a date, who made the change (User or Changed by) and what changed (Changes or Activity).")
    rows = [[l[c].strip() for c in col] for l in lines[i + 1:] if len(l) > max(col) and l[col[0]].strip()]
    if not rows:
        raise BadInput(f"{path}: no changes listed. Check the date range. An empty history also means nothing to read.")
    return [(d, who or "not named", what) for d, (_, who, what) in zip(dates([r[0] for r in rows], path), rows)]


def main():
    if len(sys.argv) not in (3, 5) or (len(sys.argv) == 5 and sys.argv[3] != "--agency"):
        raise BadInput('Give two files: the change history, then results by day. Then, if you know them, the agency\'s names: --agency "sam@agency.example".')
    names = [n.strip().lower() for n in sys.argv[4].split(",") if n.strip()] if len(sys.argv) == 5 else []
    results = read(sys.argv[2], ["date", "cost", "conversions"])
    for row, day in zip(results, dates([r["date"] for r in results], sys.argv[2])):
        row["date"] = day
    start, end = min(r["date"] for r in results), max(r["date"] for r in results)
    changes = [c for c in history(sys.argv[1]) if start <= c[0] <= end]
    days = (end - start).days + 1
    ours = [c for c in changes if names and not automatic(c[1]) and not any(n in c[1].lower() for n in names)]
    people = [c for c in changes if not automatic(c[1]) and c not in ours]
    robots = [c for c in changes if automatic(c[1])]
    if names and not people:
        raise BadInput(f"nobody in the history matches {', '.join(names)}. Names in it: {', '.join(sorted({c[1] for c in changes}))}.")
    who = "the agency" if names else "people"
    print(f"{start} to {end} ({days} days): {len(changes)} changes, {len(people)} by {who}, {len(robots)} automatic" + (f", {len(ours)} by others." if names else ".") + "\n")
    print(table(["Who", "Type", "Changes"], [[w, "automatic" if automatic(w) else "person" if not names else "agency" if any(x in w.lower() for x in names) else "someone else", n] for w, n in Counter(c[1] for c in changes).most_common()]) + "\n")
    kind = lambda text: next((k for k, p in KINDS if re.search(p, text, re.I)), "other")
    by_people, by_auto = Counter(kind(c[2]) for c in people), Counter(kind(c[2]) for c in robots)
    print(table(["What changed", who[:1].upper() + who[1:], "Automatic"], [[k, by_people[k], by_auto[k]] for k in [*(k for k, _ in KINDS), "other"] if by_people[k] + by_auto[k]]) + "\n")
    marks = [start - dt.timedelta(1), *sorted({c[0] for c in people}), end + dt.timedelta(1)]
    gaps = [(a + dt.timedelta(1), b - dt.timedelta(1), (b - a).days - 1) for a, b in zip(marks, marks[1:])]
    print(f"Longest stretch with no change by {who if names else 'a person'}: {max(g[2] for g in gaps)} days.")
    for a, b, n in gaps:
        if n >= GAP:
            print(f"GAP: {a} to {b}, {n} days, {sum(a <= c[0] <= b for c in robots)} automatic changes in it.")
    weeks = []
    for i in range(days // 7):  # whole weeks only
        a = start + dt.timedelta(7 * i)
        inweek = [r for r in results if 0 <= (r["date"] - a).days < 7]
        count = sum(0 <= (c[0] - a).days < 7 for c in people)
        auto = sum(0 <= (c[0] - a).days < 7 for c in robots)
        weeks.append((a, count, auto, total(inweek, "cost"), total(inweek, "conversions")))
    print("\n" + table(["Week of", f"By {who}", "Automatic", "Cost", "Results", "Cost per result"],
                       [[a, p, q, money(c), "not reported" if r is None else f"{r:g}", money(ratio(c, r))] for a, p, q, c, r in weeks]))
    middle = sorted(w[1] for w in weeks)[len(weeks) // 2] if weeks else 0
    sides = {"busy": [], "quiet": []}
    for this, after in zip(weeks, weeks[1:]):  # a change needs time, so look at the week after
        if after[3] is not None and after[4] is not None:
            sides["busy" if this[1] > middle else "quiet"].append(after)
    print(f"\nThe week after a busy week against the week after a quiet one (busy = {who} made more than {middle}):")
    cost = {}
    for name, group in sides.items():
        spent, got = sum(w[3] for w in group), sum(w[4] for w in group)
        cost[name] = ratio(spent, got)
        print(f"- after {name}: {len(group)} weeks, {got:g} results, {money(cost[name])} each")
    if any(len(g) < FEW_WEEKS or sum(w[4] for w in g) < FEW_RESULTS for g in sides.values()):
        print(f"SMALL SAMPLE: each side needs {FEW_WEEKS} weeks and {FEW_RESULTS} results. This can't say if busy weeks did anything.")
    elif cost["busy"] and cost["quiet"] and abs(cost["busy"] / cost["quiet"] - 1) >= CLEAR:
        print("Cost per result was " + ("lower" if cost["busy"] < cost["quiet"] else "higher") + " after busy weeks. A link, not proof: people often make changes when results are already moving.")
    else:
        print("No clear difference between them.")


run(main)

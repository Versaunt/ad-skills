"""Find ads people have seen too often, each one judged against its own first good week.

usage: tired.py ads_by_day.csv
"""
import math
import sys
from datetime import date, timedelta

from adcsv import ALIASES, BadInput, money, ratio, read, run, table, total

ALIASES["clicks"] = ["link clicks", "clicks (destination)", "clicks"]
MIN_DAYS, MIN_VIEWS = 14, 2000
CTR_DROP, FREQUENCY_UP, COST_UP = 0.20, 0.15, 0.20
GOOD = 0.75  # a good week clicks at least this well compared with the whole file
ORDER = ["TIRED", "WATCH", "NEVER WORKED", "TOO EARLY", "FINE", "STOPPED"]


def day(text):
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        raise BadInput(f"can't read the date '{text}'. Export by day, with dates written like 2026-12-08.")


def stats(rows):
    views, clicks, cost = (total(rows, f) or 0 for f in ("impressions", "clicks", "cost"))
    results = total(rows, "conversions")
    seen = [r for r in rows if r.get("frequency") is not None and r["impressions"]]
    return {"views": views, "clicks": clicks, "cost": cost, "results": results or 0,
            "ctr": ratio(clicks, views), "cpm": ratio(cost * 1000, views), "cpa": ratio(cost, results),
            "frequency": ratio(sum(r["frequency"] * r["impressions"] for r in seen), sum(r["impressions"] for r in seen))}


def good(week, whole):
    if week["views"] < MIN_VIEWS:
        return False
    cheap = week["results"] >= 3 and whole["cpa"] and week["cpa"] <= whole["cpa"]
    return cheap or week["ctr"] >= GOOD * (whole["ctr"] or 0)


def beyond_luck(then, now):
    pooled = (then["clicks"] + now["clicks"]) / (then["views"] + now["views"])
    error = math.sqrt(max(pooled * (1 - pooled), 0) * (1 / then["views"] + 1 / now["views"]))
    return error > 0 and (then["ctr"] - now["ctr"]) / error >= 2


def judge(rows, whole, end):
    """(verdict, first good week, last 7 days)."""
    first, last = min(r["day"] for r in rows), max(r["day"] for r in rows)
    span = lambda start: stats([r for r in rows if start <= r["day"] < start + timedelta(7)])
    recent = last - timedelta(6)
    now = span(recent)
    if (end - last).days >= 7:
        return "STOPPED", None, now
    if (last - first).days + 1 < MIN_DAYS or stats(rows)["views"] < 2 * MIN_VIEWS:
        return "TOO EARLY", None, now
    weeks = [span(first + timedelta(i)) for i in range(0, (recent - first).days - 6, 7)]
    base = next((w for w in weeks if good(w, whole)), None)
    if base is None:
        return ("TOO EARLY" if good(now, whole) else "NEVER WORKED"), None, now
    if now["views"] < MIN_VIEWS:
        return "TOO EARLY", base, now
    if not (now["ctr"] <= (1 - CTR_DROP) * base["ctr"] and beyond_luck(base, now)):
        return "FINE", base, now
    often = base["frequency"] and now["frequency"] and now["frequency"] >= (1 + FREQUENCY_UP) * base["frequency"]
    key = cost_key(base, now)
    dearer = base[key] and now[key] >= (1 + COST_UP) * base[key]
    return ("TIRED" if often or dearer else "WATCH"), base, now


def cost_key(base, now):
    return "cpa" if min(base["results"], now["results"]) >= 10 else "cpm"


def main():
    if len(sys.argv) != 2:
        raise BadInput(__doc__)
    rows = read(sys.argv[1], ["date", "ad", "cost", "impressions", "clicks"], ["campaign", "ad_group", "frequency", "conversions"])
    ads = {}
    for r in rows:
        if r["ad"] and r["date"] and r["impressions"]:
            r["day"] = day(r["date"])
            ads.setdefault((r.get("campaign", ""), r.get("ad_group", ""), r["ad"]), []).append(r)
    if not ads:
        raise BadInput("no rows have an ad name, a day and views. Export one row per ad per day.")
    used = [r for group in ads.values() for r in group]
    whole, end = stats(used), max(r["day"] for r in used)
    names = [key[2] for key in ads]
    out = []
    for key, group in ads.items():
        verdict, base, now = judge(group, whole, end)
        name = key[2] if names.count(key[2]) == 1 else f"{key[2]} ({key[1] or key[0]})"
        kind = cost_key(base, now) if base else "cpm"
        def pair(field, show):
            after = show(now[field]) if now[field] is not None else "not reported"
            return f"{show(base[field])} to {after}" if base and base[field] is not None else after
        cost = pair(kind, money) + (" per result" if kind == "cpa" else " per 1,000 views")
        out.append((ORDER.index(verdict), -now["cost"], [name, verdict, pair("ctr", lambda n: f"{n:.2%}"), pair("frequency", lambda n: f"{n:.2f}"), cost, money(sum(r["cost"] or 0 for r in group if (end - r["day"]).days < 7))]))
    print(f"{len(ads)} ads, up to {end}. Each is compared with its own first good week.\n")
    print(table(["Ad", "Verdict", "Click rate", "Frequency", "Cost", "Spent, last 7 days"], [o[2] for o in sorted(out)]))
    if "frequency" not in used[0]:
        print("\nNo Frequency column, so only cost was checked. Add Frequency to the export.")


if __name__ == "__main__":
    run(main)

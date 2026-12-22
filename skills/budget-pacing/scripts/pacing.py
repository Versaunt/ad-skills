"""Is this month's ad spend on track, how much is left per day, and when does the money run out?

usage: pacing.py daily.csv --budget 3000 --today 2026-12-22
       daily.csv  one row per day (or per day and campaign) with date and cost columns
       --today    today's date. Today is not finished, so the math stops at yesterday.
"""
import argparse
import calendar
import math
from datetime import date, datetime, timedelta

from adcsv import BadInput, money, read, run

CLOSE = 0.05  # within 5% of the budget counts as on track: normal day-to-day swings are bigger than that
FORMATS = ["%Y-%m-%d", "%m/%d/%Y", "%b %d, %Y", "%B %d, %Y", "%a, %b %d, %Y"]


def day(text):
    for f in FORMATS:
        try:
            return datetime.strptime(text, f).date()
        except ValueError:
            pass
    raise BadInput(f"can't read the date '{text}'. Export dates as 2026-12-31, one row per day.")


def main():
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("path")
    p.add_argument("--budget", type=float)
    p.add_argument("--today")
    args = p.parse_args()
    if not args.budget or args.budget <= 0 or not args.today:
        raise BadInput("give the month's budget and today's date: --budget 3000 --today 2026-12-22")
    today = day(args.today)
    rows = read(args.path, ["date", "cost"])
    spend, blank = {}, 0
    for r in rows:
        if r["cost"] is None:
            blank += 1
        else:
            d = day(r["date"])
            spend[d] = spend.get(d, 0) + r["cost"]
    if blank:
        raise BadInput(f"{blank} rows have no cost number. Export again with the cost column filled.")
    if max(spend) > today:
        raise BadInput(f"the export has a row for {max(spend)}, after today ({today}). Check --today and the date format.")
    first, yesterday = today.replace(day=1), today - timedelta(days=1)
    month_days = calendar.monthrange(today.year, today.month)[1]
    spent = sum(v for d, v in spend.items() if first <= d <= yesterday)
    days_left = month_days - today.day + 1
    left = args.budget - spent
    if yesterday >= first and max(spend) < yesterday:
        raise BadInput(f"the export ends on {max(spend)}. Export through {yesterday} (if ads were off, add rows with cost 0).")
    start = max(yesterday - timedelta(days=6), min(spend))
    if start > yesterday:
        raise BadInput("there is no finished day in the export yet, so there is no pace. Try again tomorrow.")
    window = [start + timedelta(days=i) for i in range((yesterday - start).days + 1)]
    pace = sum(spend.get(d, 0) for d in window) / len(window)
    projected = spent + pace * days_left
    gap = projected - args.budget
    status = "OVER" if gap > args.budget * CLOSE else "UNDER" if gap < -args.budget * CLOSE else "ON TRACK"

    print(f"{status}: at this pace {today:%B} ends near {money(projected)} against a budget of {money(args.budget)} ({gap / args.budget:+.0%}).\n")
    print(f"Spent through {yesterday}: {money(spent)} ({spent / args.budget:.0%} of budget, {(today.day - 1) / month_days:.0%} of the month gone).")
    print(f"Pace, average of the last {len(window)} days: {money(pace)} a day.")
    print(f"Days left, today included: {days_left} of {month_days}.")
    if left <= 0:
        print(f"The budget is used up, {money(-left)} over. Daily amount left: $0.00.")
    else:
        print(f"Daily amount left: {money(left / days_left)} a day ({money(left)} remaining).")
        if pace:
            out = yesterday + timedelta(days=math.ceil(round(left / pace, 6)))
            if out.month == today.month and out.year == today.year:
                print(f"At this pace the money runs out on {out:%B} {out.day}.")
            else:
                print(f"At this pace the money lasts past the end of the month, leaving {money(args.budget - projected)}.")
        else:
            print("Nothing was spent in the last days, so there is no run-out date. Check that the ads are running.")
    if today in spend:
        print(f"Spent so far today: {money(spend[today])} (not in the numbers above).")
    if len(window) < 7:
        print(f"SMALL SAMPLE: the pace comes from only {len(window)} days.")
    if min(spend) > first:
        print(f"CHECK: the export starts on {min(spend)}. If ads ran earlier this month, export from {first}.")
    gaps = sum(first + timedelta(days=i) not in spend for i in range((yesterday - first).days + 1) if first + timedelta(days=i) >= min(spend))
    if gaps:
        print(f"CHECK: {gaps} days this month have no row and were counted as $0.00.")


if __name__ == "__main__":
    run(main)

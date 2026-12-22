"""Store orders against the sales an ad platform claims, day by day.

usage: mismatch.py store.csv platform.csv
  store.csv     one row per order, or a day column and an orders column
  platform.csv  the ad export by day, with purchases
"""
import math
import sys
from datetime import date, timedelta
from statistics import median

from adcsv import ALIASES, BadInput, read, run, table

ALIASES["date"] += ["created at", "order date"]
ALIASES["ad"] = ["name", "order id", "order number", "order"]  # borrowed to hold the order number
PURCHASES = [a for a in ALIASES["conversions"] if a != "orders"]
LOW, HIGH, OVER, MIN_ORDERS, SHIFT, RECENT = 0.4, 2.0, 1.2, 5, 0.25, 7


def day(text):
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        raise BadInput(f"can't read the date '{text}'. Export with dates written like 2026-12-08.")


def store_days(path):
    ALIASES["conversions"] = ["orders"]
    rows = [r for r in read(path, ["date"], ["conversions", "ad"]) if r["date"]]
    if rows and "conversions" in rows[0]:
        if any(r["conversions"] is None for r in rows):
            raise BadInput(f"{path}: a day has no order count. Type 0 if there were none.")
        out = {}
        for r in rows:
            out[day(r["date"])] = out.get(day(r["date"]), 0) + r["conversions"]
        return out
    if not rows or "ad" not in rows[0]:
        raise BadInput(f"{path}: need an Orders column, or one row per order with its order number (Name or Order ID).")
    seen = {}
    for r in rows:  # an order with several items has several rows
        seen.setdefault(r["ad"], day(r["date"]))
    return {d: list(seen.values()).count(d) for d in seen.values()}


def platform_days(path):
    ALIASES["conversions"] = PURCHASES
    out = {}
    for r in read(path, ["date", "conversions"]):
        if r["date"]:
            d = day(r["date"])
            out.setdefault(d, None)
            if r["conversions"] is not None:
                out[d] = (out[d] or 0) + r["conversions"]
    return out


def flag(sold, claimed, usual):
    expected = sold * usual
    got = claimed or 0
    if expected >= MIN_ORDERS and got < LOW * expected:
        return "tracking may have dropped"
    if got >= MIN_ORDERS and got > OVER * sold:
        return "claims more than the store sold: check for double counting"
    if got >= MIN_ORDERS and usual and got > HIGH * expected:
        return "far more than usual: check for double counting"
    return None


def trend(days):
    """days: (sold, claimed) for the ordinary days, oldest first."""
    early, late = days[:-RECENT], days[-RECENT:]
    s1, c1 = (sum(d[i] for d in early) for i in (0, 1))
    s2, c2 = (sum(d[i] for d in late) for i in (0, 1))
    if len(early) < RECENT or not all((s1, c1, s2, c2)):
        return "CAN'T TELL whether the gap is new: need about 14 shared days with orders and claims."
    before, now = c1 / s1, c2 / s2
    words = f"claimed per 100 orders was {before * 100:.0f} before and {now * 100:.0f} in the last {RECENT} ordinary days."
    if abs(now / before - 1) < SHIFT:
        return "STEADY: " + words
    error = math.sqrt(1 / s1 + 1 / c1 + 1 / s2 + 1 / c2)
    return ("NEW: " if abs(math.log(now / before)) > 2 * error else "CAN'T TELL, could be luck: ") + words


def main():
    if len(sys.argv) != 3:
        raise BadInput(__doc__)
    store, ads = store_days(sys.argv[1]), platform_days(sys.argv[2])
    if not store or not ads:
        raise BadInput("one file has no dated rows.")
    start, end = max(min(store), min(ads)), min(max(store), max(ads))
    days = [start + timedelta(i) for i in range((end - start).days + 1)]
    if len(days) < 7:
        raise BadInput(f"the files share {len(days)} days. Export at least 7 of the same days, 28 is better.")
    pairs = [(d, store.get(d, 0), ads.get(d)) for d in days]
    shares = [(c or 0) / s for _, s, c in pairs if s]
    if not shares:
        raise BadInput("the store file has no orders on the shared days.")
    usual = median(shares)
    flagged = [(d, s, c, why) for d, s, c in pairs if (why := flag(s, c, usual))]
    sold, claimed = sum(p[1] for p in pairs), sum(p[2] or 0 for p in pairs)
    if not sold:
        raise BadInput("the store file has no orders on the shared days.")
    print(f"{start} to {end}, {len(days)} days. Store: {sold:g} orders. Ad platform claims: {claimed:g}.")
    print(f"Gap: {sold - claimed:g} orders the platform does not claim ({claimed / sold:.0%} claimed). A usual day: {usual:.0%}.\n")
    odd = {f[0] for f in flagged}
    print(trend([(s, c or 0) for d, s, c in pairs if d not in odd]))
    if flagged:
        print("\nDays to check:\n" + table(["Day", "Store orders", "Claimed", "Why"], [[d, f"{s:g}", "none reported" if c is None else f"{c:g}", why] for d, s, c, why in flagged]))
        if any((end - d).days < 3 for d in odd):
            print("A day in the last 3 may still fill in. Look again later.")
    else:
        print("\nNo day stands out as broken tracking.")


if __name__ == "__main__":
    run(main)

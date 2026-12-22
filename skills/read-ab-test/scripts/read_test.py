"""Is the difference between two or more versions real, or luck?

usage: read_test.py test.csv [--on results|clicks|after-click]
  results      results per view (default)
  clicks       clicks per view
  after-click  results per click
"""
import math
import sys
from statistics import NormalDist

from adcsv import ALIASES, BadInput, money, ratio, read, run, table, total

ALIASES["ad"] = ["version", "variant", "variation", "ad name", "ad"]
ALIASES["impressions"] = ["impressions", "impr.", "views", "visitors"]
MODES = {"results": ("conversions", "impressions"), "clicks": ("clicks", "impressions"), "after-click": ("conversions", "clicks")}
MIN_EXPECTED, MIN_DAYS, ALPHA = 20, 7, 0.05


def p_value(k1, n1, k2, n2):
    """Two-sided two-proportion z-test: how often luck alone makes a gap at least this big."""
    pooled = (k1 + k2) / (n1 + n2)
    error = math.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    return math.erfc(abs(k1 / n1 - k2 / n2) / error / math.sqrt(2)) if error else 1.0


def chance(p):
    if p < 0.01:
        return "under 1 time in 100"
    return "often: looks like luck" if p >= 0.5 else f"about {round(p * 100)} times in 100"


def views_needed(p1, p2, alpha=ALPHA, power=0.8):
    """Views per version to catch a real gap of this size 80% of the time."""
    z = NormalDist().inv_cdf
    mean = (p1 + p2) / 2
    spread = z(1 - alpha / 2) * math.sqrt(2 * mean * (1 - mean)) + z(power) * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return math.ceil((spread / (p1 - p2)) ** 2)


def main():
    args = sys.argv[1:]
    mode = "results"
    if "--on" in args:
        i = args.index("--on")
        mode = args[i + 1] if i + 1 < len(args) else ""
        del args[i:i + 2]
    if len(args) != 1 or mode not in MODES:
        raise BadInput(__doc__)
    hit, tries = MODES[mode]
    rows = [r for r in read(args[0], ["ad", hit, tries], ["impressions", "clicks", "conversions", "cost", "date"]) if r["ad"]]
    versions = []
    for name in dict.fromkeys(r["ad"] for r in rows):
        mine = [r for r in rows if r["ad"] == name]
        k, n = total(mine, hit), total(mine, tries)
        if k is None or not n:
            raise BadInput(f"'{name}' has no number for {hit} or {tries}. If it really is zero, type 0.")
        if not 0 <= k <= n:
            raise BadInput(f"'{name}' has more {hit} than {tries} ({k:g} of {n:g}). Check the columns.")
        versions.append({"name": name, "k": k, "n": n, "rate": k / n, "cost": total(mine, "cost")})
    if len(versions) < 2:
        raise BadInput("need at least two versions, each with its own name.")
    versions.sort(key=lambda v: -v["rate"])
    best, others = versions[0], versions[1:]
    pairs = len(versions) * (len(versions) - 1) // 2  # Bonferroni: more versions, more chances to get lucky
    for v in others:
        v["p"] = min(1.0, p_value(best["k"], best["n"], v["k"], v["n"]) * pairs)
    pooled = sum(v["k"] for v in versions) / sum(v["n"] for v in versions)
    days = len({r["date"] for r in rows if r.get("date")})
    early = min(v["n"] for v in versions) * pooled < MIN_EXPECTED or 0 < days < MIN_DAYS
    beaten = [] if early else [v for v in others if v["p"] < ALPHA]
    won = len(beaten) == len(others)

    if won:
        print(f"WINNER: {best['name']}.")
    else:
        print("TOO EARLY. Don't name a winner." if early else "NO WINNER YET.")
    print(f"Measured: {hit} per {tries[:-1]}.\n")
    print(table(["Version", tries.title(), hit.title(), "Rate", "Cost per " + hit[:-1], "Luck alone makes this gap"],
                [[v["name"], f"{v['n']:g}", f"{v['k']:g}", f"{v['rate']:.2%}", money(ratio(v["cost"], v["k"])),
                  "leader" if v is best else chance(v["p"])] for v in versions]))
    if early:
        print(f"\nEarly means: under {MIN_DAYS} days, or a version has had too few {tries} to expect {MIN_EXPECTED} {hit}.")
        short = max(0, math.ceil(MIN_EXPECTED / pooled - min(v["n"] for v in versions))) if pooled else None
        if short:
            print(f"The smallest version needs about {short:,} more {tries} before it can be read at all.")
    if beaten and not won:
        print("\nSafe to switch off: " + ", ".join(v["name"] for v in beaten) + ".")
    if not won:
        rival = max(others, key=lambda v: v["p"])
        if best["rate"] == rival["rate"]:
            print("\nThe top two are level, so there is no gap to measure yet.")
        else:
            need = views_needed(best["rate"], rival["rate"], ALPHA / pairs)
            more = sum(max(0, need * v["rate"] - v["k"]) for v in (best, rival))
            print(f"\nTo settle {best['name']} against {rival['name']}: about {need:,} {tries} each, roughly {math.ceil(more):,} more {hit} between them,"
                  " if today's gap is real. Gaps often shrink as data comes in.")
    if max(v["n"] for v in versions) > 3 * min(v["n"] for v in versions):
        print(f"\nUNEVEN: one version got over 3 times the {tries} of another, so the platform picked favorites. Treat this as a hint, not a test.")
    if not days:
        print(f"\nThe file has no dates. Ask how long the test ran; under {MIN_DAYS} days is too short.")


if __name__ == "__main__":
    run(main)

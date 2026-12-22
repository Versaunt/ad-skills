"""Find search terms that cost money and brought nothing, and the negative keywords that would stop them.

usage: wasted_spend.py terms.csv --brand "north peak,northpeak" [--times 2]
       --brand  your own business names, comma separated (--brand none if you have no name)
       --times  how many "costs per result" must be spent with no result before a word or term is flagged
"""
import argparse
import re

from adcsv import BadInput, money, read, run, table, total

FILLER = set("a an and at by for from how in is it me my near of on or the to what where with you your".split())


def words(text):
    return re.findall(r"[^\s,;:!?()\[\]{}\"/\\|<>@#%^*=~`]+", text.lower().replace(".", ""))  # keeps accents and vowel marks


def is_brand(term, brands):
    joined = " " + " ".join(words(term)) + " "
    return any(f" {b} " in joined or b.replace(" ", "") in joined.replace(" ", "") for b in brands)


def main():
    p = argparse.ArgumentParser(usage=__doc__)
    p.add_argument("path")
    p.add_argument("--brand")
    p.add_argument("--times", type=float, default=2.0)
    args = p.parse_args()
    if not args.brand:
        raise BadInput('tell me your business name so it is never blocked: --brand "north peak" (or --brand none).')
    brands = [] if args.brand.lower() == "none" else [" ".join(words(b)) for b in args.brand.split(",") if words(b)]
    rows = read(args.path, ["search_term", "cost", "conversions"], ["keyword", "clicks"])
    cost, results = total(rows, "cost"), total(rows, "conversions")
    if not cost:
        raise BadInput("the export shows no cost, so there is no wasted money to find. Check the columns and date range.")
    if not results:
        raise BadInput("the export shows no results at all. Check that conversion tracking works before blocking any search.")
    per_result = cost / results
    floor = per_result * args.times
    terms = {}
    for r in rows:
        t = terms.setdefault(" ".join(words(r["search_term"])), {"cost": 0, "results": 0, "unknown": False})
        t["cost"] += r["cost"] or 0
        t["results"] += r["conversions"] or 0
        t["unknown"] |= r["conversions"] is None or r["cost"] is None
    keywords = {" ".join(words(r.get("keyword") or "")) for r in rows} - {""}
    protected = {w for text in [*brands, *keywords] for w in text.split()} | FILLER
    protected |= {w for name, t in terms.items() if t["results"] > 0 or t["unknown"] for w in name.split()}
    protected |= {w + "s" for w in protected} | {w[:-1] for w in protected if w.endswith("s")}  # never block "shoe" if "shoes" sells
    dead = {n: t for n, t in terms.items() if n and not t["results"] and not t["unknown"] and not is_brand(n, brands)}

    left, picked = dict(dead), []
    while True:
        groups = {}
        for name, t in left.items():
            for w in set(name.split()) - protected:
                if len(w) > 1 and not w.isdigit():
                    groups.setdefault(w, []).append(name)
        worth = [(sum(left[n]["cost"] for n in ns), w, ns) for w, ns in groups.items() if len(ns) > 1]
        worth = [g for g in worth if g[0] >= floor]
        if not worth:
            break
        spent, word, names = max(worth)
        picked.append((word, spent, sorted(names, key=lambda n: -left[n]["cost"])))
        for n in names:
            del left[n]
    singles = sorted(((n, t["cost"]) for n, t in left.items() if t["cost"] >= floor), key=lambda x: -x[1])
    theirs = [s for s in singles if s[0] in keywords]
    singles = [s for s in singles if s[0] not in keywords]

    print(f"Spend {money(cost)}, {results:g} results, {money(per_result)} per result.")
    print(f"Flagged only after {money(floor)} ({args.times:g} x cost per result) with no result.\n")
    if results < 15:
        print("SMALL SAMPLE: under 15 results in this export, so the cost per result is shaky. Use a longer date range if you can.\n")
    found = sum(s for _, s, _ in picked) + sum(c for _, c in singles)
    print(f"Money on searches to block: {money(found)} ({found / cost:.0%} of spend).\n")
    if picked:
        print("Words that show up only in searches that never sold:")
        print(table(["Word", "Money", "Searches", "Biggest ones"], [[w, money(s), len(ns), "; ".join(ns[:3])] for w, s, ns in picked]))
    if singles:
        print("\nSingle searches:\n" + table(["Search", "Money"], [[n, money(c)] for n, c in singles]))
    if picked or singles:
        print('\nPaste into negative keywords ("..." is phrase match, [...] is exact match):\n```')
        print("\n".join([f'"{w}"' for w, _, _ in picked] + [f"[{n}]" for n, _ in singles]) + "\n```")
    if theirs:
        print("\nThese are keywords you bid on, so they are not in the list. Check the page and offer, or pause them:")
        print(table(["Keyword", "Money"], [[n, money(c)] for n, c in theirs]))
    early = sorted(((t["cost"], n) for n, t in left.items() if t["cost"] < floor), reverse=True)
    print(f"\nToo early to judge: {len(early)} searches with no result, {money(sum(c for c, _ in early))} together.")
    if early:
        print("The biggest: " + "; ".join(f"{n} ({money(c)})" for c, n in early[:8]) + ".")
    unknown = sum(t["unknown"] for t in terms.values())
    if unknown:
        print(f"{unknown} searches had no cost or result number and were left alone.")
    print("Google hides rare searches, so this export does not show every one.")


if __name__ == "__main__":
    run(main)

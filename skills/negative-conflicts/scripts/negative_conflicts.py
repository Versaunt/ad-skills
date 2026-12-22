"""Find negative keywords that block a keyword you bid on or a search that already sold.

usage: negative_conflicts.py negatives.csv sellers.csv [--microsoft]
       negatives  a column "Negative keyword" or "Keyword" (or a .txt file, one per line)
       sellers    a search terms export with conversions, or a keyword export
       --microsoft  negatives with no match type are read as phrase (Microsoft's default), not broad
"""
import sys

from adcsv import BadInput, _decode, read, run, table

BLANK = {"", "-", "--", None}
RANK = ["broad", "phrase", "exact"]


def words(text):
    return text.lower().replace(".", "").replace("[", " ").replace("]", " ").replace('"', " ").split()


def blocks(negative, match, search):
    """Google's negative match rules. No plurals or other close variants. Only the first 16 words of a search count."""
    n, s = words(negative), words(search)
    if match == "exact":
        return n == s
    s = s[:16]
    if match == "phrase":
        return any(s[i:i + len(n)] == n for i in range(len(s) - len(n) + 1))
    return set(n) <= set(s)


def load_negatives(path, default):
    if path.lower().endswith(".txt"):
        rows = [{"keyword": l.strip()} for l in _decode(path).splitlines() if l.strip()]
    else:
        rows = read(path, ["keyword"], ["match_type", "campaign", "ad_group"])
    out = []
    for r in rows:
        text, said = r["keyword"].strip(), (r.get("match_type") or "").lower()
        if text[:1] == "[" or "exact" in said:
            match = "exact"
        elif text[:1] == '"' or "phrase" in said:
            match = "phrase"
        else:
            match = "broad" if "broad" in said else default
        if words(text):
            out.append({**r, "keyword": " ".join(words(text)), "match": match, "assumed": match == default and default not in said and text[:1] not in '["'})
    if not out:
        raise BadInput(f"{path}: no negative keywords in it.")
    return out


def load_sellers(path):
    try:
        rows = read(path, ["search_term"], ["conversions", "value", "campaign", "ad_group"])
    except BadInput:
        try:
            rows = read(path, ["keyword"], ["conversions", "value", "campaign", "ad_group"])
        except BadInput:
            raise BadInput(f"{path}: needs a 'Search term' column (with Conversions) or a 'Keyword' column.")
        return [{**r, "text": r["keyword"].lstrip("+")} for r in rows], "keywords"
    if all(r.get("conversions") is None for r in rows):
        raise BadInput(f"{path}: no conversion numbers. Add the Conversions column to the search terms report.")
    return [{**r, "text": r["search_term"]} for r in rows if (r.get("conversions") or 0) > 0], "searches that sold"


def applies(neg, row):
    return all(neg.get(k) in BLANK or row.get(k) in BLANK or neg[k].lower() == row[k].lower() for k in ("campaign", "ad_group"))


def main():
    args = [a for a in sys.argv[1:] if a != "--microsoft"]
    if len(args) != 2:
        raise BadInput(__doc__)
    default = "phrase" if "--microsoft" in sys.argv else "broad"
    negatives = load_negatives(args[0], default)
    sellers, kind = load_sellers(args[1])
    found, hit_rows = [], set()
    for neg in negatives:
        hits = [(i, r) for i, r in enumerate(sellers) if applies(neg, r) and blocks(neg["keyword"], neg["match"], r["text"])]
        if not hits:
            continue
        hit_rows.update(i for i, _ in hits)
        fix = "remove it"
        for narrower in RANK[RANK.index(neg["match"]) + 1:]:
            if not any(applies(neg, r) and blocks(neg["keyword"], narrower, r["text"]) for r in sellers):
                shown = f'"{neg["keyword"]}"' if narrower == "phrase" else f'[{neg["keyword"]}]'
                fix = f"change to {shown}"
                break
        got = [r["conversions"] for _, r in hits if r.get("conversions") is not None]
        where = " / ".join(neg[k] for k in ("campaign", "ad_group") if neg.get(k) not in BLANK) or "all"
        names = list(dict.fromkeys(r["text"] for _, r in hits))
        found.append([neg["keyword"], neg["match"], where, "; ".join(names[:3]) + (f" (+{len(names) - 3} more)" if len(names) > 3 else ""), f"{sum(got):g}" if got else "not reported", fix])
    print(f"Checked {len(negatives)} negative keywords against {len(sellers)} {kind}.")
    if any(n["assumed"] for n in negatives):
        print(f"Some negatives had no match type and were read as {default}.")
    if not found:
        print("No conflicts found.")
        return
    found.sort(key=lambda f: -float(f[4]) if f[4] != "not reported" else 0)
    print(f"{len(found)} negatives block {len(hit_rows)} of them.\n")
    print(table(["Negative", "Match", "Where", "Blocks", "Results at risk", "Fix"], found))
    if all(r.get("conversions") is not None for r in sellers):
        print(f"\nResults at risk, each counted once: {sum(sellers[i]['conversions'] for i in hit_rows):g}.")


if __name__ == "__main__":
    run(main)

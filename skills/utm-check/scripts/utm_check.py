"""Check the utm tags on a list of links and print fixed links.

usage: utm_check.py links.csv     a column named URL, Final URL, Link or Landing page, or one link per line
"""
import csv
import difflib
import re
import sys
from collections import Counter

from adcsv import BadInput, _decode, run, table

KNOWN = ["utm_source", "utm_medium", "utm_campaign", "utm_id", "utm_term", "utm_content",
         "utm_source_platform", "utm_creative_format", "utm_marketing_tactic"]
NEEDED = KNOWN[:3]
COLUMNS = ["url", "final url", "link", "landing page", "website url", "destination url", "ad url", "page url"]
SAME = ["utm_source", "utm_medium", "utm_campaign"]


def links(path):
    text = _decode(path)
    delim = "\t" if "\t" in text else ","
    grid = list(csv.reader(text.splitlines(), delimiter=delim, skipinitialspace=True))
    for i, line in enumerate(grid[:15]):
        heads = [h.strip().lower() for h in line]
        col = next((heads.index(c) for c in COLUMNS if c in heads), None)
        if col is not None:
            found = [(n, l[col]) for n, l in enumerate(grid[i + 1:], i + 2) if len(l) > col and l[col].strip() and not l[0].lower().startswith("total")]
            break
    else:
        if path.lower().endswith((".csv", ".tsv")) and any(len(l) > 1 and "://" not in l[0] for l in grid):
            raise BadInput(f"{path}: no link column. Name it one of: {', '.join(COLUMNS)}.")
        found = [(n, l) for n, l in enumerate(text.splitlines(), 1) if re.match(r"\s*(https?:|www\.)|.*utm", l, re.I)]
    if not found:
        raise BadInput(f"{path}: no links in it. Put one link per line, or a column named URL.")
    return found


def fix(link):
    """Returns (link pieces, problems). Only tags change; other parts of the query are kept as written."""
    bad = []
    url = link.strip()
    if " " in url:
        bad.append("space in the link")
        url = re.sub(r"\s*([?&=#])\s*", r"\1", url)
    url, _, frag = url.partition("#")
    if "utm" in frag.lower() and "=" in frag:
        frag, _, moved = frag[frag.lower().index("utm"):], "", frag[:frag.lower().index("utm")].rstrip("?&")
        url, frag, bad = url + ("&" if "?" in url else "?") + frag, moved, bad + ["tags after # are not read"]
    if "?" not in url and re.search(r"&utm", url, re.I):
        url = url.replace("&", "?", 1)
        bad.append("& where the first ? should be")
    base, _, query = url.partition("?")
    if "?" in query:
        bad.append("more than one ?")
        query = re.sub(r"\?+", "&", query)
    pairs, seen = [], set()
    for part in filter(None, query.split("&")):
        key, eq, value = part.partition("=")
        low = key.strip().lower()
        if low not in KNOWN and low.startswith(("ut", "um")):
            close = difflib.get_close_matches(low, KNOWN, 1, 0.8)
            if close:
                bad.append(f"misspelled tag {key}")
                low = close[0]
        if low in KNOWN:
            if key != low and key.lower() == low:
                bad.append(f"capital letters in {key}")
            key = low
            if re.search(r"\s|%20|\+", value.strip()):
                bad.append(f"space in {low}")
                value = re.sub(r"(\s|%20|\+)+", "_", value.strip())
            if low != "utm_id" and "{" not in value and value != value.lower():
                bad.append(f"capital letters in {low}")
                value = value.lower()
            if not value:
                bad.append(f"empty {low}")
            if low in seen:
                bad.append(f"{low} appears twice, keep only one")
            seen.add(low)
        pairs.append([key, eq, value])
    missing = [k for k in NEEDED if k not in seen]
    if missing:
        bad.append("missing " + ", ".join(missing))
    return [base.replace(" ", "%20"), pairs, frag], bad


def main():
    if len(sys.argv) != 2:
        raise BadInput(__doc__)
    done = [(n, link, *fix(link)) for n, link in links(sys.argv[1])]
    for tag in SAME:
        spellings = {}
        for _, _, (_, pairs, _), _ in done:
            for k, _, v in pairs:
                if k == tag and v and "{" not in v:
                    spellings.setdefault(re.sub(r"[^a-z0-9]", "", v), Counter())[v] += 1
        for group in (c for c in spellings.values() if len(c) > 1):
            best = group.most_common(1)[0][0]
            print(f"{tag} is written {len(group)} ways: " + ", ".join(f"{v} ({c})" for v, c in group.most_common()) + f". Using {best}.")
            for _, _, (_, pairs, _), bad in done:
                for pair in pairs:
                    if pair[0] == tag and pair[2] != best and pair[2] in group:
                        bad.append(f"{tag} {pair[2]} should be {best}")
                        pair[2] = best
    wrong = [(n, bad) for n, _, _, bad in done if bad]
    print(f"\n{len(done)} links checked, {len(wrong)} with problems.")
    if wrong:
        print("\n" + table(["Line", "Problems"], [[n, "; ".join(dict.fromkeys(b))] for n, b in wrong]))
        print("\nFixed links, in the same order (line number first). Missing tags are not invented:\n```")
        for n, _, (base, pairs, frag), bad in done:
            if bad:
                query = "&".join(k + eq + v for k, eq, v in pairs)
                print(f"{n}\t{base}{'?' + query if query else ''}{'#' + frag if frag else ''}")
        print("```")


if __name__ == "__main__":
    run(main)

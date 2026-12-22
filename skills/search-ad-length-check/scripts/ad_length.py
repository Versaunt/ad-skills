"""Check Google responsive search ad headlines and descriptions.

usage: ad_length.py ads.csv
       Either columns "Headline 1", "Headline 2", ..., "Description 1", ... (one ad per row),
       or one line per asset such as "Headline: Warm boots" and "Description: ...",
       or lines under a "Headlines" or "Descriptions" heading.
"""
import csv
import difflib
import re
import sys
import unicodedata

from adcsv import BadInput, _decode, run, table

LIMITS = {"headline": (30, 3, 15), "description": (90, 2, 4)}  # characters, fewest, most
SMALL = set("a an and at for in of on or our the to with your you".split())


def parse(path):
    """A list of ads, each a list of (kind, label, text); plus the count of lines nobody labelled."""
    text = _decode(path)
    lines = text.splitlines()
    delim = "\t" if "\t" in text else ","
    grid = list(csv.reader(lines, delimiter=delim))
    for i, line in enumerate(grid[:15]):
        cols = {j: re.fullmatch(r"(headline|description) (\d+)", h.strip().lower()) for j, h in enumerate(line)}
        cols = {j: m for j, m in cols.items() if m}
        if cols:
            for kind in LIMITS:
                if kind not in {m[1] for m in cols.values()}:
                    raise BadInput(f"{path}: no '{kind.title()} 1' column. Export the ad with its headlines and descriptions.")
            ads = [[(m[1], m[2], row[j].strip()) for j, m in cols.items() if j < len(row) and row[j].strip() not in ("", "--")]
                   for row in grid[i + 1:] if not (row and row[0].lower().startswith("total"))]
            return [a for a in ads if a], 0
    ad, section, skipped = [], None, 0
    for line in filter(None, (l.strip() for l in lines)):
        heading = re.fullmatch(r"(headline|description)s?\s*:?", line, re.I)
        one = re.match(r'"?(headline|description)\s*\d*"?\s*[:,\t]\s*(.+)', line, re.I)
        if heading:
            section = heading[1].lower()
        elif one or section:
            kind, value = (one[1].lower(), one[2]) if one else (section, line)
            value = value.strip().strip('"').strip()
            ad.append((kind, str(1 + sum(a[0] == kind for a in ad)), value))
        else:
            skipped += 1
    return [ad] if ad else [], skipped


def shown(text):
    """What a reader sees: {KeyWord:Boots} counts as its default word."""
    return unicodedata.normalize("NFC", re.sub(r"\{keyword:([^}]*)\}", r"\1", text, flags=re.I))


def length(text):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in shown(text))


def plain(text):
    return re.findall(r"[^\W_]+", shown(text).lower())


def problems(kind, text, earlier):
    out, words = [], plain(text)
    limit = LIMITS[kind][0]
    if length(text) > limit:
        out.append(f"{length(text) - limit} over the {limit} limit")
    if "{" in shown(text):
        out.append("has a {...} insert this can't measure; check it in Google Ads")
    for number, other in earlier:
        o = plain(other)
        if words and (set(words) - SMALL == set(o) - SMALL or difflib.SequenceMatcher(None, " ".join(words), " ".join(o)).ratio() >= 0.85):
            out.append(f"near-duplicate of {kind} {number}")
            break
    loud = re.findall(r"\b[A-Z]{4,}\b", shown(text))
    if loud or re.search(r"\b(?:\w ){3,}\w\b", text):
        out.append("shouting: " + (", ".join(loud) or "spaced-out letters"))
    if re.search(r"([!?])\1|[!?]{2,}", text):
        out.append("repeated punctuation")
    twice = sorted({w for w in words if words.count(w) > 1 and w not in SMALL and not w.isdigit()})
    if twice:
        out.append("repeats: " + ", ".join(twice))
    return out


def main():
    if len(sys.argv) != 2:
        raise BadInput(__doc__)
    ads, skipped = parse(sys.argv[1])
    if not ads:
        raise BadInput(f"{sys.argv[1]}: no headlines or descriptions found. Use columns 'Headline 1', 'Description 1', or lines like 'Headline: Warm boots'.")
    failing, counts = [], []
    for a, ad in enumerate(ads, 1):
        seen = {k: [] for k in LIMITS}
        for kind, number, text in ad:
            bad = problems(kind, text, seen[kind])
            seen[kind].append((number, text))
            if bad:
                failing.append([a, f"{kind} {number}", text, f"{length(text)}/{LIMITS[kind][0]}", "; ".join(bad)])
        for kind, (_, low, high) in LIMITS.items():
            n = len(seen[kind])
            if n < low:
                counts.append(f"Ad {a}: only {n} {kind}s. Google needs at least {low}: write {low - n} more.")
            elif n > high:
                counts.append(f"Ad {a}: {n} {kind}s. Google takes at most {high}: cut {n - high}.")
    print(f"Checked {sum(map(len, ads))} lines in {len(ads)} ad(s).")
    if skipped:
        print(f"Skipped {skipped} lines with no 'Headline' or 'Description' label.")
    for note in counts:
        print(note)
    if failing:
        print(f"\n{len(failing)} lines to rewrite:\n" + table(["Ad", "Line", "Text", "Length", "Problem"], failing))
    elif not counts:
        print("PASS: every line fits and there are enough of each.")


if __name__ == "__main__":
    run(main)

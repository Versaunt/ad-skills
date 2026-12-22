"""Number the reviews, and check that every quote in a brief is really in the file.

python3 scripts/quotes.py list reviews.csv
python3 scripts/quotes.py check reviews.csv brief.md

Every text in double quotes in the brief must be followed by (row N) and be in that row word for word.
"""
import csv
import io
import pathlib
import re
import sys

from adcsv import BadInput, _decode, run

COLUMNS = ["review", "review text", "review body", "body", "text", "comment", "content"]
SMALL = 20  # under 20 reviews, one loud customer can look like a pattern


def reviews(path):
    """{spreadsheet row number: review text}. The header is row 1."""
    text = _decode(path)
    if path.lower().endswith(".txt"):  # one review per line
        rows = {n: line.strip() for n, line in enumerate(text.splitlines(), 1) if line.strip()}
    else:
        lines = list(csv.reader(io.StringIO(text), delimiter="\t" if "\t" in text.split("\n")[0] else ","))
        heads = [h.strip().lower() for h in lines[0]] if lines else []
        col = next((heads.index(c) for c in COLUMNS if c in heads), None)
        if col is None:
            raise BadInput(f"{path}: no column with the review text. Name it: " + " / ".join(COLUMNS))
        rows = {n: line[col].strip() for n, line in enumerate(lines[1:], 2) if len(line) > col and line[col].strip()}
    if not rows:
        raise BadInput(f"{path}: no reviews in this file.")
    return rows


def plain(text):
    """Only curly apostrophes and line breaks are evened out. Words, case and punctuation must match."""
    return " ".join(text.replace("\u2019", "'").replace("\u2018", "'").split())


def inside(quote, review):
    return re.search((r"(?<!\w)" if quote[:1].isalnum() else "") + re.escape(quote) + (r"(?!\w)" if quote[-1:].isalnum() else ""), review)


def check(rows, brief):
    found, bad = 0, []
    for m in re.finditer(r'["\u201c]([^"\u201c\u201d\n]+)["\u201d](\s*\(row (\d+)\))?', brief):
        found += 1
        quote, n = plain(m.group(1)), int(m.group(3) or 0)
        if n and inside(quote, plain(rows.get(n, ""))):
            continue
        real = [r for r, t in rows.items() if inside(quote, plain(t))]
        where = f"it is in row {real[0]}" if real else "these words are not in any row"
        bad.append(f'"{quote}": ' + (f"not in row {n}, " if n else "no (row N) after it, ") + where)
    return found, bad


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("list", "check") or (sys.argv[1] == "check" and len(sys.argv) < 4):
        raise BadInput("Use: quotes.py list reviews.csv   or   quotes.py check reviews.csv brief.md")
    rows = reviews(sys.argv[2])
    if len(rows) < SMALL:
        print(f"SMALL SAMPLE: {len(rows)} reviews. Treat every pattern as a guess to test.")
    if sys.argv[1] == "list":
        print("\n".join(f"row {n}: {plain(t)}" for n, t in rows.items()))
        return
    found, bad = check(rows, pathlib.Path(sys.argv[3]).read_text(encoding="utf-8-sig"))
    if not found:
        raise BadInput("The brief has no quotes. Every angle needs one, in double quotes with (row N).")
    print("\n".join(bad) if bad else f"All {found} quotes are in the file word for word.")
    if bad:
        print(f"{len(bad)} of {found} quotes are wrong. Fix them before anyone uses the brief.")
        sys.exit(1)


run(main)

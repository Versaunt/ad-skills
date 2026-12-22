"""Read ad platform exports the way they really come: title lines, totals rows, currency signs.

Standard library only. Every skill carries its own copy of this file so its folder works alone;
`python3 shared/sync.py` keeps the copies the same.
"""
import csv
import datetime as dt
import io
import re
import sys

ALIASES = {
    "date": ["day", "date", "reporting starts", "by day"],
    "campaign": ["campaign", "campaign name"],
    "ad_group": ["ad group", "ad group name", "ad set name", "ad set"],
    "ad": ["ad name", "ad"],
    "search_term": ["search term", "customer search term"],
    "keyword": ["keyword", "search keyword", "negative keyword"],
    "match_type": ["match type", "keyword match type"],
    "cost": ["cost", "spend", "amount spent", "total spent"],
    "impressions": ["impressions", "impr."],
    "clicks": ["clicks", "link clicks", "clicks (destination)", "clicks (all)"],
    "conversions": ["conversions", "results", "purchases", "website purchases", "leads", "orders", "7 day total orders (#)"],
    "value": ["conv. value", "conversion value", "purchases conversion value", "purchase conversion value", "website purchases conversion value", "sales", "7 day total sales"],
    "frequency": ["frequency"],
    "budget": ["budget", "daily budget", "ad set budget", "campaign budget"],
}


SIGNS = {"USD": "$", "GBP": "£", "EUR": "€", "AUD": "A$", "CAD": "C$", "NZD": "NZ$", "INR": "₹", "JPY": "¥"}
currency = {"sign": "$"}  # set by read() from the export itself


class BadInput(Exception):
    """The file can't answer the question. The message says what to export instead."""


def number(text):
    """'$1,234.50' -> 1234.5, '12.3%' -> 0.123, '--' or '' -> None. Never guesses a missing number."""
    t = str(text or "").strip().replace("\u00a0", "")
    if t in ("", "-", "--", "\u2014", "N/A", "n/a"):
        return None
    percent = t.endswith("%")
    negative = t.startswith("(") and t.endswith(")")
    t = re.sub(r"[^\d.,\-]", "", t)
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+,\d+|-?\d+,\d{1,2}", t):  # 1.234,50 and 12,5
        t = t.replace(".", "").replace(",", ".")
    t = t.replace(",", "")
    try:
        n = float(t)
    except ValueError:
        return None
    return (-n if negative else n) / (100 if percent else 1)


def dates(texts, path):
    """Read the dates one export uses, as date objects. Day-first files are recognized from the dates themselves."""
    texts = [t.strip().replace("Sept ", "Sep ") for t in texts]
    slashes = [tuple(map(int, m.groups())) for t in texts if (m := re.match(r"(\d{1,2})[/.](\d{1,2})[/.]\d{2,4}", t))]
    # 25/11 can only be day first. When every date could be either, the export covers the shorter stretch of time.
    day_first = any(a > 12 for a, _ in slashes) or (slashes and all(b <= 12 for _, b in slashes) and len({b for _, b in slashes}) < len({a for a, _ in slashes}))
    order = ["%d/%m/"] if day_first else ["%m/%d/"]
    out = []
    for t in texts:
        found = re.match(r"\d{4}-\d\d-\d\d|\d{1,2}[/.]\d{1,2}[/.]\d{2,4}|[A-Za-z]{3,9} \d{1,2}, \d{4}|\d{1,2} [A-Za-z]{3,9} \d{4}", t)
        for form in ["%Y-%m-%d", *(o + y for o in order for y in ("%Y", "%y")), "%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d %B %Y"] if found else []:
            try:
                out.append(dt.datetime.strptime(found[0].replace(".", "/"), form).date())
                break
            except ValueError:
                pass
        else:
            raise BadInput(f"{path}: can't read the date '{t}'. Export again with full dates, like 2026-12-08.")
    return out


def _currency(heads, lines):
    code = next((m[1].upper() for h in heads if (m := re.search(r"\(([A-Za-z]{3})\)", h)) and m[1].upper() in SIGNS), None)
    col = next((i for i, h in enumerate(heads) if h.strip().lower() in ("currency", "currency code")), None)
    if col is not None:
        code = next((l[col].strip().upper() for l in lines if len(l) > col and l[col].strip()), code)
    seen = next((m[0] for l in lines[:50] for c in l if (m := re.search(r"[£€₹¥]", c))), None)
    return SIGNS.get(code, code + " ") if code else seen or "$"


def _decode(path):
    with open(path, "rb") as f:
        raw = f.read()
    for enc in (("utf-16",) if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "cp1252")):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise BadInput(f"{path}: can't read this file. Export it again as CSV.")


def _clean(head):
    return re.sub(r"\s+", " ", re.sub(r"\((?!all\))[a-z]{3}\)", "", head.strip().lower())).strip()


def read(path, need, want=()):
    """Rows as dicts with our column names. Stops, and says which column is missing, rather than guess."""
    text = _decode(path)
    sample = text[:4000]
    delim = "\t" if sample.count("\t") > sample.count(",") else ";" if sample.count(";") > sample.count(",") else ","
    lines = list(csv.reader(io.StringIO(text), delimiter=delim))
    fields = list(dict.fromkeys([*need, *want]))
    best, where = {}, None
    for i, line in enumerate(lines[:15]):  # Google puts title and date lines above the header
        heads = [_clean(h) for h in line]
        found = {f: heads.index(a) for f in fields for a in reversed(ALIASES.get(f, [f])) if a in heads}
        for f in fields:  # the first alias in the list wins when a file has several
            for a in ALIASES.get(f, [f]):
                if a in heads:
                    found[f] = heads.index(a)
                    break
        if len(found) > len(best):
            best, where = found, i
    missing = [f for f in need if f not in best]
    if missing:
        raise BadInput(f"{path}: no column for {', '.join(missing)}. Looked for: " + "; ".join(f"{m} = {' / '.join(ALIASES.get(m, [m]))}" for m in missing))
    currency["sign"] = _currency(lines[where], lines[where + 1:])
    text_fields = {"date", "campaign", "ad_group", "ad", "search_term", "keyword", "match_type"}
    rows = []
    for line in lines[where + 1:]:
        if not any(c.strip() for c in line) or re.fullmatch(r"totals?(\s*:.*)?", line[0].strip().lower()) or len(line) <= max(best.values()):
            continue
        row = {f: (line[c].strip() if f in text_fields else number(line[c])) for f, c in best.items()}
        names = (set(best) & text_fields) - {"date", "match_type"}  # a summary row has dates or nothing, but no name
        if any(row[f] for f in names) if names else (row.get("date") or "date" not in best):
            rows.append(row)
    if not rows:
        raise BadInput(f"{path}: the header is there but no rows are. Check the date range of the export.")
    if "date" in best:  # always 2026-12-08, so dates sort and compare as text
        have = [r for r in rows if r["date"]]
        for r, d in zip(have, dates([r["date"] for r in have], path)):
            r["date"] = str(d)
    return rows


def total(rows, field):
    """Sum of a column; None when no row has a number, so 'nothing reported' never turns into 0."""
    got = [r[field] for r in rows if r.get(field) is not None]
    return sum(got) if got else None


def ratio(a, b):
    return a / b if a is not None and b else None


def money(n):
    return "not reported" if n is None else f"{'-' if n < 0 else ''}{currency['sign']}{abs(n):,.2f}"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
    return "\n".join(out + ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows])


def run(main):
    """Print a plain sentence instead of a stack trace when the export is wrong."""
    try:
        main()
    except (BadInput, FileNotFoundError) as e:
        print(f"STOP: {e}", file=sys.stderr)
        sys.exit(2)

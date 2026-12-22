"""Copy shared/adcsv.py into every skill that uses it. `--check` only reports copies that differ."""
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parent.parent
source = (root / "shared/adcsv.py").read_text()
stale = [p for p in root.glob("skills/*/scripts/adcsv.py") if p.read_text() != source]
if "--check" in sys.argv:
    print("\n".join(f"differs: {p.relative_to(root)}" for p in stale) or "all copies match")
    sys.exit(bool(stale))
for p in root.glob("skills/*/scripts"):
    if any("from adcsv import" in f.read_text() for f in p.glob("*.py") if f.name != "adcsv.py"):
        (p / "adcsv.py").write_text(source)
print("copied")

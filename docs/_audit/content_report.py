"""Summarize content.json: per-area real/generated split, syntax errors,
stubs, placeholder density, JSON/PDF findings."""
from pathlib import Path
import json
import collections

ROOT = Path(str(Path(__file__).resolve().parents[1]))
recs = json.loads((ROOT / "_audit" / "content.json").read_text())


def top(p):
    return p.split("/")[0] if "/" in p else "<root>"


# --- python quality by area ---
py = [r for r in recs if r["kind"] == "python"]
by = collections.defaultdict(lambda: collections.Counter())
for r in py:
    a = by[top(r["path"])]
    a["total"] += 1
    if r.get("syntax_ok"):
        a["ok"] += 1
    else:
        a["syntax_err"] += 1
    if r.get("stub"):
        a["stub"] += 1
    if r.get("placeholder_hits", 0) > 0:
        a["placeholder"] += 1
    if r.get("syntax_ok") and not r.get("stub") and r.get("placeholder_hits", 0) == 0:
        a["real"] += 1
print("=== python files by area: total / syntax_err / stub / placeholder / REAL ===")
for a, c in sorted(by.items(), key=lambda kv: -kv[1]["total"]):
    print(f"  {a:28s} {c['total']:5d}  err={c['syntax_err']:3d}  "
          f"stub={c['stub']:5d}  ph={c['placeholder']:5d}  REAL={c['real']:5d}")

print("\n=== syntax errors (first 30) ===")
for r in py:
    if not r.get("syntax_ok"):
        print("  ", r["path"], "->", r.get("syntax_error"))

# --- .source snapshots vs repo files ---
src = [r for r in recs if r["path"].startswith(".mimosa/")]
print("\n.mimosa content files:", len(src),
      "python:", sum(1 for r in src if r["kind"] == "python"))

# --- PDFs with no text ---
print("\n=== scanned PDFs (no extractable text) ===")
for r in recs:
    if r["kind"] == "pdf" and r.get("scanned_no_text"):
        print("  ", r["path"], "pages=", r.get("pages"))

# --- sqlite ---
for r in recs:
    if r["kind"] == "sqlite":
        print("\n=== sqlite ===", r["path"], "tables:", r.get("tables"),
              "rows:", r.get("row_counts"))

# --- empty files by area ---
empty = [r for r in recs if r["kind"] == "empty"]
print("\n=== empty files by area ===")
for a, n in collections.Counter(top(r["path"]) for r in empty).most_common(12):
    print(f"  {n:5d}  {a}")

# --- placeholder hotspot basenames ---
ph = [r for r in recs if r.get("placeholder_hits", 0) > 0]
print("\n=== placeholder-bearing files by area ===")
for a, n in collections.Counter(top(r["path"]) for r in ph).most_common(12):
    print(f"  {n:5d}  {a}")

# --- biggest python modules (real code) ---
print("\n=== largest python files (by lines) ===")
for r in sorted((r for r in py if r.get("lines")), key=lambda x: -x["lines"])[:15]:
    print(f"  {r['lines']:6d}  {r['path']}")

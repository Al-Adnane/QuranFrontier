"""Analyze the inventory for the repo audit: duplicate concentration,
junk/noise classes, and per-area composition."""
from pathlib import Path
import json
import collections

ROOT = Path(str(Path(__file__).resolve().parents[1]))
inv = json.loads((ROOT / "_audit" / "inventory.json").read_text())
dups = json.loads((ROOT / "_audit" / "duplicates.json").read_text())

# --- duplicate concentration by top dir ---
grp_top = collections.Counter()
grp_files = collections.Counter()
for h, paths in dups.items():
    tops = {p.split("/")[0] for p in paths}
    for t in tops:
        grp_top[t] += 1
    for p in paths[1:]:
        grp_files[p.split("/")[0]] += 1
print("=== redundant copies (files that duplicate another) by top dir ===")
for t, n in grp_files.most_common(25):
    print(f"  {n:6d}  {t}")

# --- duplicate groups all within a single basename pattern ---
base = collections.Counter()
for h, paths in dups.items():
    base[Path(paths[0]).name] += 1
print("\n=== most-duplicated basenames (group count) ===")
for b, n in base.most_common(20):
    print(f"  {n:6d}  {b}")

# --- junk classes ---
JUNK = {
    "DS_Store": lambda p: Path(p).name == ".DS_Store",
    "pyc": lambda p: p.endswith(".pyc"),
    "__pycache__": lambda p: "__pycache__" in p,
    ".pytest_cache": lambda p: ".pytest_cache" in p,
    "mimosa_hook_state": lambda p: p.startswith(".mimosa/"),
    "claude_synced_skills": lambda p: p.startswith(".claude/"),
    "empty_file": None,
}
counts = collections.Counter()
junk_bytes = collections.Counter()
empty = [r for r in inv if r["size"] == 0]
for r in inv:
    for name, fn in JUNK.items():
        if fn is None:
            continue
        if fn(r["path"]):
            counts[name] += 1
            junk_bytes[name] += r["size"]
counts["empty_file"] = len(empty)
print("\n=== junk classes ===")
for k, n in counts.most_common():
    print(f"  {n:6d} files  {junk_bytes[k]/1e6:8.2f} MB  {k}")

# --- generated-content markers ---
gen_markers = ["_generated", "generated_", "/gen/", "skeleton", "auto_generated"]
print("\n=== path markers ===")
for m in gen_markers:
    n = sum(1 for r in inv if m in r["path"])
    print(f"  {n:6d}  contains {m!r}")

# --- venv / stray roots ---
print("\n=== venv files ===")
for r in inv:
    if r["path"].startswith("venv/"):
        print("  ", r["path"], r["size"])
print("\n=== root-level files ===")
for r in inv:
    if "/" not in r["path"]:
        print(f"  {r['size']:10d}  {r['path']}")

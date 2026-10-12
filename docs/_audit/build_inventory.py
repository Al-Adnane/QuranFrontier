"""Build exhaustive file inventory for the QuranFrontier repo audit.

Walks every file under the repo root (excluding .git internals only), records
path/size/extension/content-hash, and reports duplicate-content groups.
"""
from pathlib import Path
import json
import hashlib
import collections

ROOT = Path(str(Path(__file__).resolve().parents[1])).resolve()
OUT = ROOT / "_audit"
OUT.mkdir(exist_ok=True)

records = []
for p in ROOT.rglob("*"):
    if not p.is_file():
        continue
    rel = p.relative_to(ROOT)
    if rel.parts and rel.parts[0] == ".git":
        continue
    # containment guard: never escape ROOT
    rp = p.resolve()
    if ROOT != rp and ROOT not in rp.parents:
        continue
    try:
        size = p.lstat().st_size
    except OSError:
        continue
    ext = p.suffix.lower()
    try:
        h = hashlib.sha256()
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        digest = h.hexdigest()
    except OSError:
        digest = None
    records.append({"path": rel.as_posix(), "size": size, "ext": ext, "sha256": digest})

(OUT / "inventory.json").write_text(json.dumps(records))
print("total files:", len(records))

by = collections.defaultdict(list)
for r in records:
    if r["sha256"] and r["size"] > 0:
        by[r["sha256"]].append(r)
dups = {k: v for k, v in by.items() if len(v) > 1}
dup_files = sum(len(v) - 1 for v in dups.values())
print("duplicate content groups:", len(dups), "redundant copies:", dup_files)
(OUT / "duplicates.json").write_text(
    json.dumps({k: [x["path"] for x in v] for k, v in dups.items()})
)

exts = collections.Counter(r["ext"] for r in records)
print("exts:", exts.most_common(30))
tops = collections.Counter(
    r["path"].split("/")[0] if "/" in r["path"] else "<root>" for r in records
)
print("dirs:", tops.most_common(60))
print("total MB:", round(sum(r["size"] for r in records) / 1e6, 1))

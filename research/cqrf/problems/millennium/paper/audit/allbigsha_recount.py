#!/usr/bin/env python3.14
"""Independent recount of tex lines 278-279 and 289 from the raw allbigsha files.
Usage: python3.14 -I allbigsha_recount.py RAW_DIR
The raw files are not archived; each is first checked against evidence/sha3_family_2026-12-27/allbigsha_SHA256SUMS.
Own parser (not tooling/allbigsha_check.py)."""
import hashlib, json, re, sys
from collections import Counter
from pathlib import Path
M = Path(__file__).resolve().parents[2]
raw = Path(sys.argv[1])
sums = dict(reversed(l.split()) for l in open(M / "evidence/sha3_family_2026-12-27/allbigsha_SHA256SUMS") if l.strip())
files = sorted(raw.glob("allbigsha.*"))
bad = [f.name for f in files if hashlib.sha256(f.read_bytes()).hexdigest() != sums.get(f.name)]
print("raw files", len(files), "archived sums", len(sums), "hash mismatches", bad, "names equal", {f.name for f in files} == set(sums))
rows = []
for f in files:
    for line in f.read_text().splitlines():
        p = line.split()
        if len(p) >= 7:
            rows.append((p[0], p[1], p[2], p[3], int(p[4]), int(p[5]), int(p[6])))
print("entries", len(rows))
print("rank dist", dict(sorted(Counter(r[4] for r in rows).items())))
print("max conductor", max(int(r[0]) for r in rows), "min sha", min(r[6] for r in rows))
hi = [r for r in rows if r[4] >= 2]
print("rank>=2 sha values", dict(Counter(r[6] for r in hi)))
fam = {re.match(r"(\d+[a-z]+)", json.loads(l)["label"]).group(1) for l in open(M / "evidence/sha3_family_2026-12-27/results.jsonl")}
print("entries in family classes (any rank)", [r[0] + r[1] + r[2] for r in rows if r[0] + r[1] in fam])
c = sorted((r[0] + r[1] + r[2], r[5], r[6]) for r in rows if r[4] == 1 and r[5] % 3 == 0 and r[6] % 3 == 0)
print("rank1, 3|tors, 3|sha:", len(c), "torsion", dict(Counter(x[1] for x in c)), "sha", dict(Counter(x[2] for x in c)))
ctrl = sorted(l.split("\t")[0] for l in open(M / "evidence/sha3_positive_rank_controls_2026-12-27/control_labels.tsv") if l.strip())
print("equals control_labels.tsv", sorted(x[0] for x in c) == ctrl)
print("rank>=2, 3|tors, 3|sha:", [r for r in rows if r[4] >= 2 and r[5] % 3 == 0 and r[6] % 3 == 0])

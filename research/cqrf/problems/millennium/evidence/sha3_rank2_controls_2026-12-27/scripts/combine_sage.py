#!/usr/bin/env python3.14
"""Combine work/sage/verify_*.jsonl into work/sage/verify.jsonl and check coverage.

Reads the expected positives from work/sage/in.tsv. Fails if any label is missing,
duplicated, or has a top-level error field.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

O = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
W = O / "work/sage"
expected = [l.split("\t")[0] for l in open(W / "in.tsv") if l.strip()]
recs = {}
for f in sorted(W.glob("verify_[0-9].jsonl")):
    for line in open(f):
        if line.strip():
            r = json.loads(line)
            lab = r["label"]
            if lab in recs:
                raise SystemExit(f"duplicate label {lab} in {f}")
            recs[lab] = r
out = W / "verify.jsonl"
with open(out, "w") as f:
    for lab in sorted(recs):
        f.write(json.dumps(recs[lab], sort_keys=True) + "\n")
missing = [lab for lab in expected if lab not in recs]
extra = [lab for lab in recs if lab not in expected]
errors = [lab for lab, r in recs.items() if "error" in r]
print(json.dumps({
    "expected": len(expected), "combined": len(recs),
    "missing": missing, "extra": extra, "errors": errors,
    "out": str(out),
}, indent=1))
if missing or extra or errors:
    raise SystemExit(1)

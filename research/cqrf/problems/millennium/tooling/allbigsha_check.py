#!/usr/bin/env python3.14
"""Compare the Sha[3] family run with Cremona's analytic Sha table (ecdata/allbigsha).

Input: a directory holding the 50 files allbigsha.* from github.com/JohnCremona/ecdata
(format per ecdata docs: N class number [a1,a2,a3,a4,a6] r |T| sha; curves with sha > 1 only).
Writes a small derived JSON: all rank >= 2 entries, any entry in a family isogeny class,
and any rank >= 2 entry with 3 | sha.

Usage: python3.14 allbigsha_check.py ALLBIGSHA_DIR RESULTS.jsonl OUT.json
"""
import glob
import hashlib
import json
import re
import sys
from collections import Counter


def main(d: str, results: str, out: str) -> None:
    files = sorted(glob.glob(f"{d}/allbigsha.*"))
    rows = []
    for f in files:
        for line in open(f):
            p = line.split()
            if len(p) < 7:
                continue
            rows.append({"label": p[0] + p[1] + p[2], "class": p[0] + p[1], "ai": p[3],
                         "rank": int(p[4]), "torsion": int(p[5]), "sha": int(p[6])})
    fam = [json.loads(l) for l in open(results)]
    classes = {re.match(r"(\d+[a-z]+)", r["label"]).group(1) for r in fam}
    hi = [r for r in rows if r["rank"] >= 2]
    res = {
        "source_files": {f.rsplit("/", 1)[1]: hashlib.sha256(open(f, "rb").read()).hexdigest() for f in files},
        "entries": len(rows), "rank_distribution": dict(Counter(r["rank"] for r in rows)),
        "rank_ge2_entries": hi, "rank_ge2_sha_values": dict(Counter(r["sha"] for r in hi)),
        "family_classes": len(classes),
        "entries_in_family_classes_rank_ge2": [r for r in hi if r["class"] in classes],
        "entries_in_family_classes_any_rank": [r for r in rows if r["class"] in classes],
        "rank_ge2_with_3_dividing_sha": [r for r in hi if r["sha"] % 3 == 0],
    }
    json.dump(res, open(out, "w"), indent=1, sort_keys=True)
    print({k: (len(v) if isinstance(v, list) else v) for k, v in res.items() if k != "source_files"})


if __name__ == "__main__":
    main(*sys.argv[1:4])

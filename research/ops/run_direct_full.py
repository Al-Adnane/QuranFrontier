#!/usr/bin/env python3.14
"""Run sel_phi_direct.py on the full 3,827-curve family in parallel chunks, combine,
and compare every row against the stored 3-isogeny descent results.

Reads only existing files; writes only under
research/cqrf/problems/millennium/evidence/sha3_direct_selmer_full_2026-12-27/.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FAM = ROOT / "research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27"
REPRO = ROOT / "research/cqrf/problems/millennium/evidence/sha3_repro_2026-12-27"
OUT = ROOT / "research/cqrf/problems/millennium/evidence/sha3_direct_selmer_full_2026-12-27"
WORKERS = 4


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [l.rstrip("\n") for l in open(FAM / "family_list.tsv") if l.strip()]
    chunks = [[] for _ in range(WORKERS)]
    for i, line in enumerate(rows):
        chunks[i % WORKERS].append(line)
    procs = []
    for w, chunk in enumerate(chunks):
        cin = OUT / f"chunk_{w}.tsv"
        cout = OUT / f"chunk_{w}.jsonl"
        cin.write_text("\n".join(chunk) + "\n", encoding="utf-8")
        log = open(OUT / f"chunk_{w}.log", "w")
        procs.append((subprocess.Popen(
            [sys.executable, str(REPRO / "sel_phi_direct.py"), str(cin), str(cout)],
            cwd=str(ROOT), stdout=log, stderr=subprocess.STDOUT), cout))
    codes = [p.wait() for p, _ in procs]
    recs = {}
    for _, cout in procs:
        if cout.exists():
            for line in open(cout):
                if line.strip():
                    r = json.loads(line)
                    recs[r["label"]] = r
    stored = {json.loads(l)["label"]: json.loads(l) for l in open(FAM / "results.jsonl") if l.strip()}
    mismatches = []
    missing = []
    errors = []
    incomplete = []
    for lab, s in stored.items():
        r = recs.get(lab)
        if r is None:
            missing.append(lab); continue
        if "error" in r:
            errors.append([lab, r["error"]]); continue
        if not r.get("complete"):
            incomplete.append(lab)
        if (r.get("dim_sel_phi_direct"), r.get("dim_sel_phihat_direct"), r.get("excess_direct")) != (
                s["dim_sel_phi"], s["dim_sel_phihat"], s["excess"]):
            mismatches.append([lab, [r.get("dim_sel_phi_direct"), r.get("dim_sel_phihat_direct"), r.get("excess_direct")],
                               [s["dim_sel_phi"], s["dim_sel_phihat"], s["excess"]]])
    out = {
        "schema": "DIRECT-SELMER-FULL-1.0",
        "curves": len(stored),
        "workers": WORKERS,
        "chunk_exit_codes": codes,
        "records_written": len(recs),
        "missing": missing,
        "errors": errors[:20],
        "n_errors": len(errors),
        "incomplete": incomplete[:20],
        "n_incomplete": len(incomplete),
        "mismatches": mismatches[:50],
        "n_mismatches": len(mismatches),
        "all_match": not missing and not errors and not incomplete and not mismatches,
        "excess_distribution_stored": dict(sorted(Counter(s["excess"] for s in stored.values()).items())),
        "excess_distribution_direct": dict(sorted(Counter(r.get("excess_direct") for r in recs.values() if "error" not in r).items())),
        "note": "Direct Sel^phi/Sel^phihat over Q(zeta_3), no Cassels ratio/Schaefer/Tamagawa/scaling; PARI and tabulated ranks still assumed.",
    }
    (OUT / "comparison.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    with open(OUT / "results.jsonl", "w", encoding="utf-8") as f:
        for lab in sorted(recs):
            f.write(json.dumps(recs[lab], sort_keys=True) + "\n")
    print(json.dumps(out, indent=1))
    return 0 if out["all_match"] else 1


if __name__ == "__main__":
    sys.exit(main())

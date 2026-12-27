#!/usr/bin/env python3.14
"""Resume the full direct Selmer run from existing chunk_*.jsonl records.

For each chunk i, reads chunk_i.tsv and the labels already present in chunk_i.jsonl,
runs sel_phi_direct.py on the missing labels into rem_i.jsonl, merges records, then
writes comparison.json and results.jsonl using the same comparison logic as
run_direct_full.py.
"""
from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FAM = ROOT / "research/cqrf/problems/millennium/evidence/sha3_family_2026-12-27"
REPRO = ROOT / "research/cqrf/problems/millennium/evidence/sha3_repro_2026-12-27"
OUT = ROOT / "research/cqrf/problems/millennium/evidence/sha3_direct_selmer_full_2026-12-27"
WORKERS = 4


def main() -> int:
    procs = []
    for w in range(WORKERS):
        rows = [l.rstrip("\n") for l in open(OUT / f"chunk_{w}.tsv") if l.strip()]
        done = set()
        cj = OUT / f"chunk_{w}.jsonl"
        if cj.exists():
            for l in open(cj):
                if l.strip():
                    done.add(json.loads(l)["label"])
        rem = [l for l in rows if l.split("\t")[0] not in done]
        print(f"chunk {w}: done {len(done)} remaining {len(rem)}", flush=True)
        if not rem:
            continue
        rin = OUT / f"rem_{w}.tsv"
        rout = OUT / f"rem_{w}.jsonl"
        rin.write_text("\n".join(rem) + "\n", encoding="utf-8")
        log = open(OUT / f"rem_{w}.log", "w")
        procs.append((subprocess.Popen(
            [sys.executable, str(REPRO / "sel_phi_direct.py"), str(rin), str(rout)],
            cwd=str(ROOT), stdout=log, stderr=subprocess.STDOUT), w))
    for p, w in procs:
        print(f"rem chunk {w} exit {p.wait()}", flush=True)

    recs = {}
    for w in range(WORKERS):
        for f in (OUT / f"chunk_{w}.jsonl", OUT / f"rem_{w}.jsonl"):
            if f.exists():
                for line in open(f):
                    if line.strip():
                        r = json.loads(line)
                        recs[r["label"]] = r
    stored = {json.loads(l)["label"]: json.loads(l) for l in open(FAM / "results.jsonl") if l.strip()}
    mismatches, missing, errors, incomplete = [], [], [], []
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
        "chunk_exit_codes": "resumed; see rem_*.log and run.log",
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

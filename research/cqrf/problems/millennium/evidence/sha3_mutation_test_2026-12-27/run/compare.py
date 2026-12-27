#!/usr/bin/env python3.14
"""Compare baseline vs M1-M4 per curve; produce the detection table."""
import json, sys
from pathlib import Path

EV = Path("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_mutation_test_2026-12-27")

def load(label):
    return {json.loads(l)["label"]: json.loads(l) for l in open(EV / f"{label}.jsonl")}

base = load("baseline")
muts = ["m1", "m2", "m3", "m4"]

# group membership: control_r1/r2 vs family
groups = {}
for g, tsv in (("r2", "inputs/controls_r2.tsv"), ("r1", "inputs/controls_r1.tsv"), ("family", "inputs/family_subset.tsv")):
    for line in open(EV / tsv):
        parts = line.rstrip("\n").split("\t")
        if parts: groups[parts[0]] = g

def keyed(r):
    return (r.get("dim_sel_phi_direct"), r.get("dim_sel_phihat_direct"), r.get("excess_direct"), r.get("complete"))

for mut in muts:
    m = load(mut)
    n_dev = 0
    n_same = 0
    n_err = 0
    rows = []
    for lab, b in base.items():
        mm = m.get(lab)
        if mm is None:
            rows.append((lab, groups.get(lab), "MISSING", b, None))
            n_err += 1
            continue
        if "error" in mm:
            rows.append((lab, groups.get(lab), "ERROR", b, mm))
            n_err += 1
            continue
        if keyed(mm) != keyed(b):
            n_dev += 1
            rows.append((lab, groups.get(lab), "DEV", b, mm))
        else:
            n_same += 1
            rows.append((lab, groups.get(lab), "SAME", b, mm))
    print(f"\n===== {mut} =====")
    print(f"deviated={n_dev} same={n_same} err/missing={n_err}  (of {len(base)}; r2=10 r1=28 family=201)")
    for lab, g, status, b, mm in rows:
        if status in ("MISSING", "ERROR", "DEV"):
            bex = b.get("excess_direct")
            if mm is None:
                print(f"  {status:8} [{g:6}] {lab:16} baseline={bex} mutant=MISSING")
            elif "error" in mm:
                print(f"  {status:8} [{g:6}] {lab:16} baseline={bex} mutant=ERR:{mm['error'][:60]}")
            else:
                msec = mm.get("excess_direct")
                print(f"  {status:8} [{g:6}] {lab:16} dphi {b['dim_sel_phi_direct']}->{mm['dim_sel_phi_direct']} dhat {b['dim_sel_phihat_direct']}->{mm['dim_sel_phihat_direct']} excess {b['excess_direct']}->{msec} complete {b.get('complete')}->{mm.get('complete')}")

# local-region detail for M3 (p=3 valuation scaling) — which curves change dims
print("\n\n==== M3 per-curve local p=3 detail ====")
for mut in ("m3",):
    m = load(mut)
    for lab, b in base.items():
        mm = m.get(lab)
        if mm and "error" not in mm:
            if (b["dim_sel_phi_direct"], b["dim_sel_phihat_direct"], b["excess_direct"]) != (mm["dim_sel_phi_direct"], mm["dim_sel_phihat_direct"], mm["excess_direct"]):
                bl3 = b["local"].get("3", {})
                ml3 = mm["local"].get("3", {})
                print(f"  {lab:16} [{groups.get(lab):6}] baseline local[3]={json.dumps(bl3, sort_keys=True)}")
                print(f"  {' '*16} [{' '*6}] mutated local[3]={json.dumps(ml3, sort_keys=True)}")

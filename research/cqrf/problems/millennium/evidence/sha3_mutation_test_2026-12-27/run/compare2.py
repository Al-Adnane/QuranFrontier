#!/usr/bin/env python3.14
"""Final comparison: baseline vs m1-m4, per curve and per group."""
import json
from pathlib import Path

EV = Path("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_mutation_test_2026-12-27")

def load(label):
    return {json.loads(l)["label"]: json.loads(l) for l in open(EV / f"{label}.jsonl")}

base = load("baseline")
groups = {}
for g, tsv in (("r2", "inputs/controls_r2.tsv"), ("r1", "inputs/controls_r1.tsv"), ("family", "inputs/family_subset.tsv")):
    for line in open(EV / tsv):
        parts = line.rstrip("\n").split("\t")
        if parts: groups[parts[0]] = g

def keyed(r):
    return (r.get("dim_sel_phi_direct"), r.get("dim_sel_phihat_direct"), r.get("excess_direct"), r.get("complete"))

def key_local(r):
    return {k: tuple(sorted(v.items())) for k, v in r.get("local", {}).items()}

print(f"Baseline records: {len(base)}; labels by group: {len([l for l in base if groups.get(l)=='r2'])} r2, "
      + f"{len([l for l in base if groups.get(l)=='r1'])} r1, {len([l for l in base if groups.get(l)=='family'])} family")
print(f"Excess distribution (baseline): {dict(sorted(__import__('collections').Counter(r['excess_direct'] for r in base.values()).items()))}")
print()

for mut in ("m1", "m2", "m3", "m4"):
    m = load(mut)
    n_dev = 0; n_same = 0; n_err = 0
    dev_by_group = {}
    same_list = []
    for lab, b in base.items():
        mm = m.get(lab)
        if mm is None or "error" in mm:
            n_err += 1; continue
        dev = keyed(mm) != keyed(b)
        if dev:
            n_dev += 1
            dev_by_group[groups[lab]] = dev_by_group.get(groups[lab], 0) + 1
        else:
            n_same += 1
            same_list.append(lab)
    print(f"===== {mut} =====")
    print(f"deviated={n_dev} same={n_same} err/missing={n_err}  (r2={len([l for l in base if groups.get(l)=='r2'])} r1={len([l for l in base if groups.get(l)=='r1'])} family={len([l for l in base if groups.get(l)=='family'])})")
    print(f"  DEV by group: {dev_by_group}")
    if same_list:
        print(f"  SAME curves: {same_list}")
    # local detail for p=3
    local_changes = {}
    for lab, b in base.items():
        mm = m.get(lab)
        if mm and "error" not in mm:
            bl = key_local(b); ml = key_local(mm)
            for k in bl:
                if bl[k] != ml[k]:
                    local_changes[k] = local_changes.get(k, 0) + 1
    print(f"  p-local records changed: {local_changes}")
    print()

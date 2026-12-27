#!/usr/bin/env python3.14
"""Final summary table + per-mutation headline numbers."""
import json
from pathlib import Path

EV = Path("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_mutation_test_2026-12-27")

def load(label):
    return {json.loads(l)["label"]: json.loads(l) for l in open(EV / f"{label}.jsonl")}

def val(r, key):
    return r.get(key)

base = load("baseline")
groups = {}
for g, tsv in (("r2", "inputs/controls_r2.tsv"), ("r1", "inputs/controls_r1.tsv"), ("family", "inputs/family_subset.tsv")):
    for line in open(EV / tsv):
        parts = line.rstrip("\n").split("\t")
        if parts: groups[parts[0]] = g

def headline(r):
    return (r.get("dim_sel_phi_direct"), r.get("dim_sel_phihat_direct"), r.get("excess_direct"), r.get("complete"))

summary = {"baseline_n_records": len(base), "baseline_excess": {}}
from collections import Counter
summary["baseline_excess"] = dict(Counter(r["excess_direct"] for r in base.values()))
summary["baseline_complete_all"] = all(r.get("complete") for r in base.values())
summary["baseline_errors"] = sum(1 for r in base.values() if "error" in r)
summary["baseline_incomplete"] = sum(1 for r in base.values() if not r.get("complete"))

for mut in ("m1", "m2", "m3", "m4"):
    m = load(mut)
    n_dev = 0; n_same = 0; n_err = 0
    dev_by_group = Counter(); same_by_group = Counter(); same_list = []
    split_changed = 0; excess_changed = 0; complete_changed = 0
    for lab, b in base.items():
        mm = m.get(lab)
        if mm is None or "error" in mm:
            n_err += 1; continue
        g = groups[lab]
        if headline(mm) != headline(b):
            n_dev += 1; dev_by_group[g] += 1
        else:
            n_same += 1; same_by_group[g] += 1; same_list.append(lab)
        if (mm.get("dim_sel_phi_direct"), mm.get("dim_sel_phihat_direct")) != (b.get("dim_sel_phi_direct"), b.get("dim_sel_phihat_direct")):
            split_changed += 1
        if mm.get("excess_direct") != b.get("excess_direct"):
            excess_changed += 1
        if mm.get("complete") != b.get("complete"):
            complete_changed += 1
    summary[mut] = {
        "deviated": n_dev, "same": n_same, "err_missing": n_err,
        "dev_by_group": dict(dev_by_group),
        "same_by_group": dict(same_by_group),
        "same_list": same_list,
        "split_changed": split_changed,
        "excess_changed": excess_changed,
        "complete_changed": complete_changed,
    }

with open(EV / "run" / "summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print(json.dumps(summary, indent=2))

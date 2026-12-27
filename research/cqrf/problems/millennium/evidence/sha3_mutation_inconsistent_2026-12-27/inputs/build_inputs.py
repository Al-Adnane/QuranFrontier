#!/usr/bin/env python3.14
"""Build the mutation-test input set (new files only).

Selection:
- 10 rank-2 controls (SHA3 rank2_controls direct_selmer/controls.tsv)
- 28 rank-1 controls (sha3_positive_rank_controls/control_list.tsv), 5 columns
- 201 family curves: ALL 16 rank-3 rows of family_list.tsv + 185 rank-2 rows taken
  at evenly spaced indices across the rank-2 stratum (index floor(k*3811/185)).
  Stratified by rank; represents both rank strata (16/3811 rank-3 rows).
"""
import json, sys
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence")
R2 = ROOT / "sha3_rank2_controls_2026-12-27/direct_selmer/controls.tsv"
R1 = ROOT / "sha3_positive_rank_controls_2026-12-27/control_list.tsv"
FAM = ROOT / "sha3_family_2026-12-27/family_list.tsv"
OUT = Path("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/sha3_mutation_test_2026-12-27/inputs")

def read_rows_5col(path, n_cols=5):
    rows = []
    for line in open(path):
        line = line.rstrip("\n")
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 5:
            continue
        rows.append(parts[:5])
    return rows

def main():
    r2 = read_rows_5col(R2)
    r1 = read_rows_5col(R1)
    # verify formats
    for path, rows, expect in ((R2, r2, 10), (R1, r1, 28)):
        assert len(rows) == expect, (path, len(rows))
        for row in rows:
            label, a, T, rank, gens = row
            json.loads(a); json.loads(T)
            assert int(rank) == 2 if rows is r2 else True
            assert gens.strip().startswith('['), gens
    fam = read_rows_5col(FAM)
    ranks = [int(r[3]) for r in fam]
    r3 = [r for r in fam if int(r[3]) == 3]
    r2_fam = [r for r in fam if int(r[3]) == 2]
    assert len(r3) == 16 and len(r2_fam) == 3811
    n_take = 185
    picks = [r2_fam[int(k * len(r2_fam) / n_take)] for k in range(n_take)]
    # dedupe (stride already injective); keep rank-3 rows first for readability
    family = r3 + picks
    assert len(family) == 16 + 185
    # sanity: no label collisions across groups
    labels = [r[0] for r in r2] + [r[0] for r in r1] + [r[0] for r in family]
    assert len(set(labels)) == len(labels), "label collision!"
    input_rows = r2 + r1 + family
    for path, rows in ((OUT / "controls_r2.tsv", r2), (OUT / "controls_r1.tsv", r1), (OUT / "family_subset.tsv", family)):
        with open(path, "w") as f:
            for r in rows:
                f.write("\t".join(r) + "\n")
    with open(OUT / "control_set_239.tsv", "w") as f:
        for r in input_rows:
            f.write("\t".join(r) + "\n")
    print(f"r2={len(r2)} r1={len(r1)} family={len(family)} total={len(input_rows)}")
    print("family rank-3:", len(r3), "family rank-2:", len(picks))

if __name__ == "__main__":
    main()

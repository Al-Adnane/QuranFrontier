#!/usr/bin/env python3.14
"""Tame split-prime part of the Cassels-Tate pairing for r2_11_630 classes 7 and 5.

Uses the direct-script local class map for Q_p*/Q_p*^3 at split primes p=7,15679
and the tame cubic Hilbert pairing (v1,t1)·(v2,t2)=v1*t2-t1*v2 mod 3.
This is only the split-prime tame contribution; wild p=3 and inert p=2,5 remain,
so this is NOT a complete global Cassels-Tate value.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
sys.path.insert(0, str(EVID / "sha3_repro_2026-12-27"))
import sel_phi_direct as D  # noqa: E402

LABEL = "r2_11_630"
S = [2, 3, 5, 7, 15679]
P = 15679
REPS = [7, 5]


def pair(a, b):
    return (a[0] * b[1] - a[1] * b[0]) % 3


def main():
    out = {"label": LABEL, "S": S, "split_primes": [p for p in S if p % 3 == 1],
           "representatives": REPS, "local": {},
           "type_error": "Both x=7 and y=5 are in Sel^phihat(E'); local Tate pairing requires H^1(E[phi]) x H^1(E'[hatphi]); this is only their Hilbert symbol, NOT a Cassels-Tate pairing value.",
           "valid_cassels_tate_purpose": False,
           "full_ct_pairing_7_5": "not_computed",
           "full_ct_reason": "The coefficient inclusion E'[phihat] -> E'[3] has trivial Weil pairing on E'[phihat] x E'[phihat], so the naive global cup product vanishes, but the full Cassels-Tate pairing on Sha(E') is a secondary/Poitou-Tate pairing; its value on [7],[5] is not computed.",
           "naive_global_cup_product_7_5": "zero",
           "ct_needed_for_nonzero_sha": False,
           "consistency_report": "evidence/r2_11_630_consistency_2026-12-27.md",
           "pairing_conflict_report": "evidence/sha3_pairing_conflict_2026-12-27/RESULT.md",
           "local_at_3_qclass": {
               "4": list(D.qclass(3, F(4))),
               "5": list(D.qclass(3, F(5))),
               "7": list(D.qclass(3, F(7))),
               "35": list(D.qclass(3, F(35))),
               "note": "Q_3*/cubes: [7]=[4]^2, [5]=[4], [35]=0; local cubic Hilbert symbol is alternating on the cyclic unit subgroup.",
           },
           "local_at_2_qclass": {
               "5": list(D.qclass(2, F(5))),
               "7": list(D.qclass(2, F(7))),
               "note": "7 and 5 are cubes in Q_2, so local symbol at 2 is trivial.",
           },
           "cubic_residues_mod_15679": {str(q): pow(q, (P - 1) // 3, P) == 1 for q in (5, 7)},
           "note": "local Hilbert symbol diagnostic only; not a global Cassels-Tate value"}
    for p in [p for p in S if p % 3 == 1]:
        pl = D.Place(p)
        classes = [pl.cls((F(q), F(0))) for q in REPS]
        matrix = [[apply_pair(classes[i], classes[j]) for j in range(len(REPS))]
                  for i in range(len(REPS))]
        out["local"][str(p)] = {
            "place": pl.kind,
            "classes_v_t": classes,
            "tame_pairing_matrix_mod3": matrix,
            "any_nonzero": any(v for row in matrix for v in row),
        }
    out["split_prime_nonzero"] = any(v["any_nonzero"] for v in out["local"].values())
    out["global_cassels_tate_complete"] = False
    out["missing_places"] = {"wild": [3], "inert": [2, 5]}
    (EVID / "r2_11_630_cassels_tame_2026-12-27.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True))


def apply_pair(a, b):
    return (a[0] * b[1] - a[1] * b[0]) % 3


if __name__ == "__main__":
    main()

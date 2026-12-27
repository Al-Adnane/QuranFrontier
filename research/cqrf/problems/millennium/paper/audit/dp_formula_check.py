#!/usr/bin/env python3.14
"""Tex lines 127-128: check that the stored dim_alpha_formula at every prime of every family curve equals
d_p = [p = 1 mod 3] + v3(c_p(E)/c_p(E')) (p != 3) and d_3 = v3(c_3(E)/c_3(E')) + 1 - v3(phi'(0)_N),
and that the excess recomputed from the stored local data via (eq:cassels) is 0."""
import json
from pathlib import Path
M = Path(__file__).resolve().parents[2]
def v3(q):
    n, d = q
    k = 0
    while n % 3 == 0: n //= 3; k += 1
    while d % 3 == 0: d //= 3; k -= 1
    return k
bad = 0; nprimes = 0; badcas = 0
for l in open(M / "evidence/sha3_family_2026-12-27/results.jsonl"):
    r = json.loads(l)
    phi0 = int(r["u"]["Ep"]) // int(r["u"]["E"])
    s = 0
    for p, v in r["local"].items():
        p = int(p); nprimes += 1
        if p == 3:
            d = v3((v["c_E"], v["c_Ep"])) + 1 - v3((phi0, 1))
        else:
            d = (1 if p % 3 == 1 else 0) + v3((v["c_E"], v["c_Ep"]))
        bad += d != v["dim_alpha_formula"]
        s += v3((v["c_Ep"], v["c_E"]))
    cas = s + v3((phi0, 1))
    badcas += cas != r["dim_sel_phi"] - r["dim_sel_phihat"]
print("prime entries", nprimes, "d_p formula mismatches", bad, "Cassels (eq) mismatches", badcas)

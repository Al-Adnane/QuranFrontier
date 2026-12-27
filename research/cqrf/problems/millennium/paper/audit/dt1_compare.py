#!/usr/bin/env python3.14
"""Recompute the D-T1 numbers of Section 6.2 (tex line 275) from dt1_results.jsonl (descent, unchanged code)
and dt1_shaan.tsv (analytic Sha with PARI lfun/ellbsd/ellheightmatrix)."""
import json
from collections import Counter
from pathlib import Path
H = Path(__file__).resolve().parent
R = {json.loads(l)["label"]: json.loads(l) for l in open(H / "dt1_results.jsonl")}
S = {}
for l in open(H / "dt1_shaan.tsv"):
    lab, r, se, sep, err = l.rstrip("\n").split("\t")
    S[lab] = (int(r), int(se), int(sep))
def v3(n):
    k = 0
    while n and n % 3 == 0:
        n //= 3; k += 1
    return k
print("curves", len(R), "shaan rows", len(S), "same labels", set(R) == set(S))
print("errors", sum(1 for r in R.values() if "error" in r))
print("spans_ok all", all(r.get("spans_ok") for r in R.values()))
print("rank dist", dict(Counter(r["rank"] for r in R.values())))
ex = Counter(r["excess"] for r in R.values()); print("excess dist", dict(ex))
z = [l for l, r in R.items() if r["excess"] == 0]
print("excess0: Sha_an(E) values", dict(Counter(S[l][1] for l in z)))
z0 = [l for l in z if R[l]["rank"] == 0]
print("excess0 rank0 count", len(z0), "Sha_an(E') values", dict(Counter(S[l][2] for l in z0)),
      "any 3|Sha_an(E')", any(S[l][2] % 3 == 0 for l in z0))
t = [l for l, r in R.items() if r["excess"] == 2]
print("excess2 ranks", dict(Counter(R[l]["rank"] for l in t)))
g = Counter((S[l][1], S[l][2]) for l in t); print("excess2 (Sha_an E, Sha_an E')", dict(g))
for k in g:
    labs = sorted(l for l in t if (S[l][1], S[l][2]) == k)
    sp = Counter((R[l]["dim_sel_phi"], R[l]["dim_sel_phihat"]) for l in labs)
    print("  ", k, len(labs), "splits(phi,phihat)", dict(sp), labs if len(labs) < 6 else labs[:5] + ["..."])
agree = all(R[l]["excess"] == v3(S[l][1]) + (v3(S[l][2]) if S[l][2] > 0 else 0) for l in R if R[l]["rank"] == 0)
print("rank0: excess == v3(Sha_an E)+v3(Sha_an E')", agree)
mis = [l for l in R if R[l]["rank"] == 0 and R[l]["excess"] != v3(S[l][1]) + v3(S[l][2])]
print("rank0 disagreements", mis)
r1 = [l for l in R if R[l]["rank"] == 1]
print("rank1: excess dist", dict(Counter(R[l]["excess"] for l in r1)), "Sha_an(E) values", dict(Counter(S[l][1] for l in r1)))

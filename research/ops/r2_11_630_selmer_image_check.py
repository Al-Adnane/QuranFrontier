#!/usr/bin/env python3.14
"""Independent Step-1 check for r2_11_630: verify explicit Q(S,3) classes 7 and 5
lie outside the alpha-image of E(Q)/phihat E'(Q).

Computes the F3 span of valuations of y(generators) and alpha(T)=1/a3 at S,
using both raw candidate generators and a saturated E-bound basis. Writes JSON.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
CTRL = EVID / "sha3_rank2_controls_2026-12-27"
sys.path.insert(0, str(ROOT / "research/ops"))
sys.path.insert(0, str(EVID / "sha3_repro_2026-12-27"))
import rank2_sha_side as SIDE  # noqa: E402

LABEL = "r2_11_630"
S = [2, 3, 5, 7, 15679]


def vp(n, p):
    if n == 0:
        return 10**9
    v = 0
    while n % p == 0:
        n //= p; v += 1
    return v


def rat_vec(q):
    q = F(q)
    return [(vp(q.numerator, p) - vp(q.denominator, p)) % 3 for p in S]


def span(rows):
    s = {tuple([0] * len(S))}
    for r in rows:
        s |= {tuple((x[i] + m * r[i]) % 3 for i in range(len(S))) for x in list(s) for m in (1, 2)}
    return s, len(s)


def main():
    cand = None
    for l in open(CTRL / "candidates.tsv"):
        p = l.rstrip("\n").split("\t")
        if p[0] == LABEL:
            cand = p; break
    a = json.loads(cand[1]); gens = cand[4]
    gd = SIDE.gp_points(a, gens)
    G0 = [(F(str(x)), F(str(y))) for x, y in SIDE.D._parse_points(gd["G0"])]
    raw = SIDE.D._parse_points(gens)
    # E0 model is Tate form; y(P) is the Kummer coordinate on E0; alpha(T)=1/a3.
    rows_raw = [rat_vec(y) for _, y in [(x, y) for x, y in raw] if y != 0] + [rat_vec(F(1, int(a[2])))]
    rows_sat = [rat_vec(y) for _, y in G0 if y != 0] + [rat_vec(F(1, int(a[2])))]
    sp_raw, n_raw = span(rows_raw)
    sp_sat, n_sat = span(rows_sat)
    v7 = rat_vec(7); v5 = rat_vec(5)
    out = {
        "label": LABEL, "S": S, "model": a,
        "raw_generators": gens, "saturated_generators": [[str(x), str(y)] for x, y in G0],
        "y_classes_raw": [str(y) for _, y in raw if y != 0],
        "y_classes_saturated": [str(y) for _, y in G0 if y != 0],
        "alpha_T_class": "1/630",
        "image_vectors_raw": rows_raw,
        "image_vectors_saturated": rows_sat,
        "image_span_size_raw": n_raw, "image_span_size_saturated": n_sat,
        "image_dim_raw": {1: 0, 3: 1, 9: 2, 27: 3}.get(n_raw),
        "image_dim_saturated": {1: 0, 3: 1, 9: 2, 27: 3}.get(n_sat),
        "v7": v7, "v5": v5,
        "7_in_image": tuple(v7) in sp_sat,
        "5_in_image": tuple(v5) in sp_sat,
        "7_and_5_independent_mod_image": None,
        "certified_outside_image": (tuple(v7) not in sp_sat and tuple(v5) not in sp_sat),
        "caveat": "conditional on direct Selmer admissibility/local completeness; this is a finite F3 span check, not a global torsor certificate",
    }
    # test independence mod image: 5 not in span(image, 7)
    sp2, n2 = span(rows_sat + [v7])
    out["7_and_5_independent_mod_image"] = tuple(v5) not in sp2
    (CTRL / "direct_selmer/r2_11_630_image_check.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()

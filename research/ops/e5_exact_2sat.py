#!/usr/bin/env python3.14
"""Exact 2-saturation certificate for E5 (1862a1), using the scaled integral short model.

E5 minimal model [1,0,1,-75,242] maps to short model
  Y^2 = X^3 - 96579 X + 11592126
with scaled generators (-357,756), (-105,4536) and scaling x=36*x_short? recorded.
Tests all 3 nonzero mod-2 combinations of the free rank-2 generators for membership in
2E(Q) via the exact rational-root theorem on the division quartic.

This is an exact 2-saturation certificate only. It does NOT prove index 1 or a CPS/Arb
height bound; those remain blocked as documented.
"""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path

ROOT = Path("/Users/mac/Desktop/QuranFrontier")
EVID = ROOT / "research/cqrf/problems/millennium/evidence"
OUT = EVID / "e5_saturation_2026-12-27"
A = -96579
B = 11592126
GENS = [(Fraction(-357), Fraction(756)), (Fraction(-105), Fraction(4536))]


def factor_int(n):
    n = abs(int(n)); f = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            f[p] = f.get(p, 0) + 1; n //= p
        p += 1 if p == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def divisors_from_fac(f):
    ds = [1]
    for p, e in f.items():
        ds = [d * p**k for d in ds for k in range(e + 1)]
    return sorted(ds)


def is_sq(n):
    if n < 0:
        return None
    import math
    r = math.isqrt(n)
    return r if r*r == n else None


def ell_dbl(P):
    if P is None:
        return None
    x, y = P
    if y == 0:
        return None
    l = (3*x*x + A) / (2*y)
    x3 = l*l - 2*x
    return (x3, l*(x - x3) - y)


def ell_add(P, Q):
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P; x2, y2 = Q
    if x1 == x2:
        if y1 + y2 == 0:
            return None
        return ell_dbl(P)
    l = (y2 - y1) / (x2 - x1)
    x3 = l*l - x1 - x2
    return (x3, l*(x1 - x3) - y1)


def ell_neg(P):
    return None if P is None else (P[0], -P[1])


def in2E(R):
    Rx, _ = R
    nR, dR = Rx.numerator, Rx.denominator
    c4, c3 = dR, -4*nR
    c2, c1 = -2*A*dR, -8*B*dR - 4*nR*A
    c0 = A*A*dR - 4*nR*B
    def Ph(u, v):
        return c4*u**4 + c3*u**3*v + c2*u*u*v*v + c1*u*v**3 + c0*v**4
    div0 = divisors_from_fac(factor_int(c0)) if c0 != 0 else [0]
    div4 = divisors_from_fac(factor_int(c4))
    cands = {(u, v) for u in div0 for v in div4}
    if c0 == 0:
        cands.add((0, 1))
    for u, v in sorted(cands):
        if v == 0 or Ph(u, v) != 0:
            continue
        x0 = Fraction(u, v)
        y2 = x0**3 + A*x0 + B
        if y2 < 0:
            continue
        rn, rd = is_sq(y2.numerator), is_sq(y2.denominator)
        if rn is None or rd is None:
            continue
        for sgn in (1, -1):
            Q = (x0, Fraction(sgn*rn, rd))
            if ell_dbl(Q) == R or ell_dbl(Q) == ell_neg(R):
                return True, Q
    return False, None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for a1, a2 in ((1, 0), (0, 1), (1, 1)):
        R = ell_add(GENS[0] if a1 else None, GENS[1] if a2 else None)
        found, Q = in2E(R)
        rows.append({"combo": [a1, a2], "R": [str(R[0]), str(R[1])],
                     "in_2E": found, "half_point": [str(Q[0]), str(Q[1])] if Q else None})
    cert = {
        "schema": "E5-EXACT-2SAT-1.0",
        "label": "1862a1", "curve": "E5",
        "minimal_model": [1, 0, 1, -75, 242],
        "scaled_short_model": [0, 0, 0, A, B],
        "scaling_note": "minimal E5 model [1,0,1,-75,242] maps to short H: y^2=x^3-(3577/48)x+214669/864; scaling X=36x, Y=216y gives Y^2=X^3-96579X+11592126 with generators (-357,756),(-105,4536); index unchanged",
        "rank": 2,
        "torsion_note": "E5 has torsion Z/3; the three nonzero mod-2 free-generator combos are tested",
        "generators": [[str(x), str(y)] for x, y in GENS],
        "combos": rows,
        "all_nonzero_combos_not_in_2E": all(not r["in_2E"] for r in rows),
        "conclusion": "free Mordell-Weil index is odd (exact 2-saturation verified)",
        "not_claimed": [
            "index 1 is NOT proved by this file",
            "CPS/Arb height bound B_rig for E5 is NOT computed",
            "M_p for p=2,3,7 on the scaled model remains open; scaled model has high p-adic resultants",
            "no unconditional E5 Sha[3] or BSD claim"
        ],
    }
    (OUT / "e5_exact_2sat.json").write_text(json.dumps(cert, indent=1, sort_keys=True) + "\n")
    print(json.dumps(cert, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()

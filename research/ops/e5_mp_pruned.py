#!/usr/bin/env python3.14
"""Diagnostic pruned p-adic tree for E5 scaled short model M_p values.

Computes max_{t mod p^K} min(v_p(N(t)), v_p(D(t))) with K = v_p(binres)+1 for
p = 2,3,7,19. This is a diagnostic for the CPS height bound; it is not a complete
index-1 certificate.
"""
import json
from pathlib import Path

A = -96579
B = 11592126
K = {2: 29, 3: 25, 7: 9, 19: 3}


def vp(n, p):
    if n == 0:
        return 10**9
    v = 0
    while n % p == 0:
        n //= p; v += 1
    return v


def max_min(A, B, p, Kp):
    best = 0
    states = list(range(p))
    for k in range(1, Kp + 1):
        new = []
        mod = p ** k
        for r in states:
            for a in range(p):
                t = r + a * mod
                N = t**4 - 2*A*t*t - 8*B*t + A*A
                D = 4*(t**3 + A*t + B)
                m = min(vp(N, p), vp(D, p))
                if m > best:
                    best = m
                if m >= k:
                    new.append(t)
        states = new
    return {"p": p, "K": Kp, "Mp": best, "remaining_states": len(states)}


def main():
    rows = [max_min(A, B, p, K[p]) for p in (2, 3, 7, 19)]
    out = {"model": [0, 0, 0, A, B], "Mp": {str(r["p"]): r["Mp"] for r in rows},
           "details": rows,
           "note": "pruned lifting tree diagnostic; CPS/Arb height bound and index-1 proof not completed"}
    p = Path("/Users/mac/Desktop/QuranFrontier/research/cqrf/problems/millennium/evidence/e5_saturation_2026-12-27/e5_mp_diagnostic.json")
    p.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()

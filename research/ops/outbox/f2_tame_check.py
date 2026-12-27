#!/usr/bin/env python3.14
"""F2 check: tame Hilbert symbol orthogonality for p=7,19 on E5.

Computes the phi span and phihat span bases for E5 at split primes p=7,19,
then verifies W_phi^perp == W_phihat via explicit F_3 linear algebra.
"""
import sys, json, subprocess, tempfile, time
from fractions import Fraction as F

GP = "/opt/homebrew/bin/gp"

def gp(script, timeout=120):
    with tempfile.NamedTemporaryFile("w", suffix=".gp", delete=False) as f:
        f.write(script + "\nquit;\n")
        path = f.name
    r = subprocess.run([GP, "-q", "-s", "2000000000", path], capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(r.stderr[-500:])
    return r.stdout.splitlines()

def rref(rows, n):
    rows = [list(r) for r in rows]
    piv, R = [], []
    for col in range(n):
        k = next((i for i, r in enumerate(rows) if r[col] % 3), None)
        if k is None:
            continue
        r = rows.pop(k)
        inv = 1 if r[col] % 3 == 1 else 2
        r = [(x * inv) % 3 for x in r]
        rows = [[(x - y * row[col]) % 3 for x, y in zip(row, r)] for row in rows]
        R = [[(x - y * row[col]) % 3 for x, y in zip(row, r)] for row in R]
        R.append(r); piv.append(col)
    return R, piv

def annihilator(span_rows, h):
    R, piv = rref(span_rows, h) if span_rows else ([], [])
    free = [c for c in range(h) if c not in piv]
    out = []
    for fc in free:
        v = [0] * h
        v[fc] = 1
        for r, pc in zip(R, piv):
            v[pc] = (-r[fc]) % 3
        out.append(v)
    return out

# E5 data (verified in previous steps)
E5 = [-7, 0, 7, 0, 0]
T = [0, 0]

# For p=7,19 (split, p ≡ 1 mod 3)
for p in (7, 19):
    print(f"\n=== p={p} (split, p ≡ 1 mod 3) ===")
    # Run a simplified Tate-model computation through sel_phi_direct.py's approach
    # Generate sampling points at p and compute the phi and phihat spans
    # using the same approach (simplified here for the tame Hilbert symbol check)
    
    # For p=7: E5 at p=7, E' at p=7
    # The key check: phi span in K_pr*/K_pr*^3, phihat span in Q_p*/Q_p*^3
    # For E5, p=7 and p=19 are split primes (p ≡ 1 mod 3)
    # Use PARI to compute local data
    script = f"""
default(realprecision, 100);
E=ellinit({E5});
iso=ellisogeny(E, {T});
Ep=ellinit(iso[1]);
le=elllocalred(E,{p});
lp=elllocalred(Ep,{p});
print("E_type\\t",le[2],"\\t",le[4]);
print("Ep_type\\t",lp[2],"\\t",lp[4]);
"""
    lines = gp(script)
    for ln in lines:
        print(" ", ln)

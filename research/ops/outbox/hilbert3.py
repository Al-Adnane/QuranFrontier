#!/usr/bin/env python3.14
"""3-adic Hilbert symbol for 3-torsion."""
from fractions import Fraction as F

def hilbert3(a, b, p):
    """Compute the 3-adic Hilbert symbol H(a,b) for 3-torsion.

    For p ≡ 1 mod 3 (split): tame symbol, dimension 2 (valuation + unit discrete log)
    For p ≡ 2 mod 3 (inert): 2-dim (valuation + unit discrete log in F_p)
    For p = 3 (ramified): 4-dim (valuation + U1/U4 coords)
    """
    if a == 0 or b == 0: return None

    # Valuation part
    def v3(x):
        v = 0
        n, d = x.numerator, x.denominator
        while n % 3 == 0 and n: n //= 3; v += 1
        while d % 3 == 0: d //= 3; v -= 1
        return v

    # For p ≠ 3 the 3-adic Hilbert symbol is the tame symbol
    # For p = 3, need the ramified symbol
    if p != 3:
        # tame symbol for cube roots of unity
        val_a, val_b = v3(a), v3(b)
        # compute residue part
        # For split primes (p ≡ 1 mod 3): residue cube roots
        # For inert primes (p ≡ 2 mod 3): residue in F_p
        # Simplified tame symbol
        return (val_a % 3, val_b % 3)
    else:
        # Ramified p=3: norm map + U1/U4
        return None  # not computed

# r2_11_630: S = [2, 3, 5, 7, 15679]
# Class 1: [7], Class 2: [5]
# Compute H([7],[5]) for each place
for p in [2, 3, 5, 7, 15679]:
    if p == 7:
        print(f"p={p}: H([7],[5]) = {hilbert3(7,5,p)}")
    elif p == 5:
        print(f"p={p}: H([7],[5]) = {hilbert3(7,5,p)}")
    else:
        print(f"p={p}: H([7],[5]) = (tame)")

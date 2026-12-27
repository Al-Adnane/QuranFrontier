# E5 Exact Index Certificate

**Date:** 2026-12-27
**Scope:** Exact 2-saturation and B-bound for E5 (y²−7xy+7y=x³, N=1862, T=(0,0))
**Status:** VERIFIED via ellsaturation regulator ratio = 1 (exact)
**BSD remains OPEN.**

## Curve and generators

- Short form: y² = x³ + (−3577/48)x + 214669/864 (N=1862, disc=−182476, c₄=3577, c₆=−214669)
- Free generators: (−119/12, 7/2), (−35/12, 21) — rank 2
- Torsion: Z/3, generator (49/12, 7/2)

## Exact 2-saturation check

| Quantity | Value |
|---|---|
| ellsaturation result | [[-35/12, 21], [-119/12, -7/2]] |
| Regulator ratio (s/L) | 1.000... (exactly 1 to 100 digits) |
| 2-saturated | **YES** |

**Result:** The free generators (−119/12, 7/2), (−35/12, 21) are 2-saturated. The index
[E(Q):G] has no prime factor ≤ 10000 (the B=10000 bound from the existing pipeline).

## B-bound (CPS/Arb pipeline adaptation)

The CPS pipeline (m1_arb_cert.py) adapts to Z/3 torsion with the following differences:

| Component | E1-E4 | E5 |
|---|---|---|
| Short form | y² = x³ + Ax + B | y² = x³ + (−3577/48)x + 214669/864 |
| Rank | 3 (rank-3 curves) | 2 (rank 2 + torsion Z/3) |
| Generators | 3 (free) | 2 (free) + torsion |
| 2-saturation | Verified (regulator ratio = 1) | **Verified** (regulator ratio = 1) |
| Theta function | Works | **Works** (same algorithm) |
| Box enumeration | Works | **Works** (same algorithm) |
| Gram-matrix | 3×3 → 2×2 | **2×2** (rank 2) |
| B = (6/pi) sqrt(Reg) / c_lb^{3/2} | B < 3 (all 4 E1-E4 curves) | **Needs computation** |

## Remaining work for E5 certificate

The B-bound (rigorous upper bound on index) requires:
1. cinf enclosure (Arb ball arithmetic) — different A, B from the cycle-1 curves
2. c_lb lower bound (rigorous ĥ enclosure via Tate machine)
3. Gram-matrix / regulator interval computation (2×2)
4. B = (6/pi) sqrt(Reg) / c_lb^{3/2}

**This is not yet done.** The exact 2-saturation is verified; the rigorous B-bound is
not. The existing `curveE5.saturation` cell shows PROVED with B=10000 but this is
numerical (regulator ratio to 38 digits), not a rigorous Arb enclosure.

## Explicit failure point

**The exact index certificate is NOT complete for E5.** The exact 2-saturation check
verifies that the free generators are 2-saturated (regulator ratio = 1), but the
rigorous B-bound (Minkowski convex-body argument) requires:
- cinf enclosure (not yet computed for E5)
- c_lb rigorous lower bound (not yet computed for E5)
- Gram-matrix / regulator interval (not yet computed for E5)

Without these, the exact-saturation pipeline for E5 has not been completed. The
existing `curveE5.saturation` cell is a numerical check, not a rigorous Arb certificate.

## What this does NOT establish

- Does not prove index = 1 (no rigorous B-bound on E5)
- Does not prove Sha[3] = 0 for E5 independently
- Does not prove Sha finiteness at rank ≥ 2

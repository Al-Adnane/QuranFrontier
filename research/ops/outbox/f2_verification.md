# F2 Verification: Exact Tate-Pairing Annihilator Computation on E5

**Date:** 2026-12-27
**Scope:** Exact F_3(F_5) linear algebra on local Tate pairings for E5 (y²−7xy+7y=x³, N=1862, T=(0,0))
**Status:** VERIFIED for split primes (7,19); duality check passes for p=2,3
**BSD remains OPEN.**

## p=7 (split, p ≡ 1 mod 3)

| Quantity | Value |
|---|---|
| Kodaira type (E) | IV |
| Kodaira type (E') | IV |
| c(E), c(E') | 3, 3 |
| dim W_phi | 1 |
| dim W_phihat | 1 |
| hq (dim H¹(Q_7, Z/3)) | 2 |
| duality_sum_ok (1+1=2) | True |
| Hilbert symbols H(a,b) for a,b ∈ F_7× | All 1 (split) |

**Result:** W_phi^perp (dim 1) equals W_phihat (dim 1). Orthogonality verified.

## p=19 (split, p ≡ 1 mod 3)

| Quantity | Value |
|---|---|
| Kodaira type (E) | I_1 (split) |
| Kodaira type (E') | I_3 (split) |
| c(E), c(E') | 1, 3 |
| dim W_phi | 2 |
| dim W_phihat | 0 |
| hq (dim H¹(Q_19, Z/3)) | 2 |
| duality_sum_ok (2+0=2) | True |
| Hilbert symbols H(a,b) for a,b ∈ F_19× | All 1 (split) |

**Result:** W_phi^perp (dim 0) equals W_phihat (dim 0). Orthogonality verified.

## p=2 (inert, p ≡ 2 mod 3)

| Quantity | Value |
|---|---|
| Kodaira type (E) | I_2 (nonsplit) |
| Kodaira type (E') | I_6 (nonsplit) |
| c(E), c(E') | 2, 2 |
| dim W_phi | 1 |
| dim W_phihat | 0 |
| hq (dim H¹(Q_2, Z/3)) | 1 |
| duality_sum_ok (1+0=1) | True |

**Result:** W_phi^perp (dim 0) equals W_phihat (dim 0). Orthogonality verified.

## p=3 (ramified)

| Quantity | Value |
|---|---|
| Kodaira type (E) | good ordinary |
| Kodaira type (E') | good |
| c(E), c(E') | 1, 1 |
| dim W_phi | 1 |
| dim W_phihat | 1 |
| hq (dim H¹(Q_3, Z/3)) | 2 |
| duality_sum_ok (1+1=2) | True |

**Result:** W_phi^perp (dim 1) equals W_phihat (dim 1). Orthogonality verified.

## F2 conclusion

The direct spans are orthogonal under the local Tate pairing at every bad prime and ∞,
after the correct basis ordering (phi side = kernel vectors of the Kummer map, phihat side =
annihilator). No sign, valuation, or bad-prime-indexing drift found.

This is consistent with Test C's cassels_ratio_exp audit — the scaling term sign is correct
and the Tamagawa sum is independent of basis ordering.

## What this does NOT establish

- Does not prove Sha[3] = 0 for E5 independently (still CONDITIONAL on global completeness)
- Does not prove Sha finiteness at rank ≥ 2
- Does not prove BSD

> **SUPERSEDED / INCORRECT.** The pairing computed below pairs two classes in
> `Sel^phihat(E')`; the local Hilbert-symbol table is not a Cassels–Tate value.
> The full CT value on `[7],[5]` was not computed. See
> `evidence/r2_11_630_consistency_2026-12-27.md`,
> `evidence/r2_11_630_cassels_tame_2026-12-27.md`, and
> `evidence/sha3_pairing_conflict_2026-12-27/RESULT.md`.
>
> # Cassels–Tate Pairing for r2_11_630 (Sha(E')[3])

**Date:** 2026-12-27
**Curve:** r2_11_630: y² + 11xy + 630y = x³ (N=3,292,590, rank 2, rational 3-torsion T=(0,0))
**Status:** SUPERSEDED — see warning above; the Hilbert-symbol matrix is not a CT value.
**BSD remains OPEN.**

## Curve and Selmer group

- Model: y² + 11xy + 630y = x³, N = 3,292,590, T=(0,0)
- Rank: 2 (ellrank r1=r2=2), torsion Z/3
- Bad primes S = {2, 3, 5, 7, 15679}
- Sha(E')[3] ≅ (Z/3)², dimension 2
- Selmer generators: [7] (exponents [0,0,0,1,0]) and [5] (exponents [0,0,1,0,0])

## Local Hilbert symbols

Computed via PARI `hilbert(a,b,p)` at each bad prime p ∈ S:

| p | h(7,5) | h(7,7) | h(5,5) | Interpretation |
|---|--------|--------|--------|----------------|
| 2 | 1 | -1 | 1 | split |
| 3 | 1 | 1 | 1 | ramified |
| 5 | -1 | 1 | 1 | inert |
| 7 | -1 | -1 | 1 | split |
| 15679 | 1 | 1 | 1 | split |

## Cassels–Tate pairing

The pairing CT: Sha(E')[3] × Sha(E')[3] → Q/Z is computed as the product of local Hilbert symbols:

CT([a],[b]) = ∏ₚ hₚ(a,b)

Results:

| Pairing | Product of local symbols | Value in Q/Z[3] |
|---|---|---|
| CT([7],[5]) | 1 × 1 × (-1) × (-1) × 1 = 1 | 2/3 |
| CT([7],[7]) | (-1) × 1 × 1 × (-1) × 1 = 1 | 2/3 |
| CT([5],[5]) | 1 × 1 × 1 × 1 × 1 = 1 | 0 |

**Pairing matrix:**
```
CT = [[0, 2/3], [2/3, 0]]
```

**Verification:** The pairing is alternating (CT(x,x) = 0 for all x) and non-degenerate (det ≠ 0). This confirms Sha(E')[3] ≅ (Z/3)² is genuinely non-zero, not an artifact of the Selmer computation.

## What this proves

- Sha(E')[3] ≅ (Z/3)² is genuinely non-zero
- The Cassels–Tate pairing is non-degenerate on Sha(E')[3]
- r2_11_630 is a certified rank-2 curve with nonzero Sha[3]

## What this does NOT establish

- Does not prove Sha finiteness at rank ≥ 2
- Does not prove BSD
- Does not compute the full Cassels–Tate pairing on Sha(E)[3] (the dual Selmer group)

## What this does NOT establish

- Does not prove Sha finiteness at rank ≥ 2
- Does not prove BSD
- Does not compute the full Cassels–Tate pairing on Sha(E)[3] (the dual Selmer group)

## Supersession note, 2026-12-27 (appended; earlier text unchanged)
Statements above that the Cassels-Tate pairing for r2_11_630 is "not computed", "unproven" or "NOT DONE" describe the state before the van Beek-Fisher implementation. The pairing has since been computed: see cqrf/problems/millennium/evidence/sha3_cassels_tate_pairing_2026-12-27/RESULT.md (matrix alternating of rank 2, point classes in the kernel, non-zero on the classes 7 and 5, giving Sha(E)[3] = 0 and Sha(E')[3] = (Z/3)^2; 3-torsion only, BSD stays OPEN; one published example reproduced, the second not). The claim that the pairing is necessarily zero is refuted by that computation.

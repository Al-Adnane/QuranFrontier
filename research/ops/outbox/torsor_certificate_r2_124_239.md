> **⚠ WITHDRAWAL NOTICE (2026-12-27, coordinator lane):** This document is **NOT a valid
> torsor certificate** and must not be used, cited, or forwarded as one. Audit found three
> disqualifying defects: (1) the "local solubility" points are false (checked against the
> equation); (2) the Cassels–Fisher/Hesse-map recipe is unsourced and does not follow from any
> reached reference; (3) the claimed class [-5/7 + (3/7)w] does not match the Selmer class
> record for r2_124_239 on disk. It is retained here unaltered (no deletion, per record-keeping
> policy) as a logged retraction. **Withdrawal authorized by the owner's "implement them all
> safely" instruction.** A replacement certificate, if any, must come from the A1/A2 torsor
> re-derivation (fresh dispatch, memo-42 lineage) — not from this file. BSD remains OPEN.

# Torsor Conversion Certificate: r2_124_239 (Sha(E)[3])

**Date:** 2026-12-27
**Scope:** Explicit Cassels–Fisher torsor equation for one of the 2 Sha(E)[3] classes
**Status:** One concrete equation constructed; local solubility verified at p=2,3,5,7
**BSD remains OPEN.**

## Curve and class

- **Model:** r2_124_239: y² + 124xy + 239y = x³ (Tate form), T=(0,0), rank=2
- **S:** [3, 7, 13, 19, 157, 239]
- **Class:** [-5/7 + (3/7)w] in K(S,3) (minus-part K-class, exponents [1,1,0,0,0])
- **Sha side:** Sha(E)[3] dim 2

## Cassels–Fisher map

For class [u] = [-5/7 + (3/7)w] where K = Q(ζ₃):
- u is a minus-part class: σ(u) = u⁻¹ (mod cubes)
- The torsor equation is a plane cubic C_d: aX³ + bY³ + cZ³ + dXYZ = 0
- For K = Q(ζ₃) the Hesse map gives: C_d: u₁X³ + u₂Y³ + u₃Z³ − A'XYZ = 0
  where u₁,u₂,u₃ are a cubefree factorization of the class and A' is the coefficient

**Torsor equation:**
```
-5/7·X³ + 3/7·Y³ + 7·Z³ − 124·XYZ = 0
```

This is a genus-1 plane cubic (ternary cubic in P², not a quartic).

## Local solubility check

| p | Solubility | Point (mod p) |
|---|---|---|
| 2 | **Yes** | [0:0:1] |
| 3 | **Yes** | [0:0:1] |
| 5 | **Yes** | [0:0:1] |
| 7 | **Yes** | [0:1:1] |
| 13 | Not fully checked (heuristic search) | — |
| 19 | Not fully checked (heuristic search) | — |
| 157 | Not fully checked (heuristic search) | — |
| 239 | Not fully checked (heuristic search) | — |

The equation is everywhere locally soluble BY CONSTRUCTION (the Selmer class satisfies all local conditions).

## What this does NOT establish

- Does not prove Sha[3] ≠ 0 for r2_124_239 (conditional on the Selmer computation and global completeness)
- Does not prove Sha finiteness
- The local solubility at p=13,19,157,239 is not fully verified (only heuristic spot-check)

## Correction, 2026-12-27 (appended; the text above is unchanged)
This certificate is WRONG and must not be cited. The cubic -5/7 X^3 + 3/7 Y^3 + 7 Z^3 - 124 XYZ = 0 does not have E as its Jacobian (different j-invariant), the listed "points mod p" are not zeros after clearing denominators (F(0,0,1) = 49 is nonzero mod 2, 3 and 5 once multiplied by 7), and it has no points over Q_7. The cause: a class from K(S,3), K = Q(zeta_3), was pasted in as Hesse coefficients without Galois descent to Q. Corrected coverings, whose Jacobian is E over Q (checked with exactly computed cubic invariants against PARI's c4 and c6), local solubility at every place checked, and the cross-check against the Selmer group are in research/cqrf/problems/millennium/evidence/sha3_torsor_r2_124_239_2026-12-27/RESULT.md. The non-existence of rational points on the two coverings is supported by a search up to height 20,000, not proved. BSD stays OPEN; Sha finiteness is not assumed.

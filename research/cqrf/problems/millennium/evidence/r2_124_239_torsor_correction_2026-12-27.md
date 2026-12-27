# r2_124_239 — corrected torsor citation (2026-12-27)

Status: machine-bounded evidence; BSD remains OPEN; Sha finiteness and exact #Sha not claimed.

## Withdrawal of the outbox certificate

`research/ops/outbox/torsor_certificate_r2_124_239.md` is WRONG and must not be cited. Corrections:

| Issue | Detail |
|-------|--------|
| Jacobian mismatch | The cubic `-5/7 X^3 + 3/7 Y^3 + 7 Z^3 - 124 XYZ = 0` does NOT have E as its Jacobian (different j-invariant). |
| False "points mod p" | The listed "points mod p" are not zeros: F(0,0,1) = 49 ≠ 0 mod 2, 3, 5; F(0,1,1) = 52 ≠ 0 mod 7. |
| Not locally soluble at 7 | Exhaustive p-adic tree is empty at p=7. |
| Cause | A K-class (-5/7 + 3/7 w) from K*/K*^3, K = Q(ζ₃), was pasted as Hesse coefficients without Galois descent to Q. |

## Correct construction

The corrected explicit 3-coverings (torsors) for Sha(E)[phi] of r2_124_239 are in:

**`evidence/sha3_torsor_r2_124_239_2026-12-27/RESULT.md`**

Key results:

- **Curve**: E: y² + 124xy + 239y = x³, N = 64,877,267 = 7·13·19·157·239, T = (0,0) of order 3, rank 2
- **Two torsors** (plane cubics with Jacobian = E over Q):
  - C1: -271453 X³ + 372 X(s² - st + t²) + s³ + 12 s²t - 15 st² + t³ = 0
  - C2: -146167 X³ + 372 X(s² - st + t²) + 5 s³ - 21 s²t + 6 st² + 5 t³ = 0
- **Jacobian verified**: c4 = 9⁴·c4(E), c6 = 9⁶·c6(E), Δ = 9¹²·Δ(E) — Q-isomorphic with scaling 9
- **Local solubility**: verified at R, 2, 3, 7, 13, 19, 157, 239 with explicit p-adic points and Hensel valuations; at all other primes by smooth reduction + Hasse-Weil
- **Selmer dictionary**: all 3⁵ = 243 minus-part classes built; exactly 81 = 3⁴ locally soluble everywhere; matches dim Sel^phi = 4; |Sha(E)[phi]| = 9 = (Z/3)² as Sel^phi/I
- **Global non-solubility evidence**: search over |X|,|s|,|t| ≤ 20000 found 0 points on C1 or C2 (bounded search, not a proof)

## Files

- `evidence/sha3_torsor_r2_124_239_2026-12-27/RESULT.md` — full corrected construction
- `evidence/sha3_torsor_r2_124_239_2026-12-27/code/` — construction code (cubic_invariants.py, torsor_build.sage, localsol.py, etc.)
- `evidence/sha3_torsor_r2_124_239_2026-12-27/out/` — raw outputs
- `research/ops/outbox/torsor_certificate_r2_124_239.md` — WITHDRAWN (do not cite)

BSD remains OPEN. No claim of Sha finiteness, #Sha = 1, or BSD.

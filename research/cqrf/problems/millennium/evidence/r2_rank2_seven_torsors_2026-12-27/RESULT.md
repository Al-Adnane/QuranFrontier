# Explicit 3-coverings for the seven remaining Sha(E')[φ̂] rank-2 controls (2026-12-27)

Status: additive, machine-bounded evidence; BSD remains OPEN. The previous claim that
these seven torsors were blocked on Magma was incorrect: the Tate-normal-form
Cassels–Fisher map constructs them directly.

## Construction

For `E: y^2 + a1 x y + a3 y = x^3`, a class representative `m | a3` in `Q(S,3)`
gives the plane cubic

```
m X^3 + Y^3 + (a3/m) Z^3 - a1 X Y Z = 0.
```

All seven curves have two explicit representatives `m1, m2` dividing `a3`. The
common Jacobian was verified in Sage (`EllipticCurve_from_cubic` on the trivial
cubic `(1,1,a3)`, which has point `(1:-1:0)`; the seven `E'` j-invariants match
exactly). Smooth `F_p` points were found at every prime in `S`; a smooth point
gives a `Q_p` point by Hensel. Since the singular primes satisfy
`sing ⊂ primes(3·a3·(27a3−a1^3)) ⊆ S`, Hasse–Weil supplies smooth points at all
other primes.

| label | E `[a1,0,a3,0,0]` | S | class reps `m` | torsor `(m, 1, a3/m)` | Jacobian | local S |
|---|---|---|---|---|---|---|
| r2_16_546 | `[16,0,546,0,0]` | 2,3,7,13,5323 | 13, 7 | (13,1,42), (7,1,78) | = E' | all pass |
| r2_17_1932 | `[17,0,1932,0,0]` | 2,3,7,23,47251 | 23, 7 | (23,1,84), (7,1,276) | = E' | all pass |
| r2_29_1610 | `[29,0,1610,0,0]` | 2,3,5,7,23,19081 | 23, 7 | (23,1,70), (7,1,230) | = E' | all pass |
| r2_29_462 | `[29,0,462,0,0]` | 2,3,5,7,11,2383 | 11, 7 | (11,1,42), (7,1,66) | = E' | all pass |
| r2_38_1638 | `[38,0,1638,0,0]` | 2,3,7,13,5323 | 13, 3 | (13,1,126), (3,1,546) | = E' | all pass |
| r2_47_1155 | `[47,0,1155,0,0]` | 2,3,5,7,11,36319 | 11, 7 | (11,1,105), (7,1,165) | = E' | all pass |
| r2_73_1260 | `[73,0,1260,0,0]` | 2,3,5,7,354997 | 7, 3 | (7,1,180), (3,1,420) | = E' | all pass |

Each row has from `sha_side.jsonl`: `dim Sel^φ=1`, `dim Sel^φ̂=4`,
`dim Sha(E)[φ]=0`, `dim Sha(E')[φ̂]=2`, excess 2. The two representatives are the
quotient basis elements from `sha_classes.jsonl` and are independent modulo the
rational-point image. Hence each curve has explicit independent everywhere-locally-
soluble 3-coverings of E', proving `Sha(E')[3] != 0` pairing-free.

## Files

- `research/ops/r2_seven_torsors_verify.py`
- `verification.json` (full point lists, Jacobian j's, Selmer data, digest)
- This report.

The two remaining rank-2 controls (`r2_124_239`, `r2_159_449`) have the nonzero
side `Sha(E)[φ]` and may need the dual/minus-part torsor model; they are separate.

# Positive-control audit: 681b1 (2026-12-27)

Status: internal audit. BSD remains OPEN. This documents running the proposed `681b1`
positive control against the current 3-isogeny pipeline.

## Computed facts for 681b1 (PARI/GP 2.19.1)

| invariant | value |
|---|---|
| conductor | 681 |
| rank | 0 (`ellrank = [0,0,0,[]]`) |
| torsion | `Z/2 x Z/2` (order 4) |
| root number | +1 |
| analytic Sha | `L(E,1)/ellbsd(E) = 9.000...` |
| isogeny degrees in class | matrix has entries 1, 2, 4 only; no degree 3 |
| rational 3-torsion | none (`E(Q)_tors = Z/2 x Z/2`) |
| rational 3-isogeny | none (no degree-3 entry in the isogeny matrix) |

## Consequence for the pipeline

`681b1` is **not a valid positive control for the 3-isogeny/rational-3-torsion
descent** used here: that descent requires a rational point `T` of order 3 (or at least
a rational degree-3 isogeny in the chosen normal form), and `681b1` has neither.
It is a positive control for a **full 3-Selmer / 3-descent** computation, not for this
3-isogeny implementation.

The actual positive controls for this pipeline are:

- 7 rank-0 curves with rational 3-torsion and Sha_an=9 (1638j3, 1953g3, 2366d1, 2709b3,
  4914n1, 5514a2, 5859e1), all excess 2;
- 28 rank-1 curves with rational 3-torsion and Sha_an=9, all excess 2;
- 10 rank-2 curves from the preregistered search, all direct excess 2 (8 on
  `Sha(E')[3]`, 2 on `Sha(E)[3]`).

If a full 3-Selmer engine is acquired later, `681b1` should be run there as the
independent positive control; it cannot be substituted into the 3-isogeny pipeline
without changing the method.

## What remains valid

- The rational-3-torsion controls above already exercise detection of nonzero
  `Sha[3]` at ranks 0, 1, and 2, including both excess directions and the scaling term at
  3 (1638j3, 1953g3, 2709b3).
- `681b1`'s `Sha_an=9` and rank 0 are consistent with known 3-descent theory, but its
  verification is a task for a different algorithm.

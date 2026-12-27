# Q4 boundary falsification sample, N in [500,000, 1,000,000] (2026-12-27)

Status: bounded falsification test only; BSD remains OPEN. The analytic-Sha oracle is
BSD-conditional. This is not an exhaustive interval search and does not prove that no
witness exists.

## Sample

- Generation box: `0 <= a1 <= 200`, `1 <= a3 <= 2000`, rank-2 certified queue
  (16,472 curves total); selected subset with `500,000 <= N <= 1,000,000`: **720 curves**.
- All 720 were evaluated by the PARI oracle (`scripts/oracle_worker.gp`, same criterion as
  the rank-2 controls): 720 `ok`, 0 timeouts/errors, **0 positives** (no analytic Sha
  product divisible by 3), 0 nonintegral; all 720 classified `negative`.
- 246 were already in the frozen rank-2 oracle rows; 474 were newly evaluated in this
  separate additive run (frozen oracle files untouched).

## Framing

- This is strictly a **falsification sample**, not a "smallest conductor" theorem:
  it covers one generation box, not every curve in the interval.
- Separately, the preregistered rank-2 search did find rank-2 rational-3-torsion curves
  with direct excess 2 (nontrivial `Sha[3]`) in the box at higher conductors; the
  smallest among those 10 has conductor `3,292,590` (`r2_11_630`, with
  `Sha(E')[3]` dimension 2 under the direct Selmer computation). That is a witness, not
  a minimality claim.
- The main 3,827-curve family (conductor `< 500,000`, rank >= 2, rational 3-torsion) has
  no analytic-Sha 3-divisible curve and excess 0 everywhere.

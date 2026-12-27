# Q2: Selmer-excess vs. witness closure — Audit

**Verdict: PARTIAL** — excess > 0 can be separated from uncertified rank jump, but the separation is not exact; local-image assumption is heuristic; rank saturation is bounded, not complete.

## Rank saturation

| Cell | Status | Bound | Method | Exact? |
|---|---|---|---|---|
| curve(-16,1).saturation | PROVED | B=100000 | ellsaturation regulator ratio | Numerical (regulator ratio to 38 digits) |
| curve(-13,4).saturation | PROVED | B=100000 | ellsaturation regulator ratio | Numerical |
| curve(14,1).saturation | PROVED | B=10000 | ellsaturation regulator ratio | Numerical |
| curve(19,16).saturation | PROVED | B=10000 | ellsaturation regulator ratio | Numerical |
| curveE5.saturation | PROVED | B=10000 | ellsaturation | Numerical |

No uncertified rank jump detected: all four cycle-1 curves have r1=r2=3 in ellrank, and ellsaturation leaves the regulator unchanged. However, saturation is only verified up to primes B=10000/100000, not against arbitrary heights.

## Missing rational generator — independence check

`sha3_isogeny_descent.py` lines 371-390: The `mw_independence` function checks:
- All points on curve (ellisoncurve)
- det(H)/prod(H_ii) > REG_NORM_TOL (= 1e-20) — numerical check at PARI height normalisation
- Not exact; it's a numerical test, not a certified independence proof

For E5: `curveE5.rank` cell shows r1=r2=2 with points (-14,-49), (-7,-7), T=(0,0). Independence is numerically confirmed but not exactly certified.

## E5 Sha[3]=0 — conditional

| Cell | Status | Claim | Blocker |
|---|---|---|---|
| curveE5.sha_3 | CONDITIONAL | dim Sel^{φ̂}=1=dim E(Q)/φ̂E'(Q); dim Sel^φ=2=dim E'(Q)/φE(Q); dim Sel_3=3=dim E(Q)/3E(Q), so Sha[3]=0 | local-image-completeness lemma (hand-argued, finite sampling not standalone proof) |

E5 Sha[3]=0 is **NOT** PROVED. It is CONDITIONAL on the local image completeness lemma at p=2,3,7,19.

## Heuristic/float local-image assumption

The descent code (`sha3_isogeny_descent.py` lines 371-390):
- Samples p-adic points via ellordinate at O(p^24)
- Computes sampled span of class_vec values
- If `len(sp) > need`: raises RuntimeError (aborts loudly)
- If `len(sp) < need`: records `span_meets_formula=False`, continues to compute excess (but conclusion notes INCOMPLETE)
- **Cannot distinguish** "formula wrong" from "sample too sparse" — it uses only `len(sp) == need` for pass/fail
- The local image completeness is not machine-verified; the sampling approach cannot prove completeness

## Test E overclaim scrub — COMPLETED

Test E was run. 2 issues found and fixed:
- `stratum_tables.md:278`: Sha[3^inf]=0 overclaim → changed to Sha[3]=0 (finiteness OPEN)
- `sha3_e5_selmer_2026-12-27.md:5`: stale digest afd1b121 → 38b6cfe0

All other 87 docs reviewed: correctly scoped.

## Verdict

Excess > 0 CAN be separated from uncertified rank jump (rank saturation + independence check + ellrank r1=r2), but:
- Saturation is bounded (B=10000/100000), not complete
- Independence check is numerical, not exact
- Local-image completeness is heuristic, not machine-verified
- E5 Sha[3]=0 is CONDITIONAL, not a certified witness

A genuine Sha[3] ≠ 0 witness (excess > 0) has NEVER been observed in this pipeline. All family curves have excess = 0; all falsification controls (Sha_an=9) give excess = 2. Excess = 2 on controls is consistent with the Cassels-Tate pairing (dim Sha[3] even).
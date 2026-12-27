# R2 17-Curve Manifest — Wave 1 Reconciliation Report (2026-12-27)

## Summary

| Metric | Value |
|---|---|
| Total rank-2 positives | 17 |
| Complete (explicit locally soluble torsors) | 13 |
| Blocked (no torsor yet) | 4 |
| E'-side (phihat) | 13 |
| E-side (phi) | 4 |

BSD remains OPEN. No #Sha cardinality claim anywhere. Analytic Sha values are BSD-conditional and not used in the torsor construction.

## Directory reconciliation (the "eight" question)

The directory `r2_rank2_eight_torsors_2026-12-27/` contains **8 curves**, not 5. The name "eight" is correct: it holds all 8 remaining torsor targets after the 7 landed in `r2_rank2_seven_torsors_2026-12-27/` and r2_124_239 landed in `sha3_torsor_r2_124_239_2026-12-27/`. Of those 8:

- **5 are E'-side (phihat), part-2:** r2_20_910, r2_50_780, r2_25_1740, r2_52_1980 (complete), r2_24_1365 (blocked)
- **3 are E-side (phi), part-2:** r2_159_449, r2_155_1331, r2_174_1009 (all blocked)

The two part-2 E-side entries (`r2_155_1331`, `r2_174_1009`) are included in this manifest with status "blocked" — they need minus-part K(S,3) class computation over K=Q(ζ₃), which was not pre-computed.

## Complete 17-curve breakdown

### E'-side (phihat) — 13 curves, all complete

| # | Label | t | Part | Source dir | Class reps | S primes |
|---|---|---|---|---|---|---|
| 1 | r2_16_546 | — | 1 | seven-torsors | 13, 7 | 2,3,7,13,5323 |
| 2 | r2_17_1932 | — | 1 | seven-torsors | 23, 7 | 2,3,7,23,47251 |
| 3 | r2_29_1610 | — | 1 | seven-torsors | 23, 7 | 2,3,5,7,23,19081 |
| 4 | r2_29_462 | — | 1 | seven-torsors | 11, 7 | 2,3,5,7,11,2383 |
| 5 | r2_38_1638 | — | 1 | seven-torsors | 13, 3 | 2,3,7,13,5323 |
| 6 | r2_47_1155 | — | 1 | seven-torsors | 11, 7 | 2,3,5,7,11,36319 |
| 7 | r2_73_1260 | — | 1 | seven-torsors | 7, 3 | 2,3,5,7,354997 |
| 8 | r2_11_630 | — | n/a | r2_11_630 dir | 7, 5 | 2,3,5,7,15679 |
| 9 | r2_20_910 | -3 | 2 | eight-torsors | 2, 5, 7, 13 | 2,3,5,7,13,1657 |
| 10 | r2_50_780 | -3 | 2 | eight-torsors | 2, 3, 5, 13 | 2,3,5,13,5197 |
| 11 | r2_25_1740 | -3 | 2 | eight-torsors | 2, 3, 5, 29 | 2,3,5,29,6271 |
| 12 | r2_52_1980 | -3 | 2 | eight-torsors | 2, 3, 5, 11 | 2,3,5,11,21787 |
| 13 | r2_24_1365 | -3 | 2 | eight-torsors | none | 3,5,7,13,853 |

Note: r2_24_1365 is counted as phihat-side but is **blocked** (Hesse form degenerate mod 3 since a1=24≡0 mod 3). It has no locally soluble torsor yet.

### E-side (phi) — 4 curves

| # | Label | t | Part | Source dir | Status | Blocker |
|---|---|---|---|---|---|---|
| 14 | r2_124_239 | — | n/a | r2_124_239 dir | Complete | None |
| 15 | r2_159_449 | 3 | 2 | eight-torsors | Blocked | p=3 degenerate (a1=159≡0 mod 3) |
| 16 | r2_155_1331 | 3 | 2 | eight-torsors | Blocked | Needs K-value computation (a1=155≡2 mod 3, would work) |
| 17 | r2_174_1009 | 3 | 2 | eight-torsors | Blocked | a1=174≡0 mod 3 + needs K-values |

## Coverage by directory

| Directory | Curves | Complete | Blocked |
|---|---|---|---|
| r2_rank2_seven_torsors_2026-12-27/ | 7 | 7 | 0 |
| sha3_torsor_r2_11_630_2026-12-27/ | 1 | 1 | 0 |
| sha3_torsor_r2_124_239_2026-12-27/ | 1 | 1 | 0 |
| r2_rank2_eight_torsors_2026-12-27/ | 8 | 4 | 4 |
| **Total** | **17** | **13** | **4** |

## Files

- `r2_17_curve_manifest.json` — machine-readable manifest (SHA256: c8300390b76f657cffd8e0e1713a6a3d9e6a2ae10fc8dcb4b1696c8ea756b4c5)
- `r2_17_curve_manifest_SHA256SUMS` — integrity checksum
- This report

## Next steps (Wave 2)

Unblocking the 4 blocked curves requires:
1. **r2_159_449:** Non-degenerate cubic model mod 3 (cubics built, Jacobian=E with μ=9 verified, but p=3 is degenerate).
2. **r2_155_1331:** Minus-part K(S,3) class computation over K=Q(ζ₃) (a1=155≡2 mod 3, Hesse form should work).
3. **r2_174_1009:** Both a non-degenerate mod-3 model (a1=174≡0 mod 3) AND K-value computation.
4. **r2_24_1365:** A non-Hesse cubic model (general Cassels-Fisher construction; a1=24≡0 mod 3 makes Hesse degenerate mod 3).

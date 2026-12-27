# Q5: Cross-prime coherence & higher-rank wall — Audit

**Verdict: NOT_DONE for p-adic comparison; higher-rank wall explicitly OPEN** — no Reg_p computation, no I-A short computation, no II-A/V-A scope tags; higher-rank wall cells unchanged.

## p-adic / Iwasawa computations

| Cell | Status | Evidence |
|---|---|---|
| curve(N).padic_L (E1-E4) | UNMODELED | PARI ellpadicL(E,5,1,0,0) stack-overflows at p=5, n=1, all attempted stack sizes (0.95–3.8 GB). Control function returns immediately on small conductor. |
| evidence/padic_resource_boundary.json | Created | Documents the stack boundary — 0.95 GB, 1.9 GB, 3.8 GB all overflow; modular-symbols path fails at msinit(65428,2) itself |
| controlled check | Running | Control ellpadicL on small conductor (11a1) works — 6 ms |

## Reg_p vs Reg

**NOT COMPUTED.** Search for "Reg_p", "p-adic regulator", "reg_p" across the repo found nothing beyond the padic_resource_boundary documentation. The p-adic regulator has never been computed for any curve in the pipeline. The `occlusion_repro.py` and `occlusion_repro.py` reference `reg_prefix_78` but this is 2-descent regulator, not p-adic regulator.

## II-A / V-A scope tags

**NOT PRESENT.** Search for "II-A", "V-A", "scope tag" across specs/ and tooling/ found nothing. No scope-tag system exists in the repo.

## I-A short computation

**NOT PRESENT.** Search for "I-A", "short computation" across the repo found nothing. No short p-adic comparison has been run.

## Higher-rank wall (grid cells, unchanged)

| Cell | Status | Blocker |
|---|---|---|
| general.rank_eq_an_ge2 | OPEN | No general analogue of Gross–Zagier/Kolyvagin; not a compute ticket |
| general.sha_finite_ge2 | OPEN | No general finiteness proof for rank ≥ 2 |
| general.p_part_an_le1 | CONDITIONAL | Conditions on p (good ordinary/residual representation) and on E |
| general.full_leading_coefficient | OPEN | Rank ≥ 2, all-prime Sha order, exceptional zeros |

## Genuine r ≥ 2 cycle

The certified L'''(E,1) work (G1-G3/G4/H1 Arb balls) establishes ord_(s=1) L(E,s) = 3 for the four cycle-1 curves — this is the highest anchor the pipeline has. Beyond this, no 10-20 year motivic or formalization targets are integrated.

## Verdict

- **Cross-prime coherence:** NOT_DONE. No p-adic/Iwasawa comparison exists with finite-descent bounds. Reg_p vs Reg conflation is unaddressed.
- **Higher-rank wall:** Explicitly OPEN in the grid. No 10-20 year target is separated from near-term audit work in any scope tag.
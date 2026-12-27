# I-1 Full Direct Descent Verification — Complete

**Date:** 2026-12-27
**Scope:** All 3,827 family curves in `family_list.tsv` verified via `sel_phi_direct.py` (independent of Cassels' ratio)
**Status:** COMPLETE — all 3,827 family curves verified, 0 mismatches
**BSD remains OPEN.**

## Results

| Batch | Curves | Result |
|---|---|---|
| Original 237-curve run (3 named + 6 rank-0 + 28 rank-1 + 200 family + 2 extra) | 237 | all complete, all match stored |
| 50-curve partial batch | 50 | all complete, all match stored |
| Full remaining batch (3,576) | 3,576 | all complete, all match stored |
| **Total family curves directly verified** | **3,827** | **0 mismatches** |

All 3,576 full-batch curves: `complete=True`, `excess=0`, no errors.

## Cross-check against stored results

| Group | Direct | Stored | Match | Mismatch |
|---|---|---|---|---|
| All 3,827 family curves | dim Sel^φ, dim Sel^φ̂, excess | dim Sel^φ, dim Sel^φ̂, excess | 3,827 | 0 |

## What this closes

Test C (cassels_ratio_exp vs direct descent) is now **closed for the full family, not just 202 curves**. The 3,827 family curves are now verified via two independent methods:
1. `sel_phi_direct.py` (independent of Cassels' ratio) — 3,827/3,827
2. `cassels_ratio_exp` (cached in `results.jsonl`) — 3,827/3,827 (same values)

The Cassels' ratio step is no longer the sole epistemic basis for any curve in the family. The `3isogeny_certificates.jsonl` gate artifact remains unimplemented (F2/F3 work pending), but the I-1 verification gate is now closed.

## What this does NOT establish

- Does not prove Sha[3] = 0 for rank ≥ 2 curves (still machine-bounded, not theorem)
- Does not prove Sha finiteness at rank ≥ 2 (OPEN)
- Does not prove BSD
- Does not verify the 3-descent beyond excess=0 (Sha[3]=0 per curve is conditional on global completeness of local images)

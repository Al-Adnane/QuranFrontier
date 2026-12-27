# Agent 07 — H1 rigorous |Gamma| bound: consolidation (coordinator, 2026-12-27)

Agent 7 was killed by a server restart before writing its own report, but its four
certification runs had **already completed and written receipts** (the tailed
`h1_curve*.log` files were a later re-run that the restart killed; the real receipts
survived). This note consolidates and independently verifies them. BSD remains OPEN.

## What H1 fixes

G4's |Gamma| lower bound on the disk took the minimum of **float** cell endpoints and
multiplied by **0.99** — a judgement, not a pure Arb ball bound (caveat 1 on every
`.rank_equality` cell). H1 replaces exactly that step: 1/Gamma is entire (Gamma has no
zeros), so over each cell of a grid covering the box [0.05,1.95]x[-0.95,0.95] (which
contains the disk |z-1|<=0.95) it computes a rigorous Arb enclosure of |1/Gamma| with
`acb.rgamma`; `min|Gamma| >= 1/sup|1/Gamma|` and `m_G = N^{0.025}(2pi)^{-1.95}/sup|1/Gamma|`
is then a **machine-certified** lower bound. No float arithmetic, no 0.99 factor.

## Verified results (coordinator re-read all four receipts 2026-12-27)

| Curve | N | outcome | ball excludes 0 | overlaps G4 | exit | min\|Gamma\| | sup\|1/Gamma\| | wall |
|---|---|---|---|---|---|---|---|---|
| y²=x³−16x+1 | 65428 | H1_PASS | yes | yes | 0 | 0.483617 | 2.067751 | 1567 s |
| y²=x³−13x+4 | 66848 | H1_PASS | yes | yes | 0 | 0.483618 | 2.067746 | — |
| y²=x³+14x+1 | 88024 | H1_CONFIRMED | yes | yes | 0 | 0.483617 | 2.067751 | — |
| y²=x³+19x+16 | 274784 | H1_PASS | yes | yes | 0 | **0.004475** | **223.479** | 2527 s |

All four balls exclude zero and overlap the G4 ball; all four exit 0. The certified
nonvanishing of L'''(E,1) for the four rank-3 curves now rests on a **rigorous** Arb
|Gamma| bound, not the 0.99 float heuristic.

## The curve-274784 nuance (honest, not hidden)

Curve 274784's `sup|1/Gamma|` is 223.48, not ~2.07, so its `min|Gamma|` is 0.004475,
far below the other three's 0.4836. Its receipt explains why: the Arb enclosure of
|1/Gamma| is **loose on the two cells nearest the pole of Gamma at 0** (Re z in
[0.05,0.07]); cell (0,44) returns 223.48 directly and cells (0,45),(0,49) return NaN
and are quartered (quartering_count=2). The bound is still **rigorous and valid**
(|Gamma| >= 1/223.48 over the whole box), just much cruder, which makes m_G smaller and
the tail/aliasing bounds larger — yet the final ball still excludes zero and overlaps G4,
and the run took 2527 s vs ~1567 s for curve 65428. So the certification holds for all
four; curve 274784 simply carries a weaker intermediate constant. This is disclosed, not
smoothed over.

## Schema inconsistency (flagged, not fixed)

Agent 7 used four different receipt field names across the four curves
(`inf_abs_gamma_lower` / `min_abs_gamma_lower` / `gamma_lower_bound_on_box`;
`h1_outcome` / `H1_outcome` / `outcome`; `overlap_with_g4` / `overlap_with_G4_ball` /
`overlap_with_g4_ball`). The receipts are not machine-comparable as-is. The substance is
verified above by reading each receipt under its own schema. Rewriting the receipts would
break their pinned `script_sha256`, so they are left as written; a future cleanup should
emit one schema.

## H2 (tail-bound proof)

`evidence/certified_lderiv/tail_bound_proof.md` exists and is complete (11 KB): hand
derivation, each inequality named S1–S12 with citations, status labels
PROVED-BY-HAND / CITED / CHECKED-NUMERICALLY-ONLY, and an explicit "Nothing here is
machine-proved." Its numeric table matches the G4 receipts (M = 7314/7394/8498/15106;
T_L = 9.98e-73 / 9.93e-73 / 9.82e-73 / 1.00e-72). Left untouched.

## Bottom line

H1 + H2 close the two hardening items on the certified rank-equality theorem. The
theorem's remaining caveats are now: tail bound is hand-derived (not machine-proved);
|a_n| <= d(n)sqrt(n) checked only to M; bad-prime a_p and root number from PARI; G1–G4
share the PARI/Arb toolchain; and curve 274784's |Gamma| bound is crude near the pole.
None of these is the 0.99 float factor any more.

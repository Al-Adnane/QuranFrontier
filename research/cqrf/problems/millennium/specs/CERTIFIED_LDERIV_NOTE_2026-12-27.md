# Certified nonvanishing of L'''(1) and rank equality for four rank-3 elliptic curves over Q

Date: 2026-12-27. Status: owner-approved `CERTIFIED_NONVANISHING` recorded in each curve's `.rank_equality` cell of `evidence/bsd_obligation_grid.json`. BSD remains OPEN.

## Theorem (four-curve, machine-bounded)

For each of the four curves E below, `ord_(s=1) L(E,s) = 3 = rank E(Q)`:

| Curve | N | root number | raw L'''(E,1) (real part, agent 1 / G4) | G4 outcome |
|---|---|---|---|---|
| y² = x³ − 16x + 1 | 65428 | −1 | 44.178861742581283663011262423768116… ± 3.7e−64 / ± 1.4e−73 | G4_CONFIRMED |
| y² = x³ − 13x + 4 | 66848 | −1 | 46.595827025034489317849361218013423… ± 4.2e−64 / ± 1.4e−73 | G4_CONFIRMED |
| y² = x³ + 14x + 1 | 88024 | −1 | 45.876136439476836810212156614894550… ± 4.3e−64 / ± 1.2e−73 | G4_CONFIRMED |
| y² = x³ + 19x + 16 | 274784 | −1 | 101.753891034275200065576005332826610… ± 3.3e−64 / ± 7.7e−74 | G4_CONFIRMED |

The two independent Arb balls overlap and both exclude zero for every curve. See `evidence/certified_lderiv/summary.md` and `evidence/certified_lderiv/g4/g4_summary.md`.

## Chain of reasoning

1. **G0, root number.** PARI `ellrootno(E) = −1` for all four (exact, from local data). The functional equation forces the analytic order to be odd.
2. **Certified nonvanishing of the third derivative.** G1–G3 (`tooling/certified_lderiv.py`) bound the approximate functional equation in `acb` ball arithmetic, bound the tail and the Cauchy-contour aliasing error, and emit an interval for the **raw** third derivative `L'''(E,1)`. The independent G4 reviewer (`tooling/certified_lderiv_g4.py`, script sha256 `46f55029a04f5f48e7a759b02988bd40468b0548eff2dea5e0a3d9e2ca73eef9`) reproduces it with different contour parameters (r = 0.3, R = 0.95, N_nodes = 260, 288 bits, tail target 10⁻⁷² vs agent 1's r = 0.25, R = 0.9, N_nodes = 320, 240 bits). Four G4 receipts:
   - `receipt_curve0_N65428.json`, sha256 `f74093de9d5b0c8b911c5d121b0124d7b9ef52e6ce704e74ed4de05e33e2c344`
   - `receipt_curve1_N66848.json`, sha256 `155a6e4c1baea57e35a2e987703c3a62c22c94fddcb0521dcebd1746de421287`
   - `receipt_curve2_N88024.json`, sha256 `93009e5db91bb07cc7a287797de1100da6aa2a5f07ad497097028065c01acee9`
   - `receipt_curve3_N274784.json`, sha256 `322af49100f0aa790f4d7c3014b6964791e3952913f7fcbede02e5cee47a75b9`
   Hence `L'''(E,1) ≠ 0`, so the analytic order is ≤ 3; with step 1 it is in {1, 3}.
3. **Algebraic rank 3.** PARI `ellrank(E,4) = [3,3,0,L]` (machine-bounded 2-Selmer rank 3, three independent points, trivial torsion).
4. **Gross–Zagier (1986) + Kolyvagin (1988).** Analytic order 1 implies algebraic rank 1; the contrapositive with step 3 excludes order 1.
5. **Conclusion.** Analytic order = algebraic rank = 3 for these four curves.

## Convention and the closed `3!` point

The certified ball is for **raw `L'''(E,1)`**, which equals the second output of PARI `ellanalyticrank` and `lfun(L,1,3)` (ratio 1.000…; see `CERTIFIED_LDERIV_SPEC_2026-12-27.md` §1). The division by `3!` occurs **only** in the BSD leading-coefficient formula, at `tooling/bsd_leading_coefficient.py:395` (and lines 397, 594: `quot = (L / math.factorial(r)) * (t * t) / (omega * reg * c)`). The grid's `.sha_pred` text uses the same convention. The spec's §6 item 2 open point is therefore closed by inspecting the code: there is no `3!` inconsistency to fix, and no rank-2 rerun is required to settle the convention. The certified nonvanishing statement is insensitive to the constant `3!` anyway.

## Six caveats attached to every `.rank_equality` cell

1. SUPERSEDED (2026-12-27). The G4 run's `|Γ|` lower bound took the minimum of float cell endpoints times `0.99`. The H1 rerun replaces it with a rigorous Arb enclosure of `|1/Γ|` via `acb.rgamma` over the 9,025-cell cover, with no float factor and no quartering. Receipts: `evidence/certified_lderiv/h1/` (primary) and `evidence/certified_lderiv/h1_rgamma_captured/` and `h1_rgamma/curve3_N274784/` (captured-log reruns, EXIT=0). Reviews: `evidence/certified_lderiv/h1_review/REVIEW.md`, `h1_review2/REVIEW2.md`, `h1_review3/REVIEW3.md`. Provenance caveats: per-run `CAPTURE_NOTE.md` files; the script's hardcoded `exit_code: 0` is not evidence; curve 2's internal-copy receipt has unverified provenance (`h1_rgamma_captured/curve2_N88024/C3_PROVENANCE.md`).
2. The root number `ε = −1` comes from PARI `ellrootno`, not derived here.
3. The tail bound is checked by hand and numerically, not machine-proved.
4. `|a_n| ≤ d(n)√n` is a theorem (Hecke multiplicativity plus Deligne/Hasse) but was checked computationally only up to `M` (7,314–15,106).
5. `a_p` at bad primes come from PARI; good-prime `a_p` were cross-checked against PARI `ellan` and by point counts.
6. G1–G3 and G4 share the PARI/Arb toolchain and the approximate-functional-equation method; G4's general-r aliasing bound and `|Γ|` cover were re-derived by hand, not in Lean.

This is a machine-bounded result, not a Lean proof, and is bound to these four curves and these receipts.

## What this does not establish

- **BSD itself**, or the order formula (`#Ш`, `Reg`, `∏c_p`) for any curve.
- **Finiteness of `Ш`** for rank ≥ 2; `Ш[2^∞] = 0` is known for these curves from 2-descent, but odd primary `Ш` is unmodeled.
- **Anything about curves outside this four-curve list**; `general.rank_eq_an_ge2` remains OPEN.
- A general p-adic BSD leading-term formula. The p = 5 `ellpadicL` diagnostic at rank 3 is resource-blocked; see `evidence/padic_bsd_diagnostic_2026-12-27.md`.

## Audit-lane status (frozen)

`instrument_guard` still reports `evidence/receipt_m16.md` STALE (emitted epoch 0 vs current instrument epoch 1), and rebuilding it with `occlusion_repro` fails check `O2` (`before_not_square=True ... joint_sqrt=1/1=True`), so no epoch-1 receipt is written and the guard exits 1. Per the 2026-12-27 goal, the audit/guard lane is frozen here; no further audit scaffolding is expanded until Phase 2 produces an actual 3-Selmer / `Ш[3]` result. Nothing in the certified rank-equality theorem depends on `receipt_m16.md`.

# Input-sensitivity stress test — design (test-1, BSD sprint, 2026-12-27)

Question: how much "hidden Ш[3]" could a rank-input error absorb in the 3,827-curve family?
The family squeeze (excess 0 ⇒ Ш[3]=0) takes the rank r from Cremona's tables (mwrank),
rechecked with PARI `ellrank` on all 3,827 (`../sha3_family_2026-12-27/rank_check/`). Both
are 2-descent implementations of the same method. The squeeze needs only r: if the true rank
were LOWER than the input r, true excess = computed excess + (input r − true r) could be ≥ 1,
i.e. a rank overestimate by 1 hides one dimension of Š and could mask Ш[3]≠0. This audit
measures how firmly the rank inputs are pinned on a stratified subset and states the residual
risk honestly.

Tooling: PARI/GP 2.19.1 at /opt/homebrew/bin/gp, every call `gp -s 1000000000 -q`, sequential,
timeout 300 s/call, start/end wall times logged per call. Sage not used (no independent rank
check added beyond a second fresh `ellrank` session). All numbers below come from the logged
runs in `runs/` (this directory); hashes in `SHA256SUMS`.

## Stratum 1 — all 16 rank-3 curves

The 16 rank-3 curves of the family (from `results.jsonl`, rank field = 3):
201042o1, 216634a1, 240426e2, 250604a1, 282286c1, 287014d1, 290594f1, 307622b1, 308691b1,
310868a1, 356590d1, 413231b1, 447764a1, 474734e1, 479446c1, 490945j1.

For each: (a) `ellsaturation(E, G, 10^4)` and `ellsaturation(E, G, 10^5)` on the table
generators G (Cremona elldata, as stored in `family_list.tsv`); (b) fresh `ellrank(E,12)`.
gp quirk honoured: `ellsaturation` takes a LIST of points; calls sequential.

Cross-reference, not redone: 201042o1 and 308691b1 already have exact lattice computations
(memo 27 `../../research_notes/bsd_10_agents/27_reconcile_201042_descent.md` for 201042o1;
A-308691 / memo 13 for 308691b1). Those established: 201042o1 E's ellrank basis saturated,
the E₂ defect (index 3) is curve-specific; 308691b1 both bases saturated, index 1. The
`ellsaturation`/`ellrank` runs here are fresh confirmations on the table generators, not a
redo of the lattice work.

## Stratum 2 — stratified sample of 100 rank-2 curves

Population: 3,811 rank-2 family curves. Strata: (S-size, Cassels-ratio exponent) cells —
the two discrete inputs that shape the local Selmer computation — crossed with conductor
deciles for spread. Cassels-ratio exponent values occurring among rank-2 curves:
{−3, −1, 1, 3} (the values 0 and 2 occur only for rank-3 curves: 12 and 4 respectively).
S-size ranges 2..7. 20 populated cells.

Allocation: 100 total, largest-remainder over cell populations with a minimum of 1 per
populated cell; within each cell, curves picked at evenly-spaced conductor positions with a
fixed seed (20261227) so the sample spreads across deciles. Design logged in
`analysis_all.json` (design2 block) and reproduced by `driver.py`.

Per curve: `ellsaturation(E, G, 10^4)` + fresh `ellrank(E,12)`.

Sample (100 labels), by cell: see `analysis_all.json` → rank2 rows and design2.

## Stratum 3 — ~30 of the 722 φ′(0)_N = 3 curves

The 722 curves with φ′(0)_N = 3 are identified by the exact field in `results.jsonl`:
`u = {"E": u_E, "Ep": u_Ep}` (the `ellglobalred` minimal-scaling factors of the Velu working
models), with the condition v₃(u_Ep) − v₃(u_E) = 1 ⇔ φ′(0)_N = 3 (P3_FORMULA_CHECK.md §1:
φ′(0)_N = φ′(0)_model · u_E′/u_E and φ′(0)_model = 1 on the Velu models). Verified count:
722 = 721 rank-2 + 1 rank-3 (240426e2).

Sample: 30 curves, same (S-size, ratio-exp) cell allocation as stratum 2 (largest remainder,
min 1/cell, seed 20261227, evenly-spaced conductor spread); 240426e2 included (it is the
unique rank-3 member, cell (4,0)).

For each: independent recomputation of the p=3 local inputs —
- c₃(E), c₃(E′) via `elllocalred` on the working model AND on the global minimal model
  (`ellminimalmodel`);
- u-scaling via `ellglobalred` (and `ellminimalmodel` scaling as a cross-check);
- E′ rebuilt from E and T by the Velu/`ellisogeny(E,[0,0])` construction (same canonical
  construction as the stored run, fresh session);
- conductor check N(E) = N(E′) = N(E₀); torsion check T on E₀ of order 3;
- image dimension dim α(E(Q₃)) = v₃(c₃(E)/c₃(E′)) + 1 + v₃(u_E) − v₃(u_Ep) (Schaefer);
compared to the stored `local3` / `local["3"]` (c_E, c_Ep, dim_alpha_formula, kodaira types,
sampled_span_size) and to the Sage cross-check values in `p3_check/sage_p3.json`.
Expect 0 mismatches; a mismatch would be significant.

## Sensitivity statement (computed per audited curve, aggregated in the memo)

For each audited curve: rank-certificate strength = (fresh `ellrank` lower = upper = table
rank) ∧ (table generators independent, witnessed by `ellsaturation` running without error and
returning a same-rank basis) ⇒ rank pinned by a 2-descent upper bound plus explicit
independent points. What a rank overestimate by 1 would do: true excess = computed excess + 1
⇒ dim Š[φ] + dim Š[φ̂] = r_true + 2 > r_true + 1 ⇒ possible Š[3] ≠ 0 ⇒ the curve would move
out of the family claim. Subset-wide verdict and residual risk for the unaudited remainder
are stated in the memo (`../../research_notes/bsd_10_agents/37_input_sensitivity.md`).
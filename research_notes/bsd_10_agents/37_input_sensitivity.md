# 37 — Input-sensitivity stress test: how much hidden Ш[3] could a rank error absorb? (test-1, BSD sprint)

Date: 2026-12-27. Agent: test-1 (input-sensitivity stress test). Scope: audit the rank/saturation
assumptions behind the 3,827-curve family result (excess 0 ⇒ Ш[3]=0, machine-bounded) on a
stratified subset, and state the residual risk honestly for the unaudited remainder.

**BSD remains OPEN. No #Sha claim is made here. This memo writes only itself, the new evidence
directory `evidence/sha3_input_sensitivity_2026-12-27/`, and scratch; it modifies no existing file.**

---

## 0. VERDICT (up front)

- **116 rank curves audited (16 rank-3 + 100 stratified rank-2): the rank input is firmly pinned on
  every one.** Fresh PARI `ellrank` returns lower = upper = table rank and s = 0 on **116/116**;
  `ellsaturation` on the table generators returns a saturated basis on **116/116** (100/100 rank-2
  return the input generators unchanged; 15/16 rank-3 unchanged; the single rank-3 basis change,
  201042o1, is verified **unimodular** — det 1 — so the generators are saturated, not defective).
- **30 of the 722 φ′(0)_N = 3 curves audited: 0 mismatches.** Independent gp recomputation of
  c₃(E), c₃(E′) (`elllocalred`, working + minimal models), the u-scaling (`ellglobalred`), the
  conductor/torsion checks and the Schaefer image dimension reproduces every stored `local3` /
  `local["3"]` field on 30/30 curves.
- **A rank overestimate by 1 is ruled out on the audited subset.** It would require the fresh
  `ellrank` upper bound to exceed the true rank *and* the table generators to be dependent — both
  contradicted by the runs above (and, for the two special rank-3 curves, by the exact lattice
  computations of memo 27 / A-308691).
- **Subset-wide:** the family's excess-0 is **not** an artifact of rank overestimation on the
  audited subset. For the unaudited ~3,711 rank curves the fresh saturation/rank check was *not*
  extended; there the rank rests on the original `rank_check` (PARI `ellrank` on all 3,827,
  lower = upper = table rank, s = 0) plus mwrank table provenance — two 2-descent implementations
  of the same method. No anomaly is observed anywhere in the audited subset, and the independent
  analytic-Š (`allbigsha`) and direct-Selmer cross-checks corroborate, but a bug *shared* by both
  2-descents on an unaudited curve is not logically excluded by this audit. See §6.

---

## 1. The sensitivity question, stated precisely

The family squeeze computes, per curve, excess = dim Sel^φ + dim Sel^φ̂ − (r + 1) and finds
excess = 0 on all 3,827, concluding Ш(E)[3] = Ш(E′)[3] = 0. The Selmer dimensions are fixed by
local data; the rank r enters only through the formula. The dimension argument needs only r:

- the tabulated generators are r independent points, so **true rank ≥ r_input**;
- `ellrank`'s upper bound gives **true rank ≤ r_input**;
- hence true rank = r_input, and excess 0 ⇒ Š[3] = 0.

If the input r **overestimated** the true rank by 1 (r_input = r_true + 1), then
dim Sel^φ + dim Sel^φ̂ = r_input + 1 = r_true + 2, so the *true* excess
= dim Sel^φ + dim Sel^φ̂ − (r_true + 1) = **1**, i.e. dim Š[φ] + dim Š[φ̂] = 1 and Š[3] ≠ 0 would
be possible — the curve would move out of the family claim, and the computed excess-0 would be an
artifact. (Note the direction: an *over*estimate hides one dimension of Š. An *under*estimate is
impossible here because the tabulated generators are independent points witnessing r_true ≥ r_input.)
This audit measures how firmly r_input = r_true is pinned, and what the residual risk is.

The rank inputs came from Cremona's tables (mwrank) and were rechecked with PARI `ellrank` on all
3,827 (`../sha3_family_2026-12-27/rank_check/`: lower = upper = table rank, s = 0, no conflicts).
**Both are 2-descent implementations of the same method** — that shared-method limitation is the
residual risk this audit probes.

## 2. Tools, environment, integrity (memo 19 rules)

- PARI/GP **2.19.1** at `/opt/homebrew/bin/gp` (verified present). Every run:
  `gp -s 1000000000 -q`, **sequential**, timeout 300 s/call, start/end wall times logged per call.
  Sage **not** used (it would add no independent rank check beyond a second fresh `ellrank`).
- Every number below comes from a logged run in
  `evidence/sha3_input_sensitivity_2026-12-27/runs/` (`.gp` script + `.log` with start/end/rc);
  hashes in `evidence/sha3_input_sensitivity_2026-12-27/SHA256SUMS` (300 files, `shasum -c` clean).
- Total gp wall time ≈ 1 h (rank-3 batch ~37 min at bounds 10⁴+10⁵; rank-2 batch ~3 min at 10⁴;
  p-3 batch ~1 min; plus a ~20 min side investigation of the 201042o1 basis change). Within budget.
- gp quirks honoured: `ellsaturation` takes a **LIST** of points; calls sequential.
- Design (strata, allocation, seed) logged in `evidence/.../DESIGN.md` and `sample_design.json`.

## 3. Task 1 — all 16 rank-3 curves

The 16 rank-3 family curves (from `results.jsonl`). For each: `ellsaturation(E,G,10⁴)` and
`ellsaturation(E,G,10⁵)` on the table generators G, and a fresh `ellrank(E,12)`.

| curve | sat 10⁴ | sat 10⁵ | fresh ellrank [lo,hi,s] | verdict |
|---|---|---|---|---|
| 201042o1 | basis changed¹ | basis changed¹ | [3,3,0] | saturated (unimodular), rank pinned |
| 216634a1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 240426e2 | = input | = input | [3,3,0] | saturated, rank pinned |
| 250604a1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 282286c1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 287014d1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 290594f1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 307622b1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 308691b1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 310868a1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 356590d1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 413231b1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 447764a1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 474734e1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 479446c1 | = input | = input | [3,3,0] | saturated, rank pinned |
| 490945j1 | = input | = input | [3,3,0] | saturated, rank pinned |

¹ **201042o1 basis change resolved (not a defect).** `ellsaturation` returned
[[34,−14],[31,19],[25,−104]] in place of the table G = [[34,−14],[31,19],[35,−21]]. Verified with
an independently coded general-Weierstrass group law (cross-checked against gp `elladd`/`ellmul`
on 6 operations, all MATCH — `grouplaw.py`, `runs/verify_201042_basis.log`):
**[31,19] + [35,−21] = [25,−104]**, so the returned basis W = [v₁, v₂, v₂+v₃] differs from
G = [v₁,v₂,v₃] by the change matrix [[1,0,0],[0,1,0],[0,1,1]], **det = 1 (unimodular)**. Hence
⟨W⟩ = ⟨G⟩ and the table generators **are** saturated at 10⁴ and 10⁵; gp simply returned an
equivalent reduced basis. (gp's `ellsaturation` is not guaranteed to return the input unchanged
even for a saturated input, so "basis changed" alone is not evidence of a defect — the
unimodularity check is what settles it.)

**Cross-references (not redone).** 201042o1 and 308691b1 already have exact lattice computations:
memo 27 (`27_reconcile_201042_descent.md`) established that 201042o1's E has a **saturated**
ellrank basis (the index-3 defect was on the isogenous curve E₂, curve-specific, and does not
affect E's rank), and A-308691 / memo 13 established 308691b1's bases are saturated (index 1).
The fresh `ellsaturation`/`ellrank` runs above are consistent with both.

**Result: 16/16 rank-3 curves have rank pinned at 3** (fresh ellrank lower = upper = 3, s = 0,
which with the proved rank also gives Ш[2] = 0), and the table generators are saturated at the
tested bounds. No change to any rank input.

## 4. Task 2 — stratified sample of 100 rank-2 curves

**Design.** Population 3,811 rank-2 curves. Strata: (S-size, Cassels-ratio exponent) cells — the
two discrete inputs that shape the local Selmer computation — crossed with conductor deciles for
spread. Ratio-exp values occurring among rank-2 curves: {−3,−1,1,3} (0 and 2 occur only for rank-3:
12 and 4 curves). S-size 2..7. 20 populated cells. Allocation: 100 total, largest-remainder over
cell populations, minimum 1 per populated cell; within each cell, evenly-spaced conductor picks
with fixed seed 20261227. (Full design + labels: `DESIGN.md`, `sample_design.json`.)

**Per-stratum results** (n = sampled; sat = `ellsaturation` returned the input generators, i.e.
saturated at 10⁴; rank = fresh ellrank lower = upper = 2; s₀ = ellrank s = 0):

| (S-size, rex) | n | sat | rank pinned | s=0 |  | (S-size, rex) | n | sat | rank pinned | s=0 |
|---|---|---|---|---|---|---|---|---|---|---|
| (2,−1) | 1 | 1 | 1 | 1 |  | (5,−3) | 12 | 12 | 12 | 12 |
| (2,1) | 1 | 1 | 1 | 1 |  | (5,−1) | 18 | 18 | 18 | 18 |
| (3,−3) | 1 | 1 | 1 | 1 |  | (5,1) | 7 | 7 | 7 | 7 |
| (3,−1) | 5 | 5 | 5 | 5 |  | (5,3) | 1 | 1 | 1 | 1 |
| (3,1) | 3 | 3 | 3 | 3 |  | (6,−3) | 6 | 6 | 6 | 6 |
| (3,3) | 1 | 1 | 1 | 1 |  | (6,−1) | 6 | 6 | 6 | 6 |
| (4,−3) | 6 | 6 | 6 | 6 |  | (6,1) | 3 | 3 | 3 | 3 |
| (4,−1) | 17 | 17 | 17 | 17 |  | (6,3) | 1 | 1 | 1 | 1 |
| (4,1) | 8 | 8 | 8 | 8 |  | (7,−3) | 1 | 1 | 1 | 1 |
| (4,3) | 1 | 1 | 1 | 1 |  | (7,−1) | 1 | 1 | 1 | 1 |

Conductor-decile coverage of the 100: deciles 0..9 = {4,5,9,9,12,11,10,10,9,21} (all ten deciles
represented; decile 9 is over-weighted because the largest cells sit at high conductor).

**Result: 100/100 rank-2 curves have (a) saturated table generators at 10⁴ (every curve returned
the input generators unchanged — no basis change anywhere in the sample), (b) fresh ellrank
lower = upper = 2, (c) s = 0.** No rank input changes; no saturation defect.

## 5. Task 3 — ~30 of the 722 φ′(0)_N = 3 curves: p = 3 local inputs

**Exact field identified.** The 722 curves with φ′(0)_N = 3 are picked out by the field `u` in
`results.jsonl` — `u = {"E": u_E, "Ep": u_Ep}`, the `ellglobalred` minimal-scaling factors of the
Velu working models — via **v₃(u_Ep) − v₃(u_E) = 1** ⇔ φ′(0)_N = 3 (P3_FORMULA_CHECK.md §1:
φ′(0)_N = φ′(0)_model · u_E′/u_E and φ′(0)_model = 1 on the Velu models). Verified count **722**
= 721 rank-2 + 1 rank-3 (240426e2). Sample: 30 curves, same cell allocation as §4 (min 1/cell,
seed 20261227); 240426e2 included (unique rank-3 member, cell (4,0)).

**Recomputation** (fresh gp session, `runs/p3_*.gp`/`.log`): E′ rebuilt from E and T by the
Velu/`ellisogeny(E,[0,0])` construction; c₃(E), c₃(E′) by `elllocalred` on the working model
**and** on the global minimal model (`ellminimalmodel`); u-scaling by `ellglobalred` (cross-checked
against the `ellminimalmodel` scaling); conductor check N(E) = N(E′) = N(E₀); torsion check
ord(T) = 3; image dimension dim α(E(Q₃)) = v₃(c₃(E)/c₃(E′)) + 1 + v₃(u_E) − v₃(u_Ep) (Schaefer).

**Result: 0 mismatches on 30/30 curves.** Every stored field reproduced: u_E, u_Ep (30/30);
c₃(E), c₃(E′) (30/30, working = minimal); Kodaira types at 3 (30/30); Schaefer dimension
(30/30; sample dim distribution {0:21, 1:9}); sampled span = 3^dim (30/30); the `local["3"]`
cross-values (30/30); conductor and torsion checks (30/30); subset membership v₃(u_Ep)−v₃(u_E)=1
(30/30). The stored `local3`/`local["3"]` values are also consistent with the Sage cross-check in
`p3_check/sage_p3.json` (which the family run already matched on all 3,827). **A mismatch would
have been significant; there is none** — the φ′(0)_N = 3 stratum's local inputs are pinned, so no
"hidden Ш[3]" is hiding in a local-input error on this sample.

## 6. Sensitivity statement and residual risk

**Per-certificate strength (audited subset).** For each of the 116 rank curves the rank is pinned
by three agreeing sources: (i) fresh `ellrank` lower = upper = table rank (a 2-descent upper bound
plus ellrank's own independent point witnesses); (ii) the table generators are independent and
**saturated** (`ellsaturation` at 10⁴, and 10⁵ for rank-3; 201042o1's basis change verified
unimodular); (iii) for the two special rank-3 curves, the exact lattice computations (memo 27 /
A-308691). s = 0 throughout gives Ш[2] = 0 given the proved rank. This is about as firm as a
machine-bounded rank certificate gets: an overestimate by 1 would have to falsify (i) *and* (ii)
simultaneously.

**What a rank overestimate by 1 would do** (restated for the record): true excess = computed
excess + 1 = 1 ⇒ dim Š[φ] + dim Š[φ̂] = 1 ⇒ Š[3] ≠ 0 possible ⇒ the curve leaves the family claim.
**On the audited subset this is ruled out** (116/116 rank pinned; 30/30 p-3 inputs exact).

**Subset-wide verdict.** The family's excess-0 is **not** an artifact of rank overestimation on the
audited subset. The audit found **zero** rank changes, **zero** saturation defects (the one basis
change is unimodular), and **zero** p-3 local mismatches.

**Residual risk for the unaudited ~3,711 rank curves (honest statement).** This audit extended the
fresh `ellrank` + `ellsaturation` check to 116 of 3,827 curves. For the remaining ~3,711 the rank
rests on the original `rank_check` — PARI `ellrank` on all 3,827 with lower = upper = table rank,
s = 0, no conflicts — plus mwrank table provenance. **Both are 2-descent implementations of the
same method**, so a bug *shared* by mwrank and PARI that overestimates the rank by 1 on an
unaudited curve is **not logically excluded by this audit**. What limits that residual risk:

1. The original `rank_check` required lower = upper = table rank on **all 3,827**; a rank gap or a
   lower < upper conflict would have been flagged, and there were none (`rank_check_result.json`:
   0 conflicts, 0 gaps, s = 0 on 3,827).
2. The 116 fresh runs agree with the original on every curve — no evidence of a transient defect
   in the original run, and no curve in the audited subset shows any rank/saturation anomaly.
3. Independent corroboration that does **not** rely on the rank computation: the `allbigsha`
   analytic-Š cross-check (`../sha3_family_2026-12-27/allbigsha_comparison.json`) finds no family
   isogeny class with 3 | analytic Š — if an unaudited curve's rank were overestimated *and* its
   Š[3] ≠ 0, analytic Š would be divisible by 3, which is not observed. And the direct Selmer
   rebuild (`../sha3_direct_selmer_full_2026-12-27/`, 3,827/3,827, excess 0, no Cassels' formula)
   confirms the Selmer dimensions independently of the ratio machinery (though it still uses the
   tabulated rank in the excess formula).
4. The `ellsaturation` check added here is, strictly, corroborating for the *rank*: the lower bound
   is already witnessed by ellrank's own independent points, and non-saturated (but independent)
   generators would not break it. Its value is confirming the generator data quality and matching
   the memo-27 lattice discipline.

**Bottom line.** On the audited subset the rank inputs are pinned and the excess-0 ⇒ Š[3]=0
implication is sound; no hidden Ш[3] is absorbed by a rank error there. For the unaudited
remainder the conclusion is conditional on the two-implementation 2-descent agreement, which this
audit corroborates but cannot extend to them; the analytic-Š and direct-Selmer cross-checks make a
rank-overestimate artifact unlikely, but the shared-method limitation is stated, not eliminated.
**BSD remains OPEN; nothing here proves Š finite or #Š = 1 for any curve.**

## 7. Outputs

- `evidence/sha3_input_sensitivity_2026-12-27/` — `DESIGN.md`, `sample_design.json`,
  `analysis_all.json` (per-curve parsed results), `runs/` (294 gp scripts + logs: 16 rank-3,
  100 rank-2, 30 p-3, plus the 201042o1 basis-resolution log), `driver.py`, `analyze.py`,
  `grouplaw.py`, `SHA256SUMS` (300 files, verified).
- Scratch: `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/t1_sensitivity/`.
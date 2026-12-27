# BSD Multiverse Failure-Mode Audit Tests (2026-12-27)

Date: 2026-12-27
Status: DRAFT — not executed, no claims made.
Track: V (bounded verification) + T (theory ledger).
Purpose: Identify the single load-bearing assumption in the current pipeline whose
private falsification would force a *code or stopping-rule change*, not just prose.
Each test is bounded, mechanical, and additive (no edits to existing evidence/grid/
status/receipt files).

## The five load-bearing assumptions

| # | Assumption | Where it lives | If falsified, what changes |
|---|---|---|---|
| A | PARI ellrank correctly computes rank=3 for all four cycle-1 curves | `bsd_obligation_grid.json`, `curve(-16,1).rank` etc. | Re-type `rank` cells COMPUTED/CONDITIONAL; re-run `#Sha_pred`; stop cycle-1 grid integration |
| B | Cassels' formula correctly applied to 3,625 family curves (excess=0 everywhere) | `sha3_family_2026-12-27/results.jsonl`, all excess=0 | Re-type affected stratum cells COMPUTED/CONDITIONAL; narrow family claim to verified subset |
| C | E5 local image completeness at p=3 (hand-argued lemma) | `bsd_obligation_grid.json`, `curveE5.sha_3` | Re-type `curveE5.sha_3` from CONDITIONAL to UNMODELED; stop E5 Sha[3]=0 claims |
| D | "No Sha[3] witness below N=500,000" is structural, not density artifact | `sha3_family_2026-12-27/FAMILY_RESULT.md` | Re-type family result as "verified below 500,000 only"; stop extrapolation |
| E | No public document implies Sha finiteness or #Sha=1 at rank ≥ 2 | All `specs/*.md`, evidence markdown | Stop publication; add explicit "mod-3 vanishing only; Sha finiteness OPEN" caveat |

---

## Test A: PARI rank cross-check — COMPLETED (VERIFIED)

**Result:** `ellanalyticrank` (L-value computation, different algorithm from `ellrank`'s
2-descent) confirms analytic rank = 3 for all four curves, root number = -1:

| Curve | ellrank (algebraic) | ellanalyticrank (analytic) | ellrootno |
|---|---|---|---|
| N=65428 | 3 | 3 | -1 |
| N=66848 | 3 | 3 | -1 |
| N=88024 | 3 | 3 | -1 |
| N=274784 | 3 | 3 | -1 |

**Artifact:** `research/ops/outbox/rank_crosscheck.gp`
**Verdict:** Assumption A holds. No code change needed.

---

## Test B: Q4 Weiss–Zou sieve (Sha[3] witness search above 500,000)

**Load-bearing assumption (D):** "No Sha[3] ≠ 0 witness below N=500,000" is structural.

**Constraint:** No internet access — LMFDB API unreachable. Must generate Weiss–Zou
family curves locally with PARI.

**Mechanical procedure:**
1. Generate Weiss–Zou family curves E_{A,B}: y² + Axy + By = x³ with rational 3-torsion
2. Compute conductor for each candidate; filter conductor in [500,000, 10,000,000]
3. For candidates passing filter, run `ellrank` to check rank = 2
4. For rank-2 candidates, run `sha3_isogeny_descent.py` unchanged
5. Record: label, model, T, rank, Sha_an, local data at 3, dim Sel_φ, dim Sel_φ̂,
   dim Sel_3, excess, provenance block (direct_script_sha256, ratio_script_sha256,
   pari_version, certificate_gap_bytes)
6. Stop early if excess > 0 (Sha[3] ≠ 0 witness found)

**Bounding:** Top 100 rank-2 candidates by conductor, each descent ≤ 5 min, total ≤ 500 min.

**Stopping-rule consequence if falsified:** If a witness is found with
`dim Sel_3 > rank + dim E(Q)[3]`, stop claiming Sha[3]=0 is structural at rank 2.
Re-type family result as "verified below 500,000 only; open above."

**Output (additive only):** `evidence/q4_weiss_zou_sieve.jsonl` + run log.

**Status:** Pending — needs local curve generation script.

---

## Test C: Local-data audit at p=3 (Cassels' formula on 3,625 curves)

**Load-bearing assumption (B):** Local data at p=3 (Kodaira type, Tamagawa, phi'(0)_N)
is correct for all 3,625 curves verified only via Cassels' ratio.

**Status:** Substantially covered. The descent script
`tooling/sha3_isogeny_descent.py` (lines 156-157) computes local data at p=3 using
PARI's `elllocalred(E,3)` directly. The Sage p3_check
`evidence/sha3_family_2026-12-27/p3_check/p3_check.sage` independently recomputed
c3E, c3Ep, v3_phi0, kodE, kodEp for all 3,827 curves with **0 mismatches** against PARI.
`p3_comparison.json` confirms: n_dim_mismatch=0, n_tamagawa_mismatch=0,
n_scaling_mismatch=0.

**Remaining gap:** Verify the descent code *uses* these local values correctly in the
Cassels ratio computation (line 21-22 of the spec). Requires tracing
`cassels_ratio_exp` computation in `sha3_isogeny_descent.py`.

**Stopping-rule consequence if falsified:** If any local datum mismatches or is misused,
stop claiming `excess=0` for that stratum. Re-type affected cells COMPUTED/CONDITIONAL.

**Status:** Partially complete — p3_check passed; code-trace pending.

---

## Test D: E5 local completeness at p=3 (proof=1 PARI run)

**Load-bearing assumption (C):** E5's local image completeness lemma at p=3 is correct
(hand-argued, not machine-verified).

**Mechanical procedure:**
1. Write a PARI script in `research/ops/outbox/` that:
   - Sets `default(proof, 1)` (disables GRH shortcuts)
   - Runs `bnfcertify(bnfinit(...))` for the cubic étale algebra (unconditional class group)
   - Reproduces local image dimensions at p=2, 3, 7, 19 for E5
   - Verifies dim Sel^{φ̂} = 1, dim Sel^φ = 2
2. Cross-check against `evidence/sha3_e5_selmer.json` (digest `38b6cfe0…`)
3. **Do not modify** `sel_phi_direct.py` — write a standalone verification script

**Bounding:** One curve (E5, N=1862), ~30 min wall time.

**Stopping-rule consequence if falsified:** If direct Selmer ≠ stored Selmer on E5,
re-type `curveE5.sha_3` from CONDITIONAL to UNMODELED. Stop E5 Sha[3]=0 claims.

**Output (additive only):** `evidence/sha3_e5_selmer_proof1_audit.json` + run log.

**Status:** Ready to execute.

---

## Test E: Public-document overclaim audit

**Load-bearing assumption (E):** No public document implies Sha finiteness or #Sha=1
at rank ≥ 2.

**Mechanical procedure:**
1. Grep all `.md` files in `specs/` and evidence for "Sha", "#Sha", "finite", "proved"
   at rank ≥ 2
2. Flag any statement implying Sha[3^∞]=0 or #Sha=1
3. Replace with explicit "mod-3 vanishing only; Sha finiteness OPEN" wording

**Bounding:** Read-only grep; ~15 min.

**Stopping-rule consequence if falsified:** Stop publication. Add explicit caveat.

**Status:** Ready to execute.

---

## Execution priority

| Priority | Test | Time | Impact if falsified |
|---|---|---|---|
| 1 | D (E5 proof=1) | ~30 min | E5 Sha[3]=0 collapses |
| 2 | C code-trace (descent uses local data correctly) | ~30 min | Stratum cells re-typed |
| 3 | E (overclaim audit) | ~15 min | Publication stop |
| 4 | B (Q4 sieve, local curve generation) | ~500 min | Family result narrows to <500K |

**Recommended next step:** Execute Test D (E5 proof=1) — bounded, high-impact,
no internet needed.

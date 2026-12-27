# Spec: BSD receipt — the (−11,6) before/after counterexample

## Purpose

Turn the u = 2 non-minimal-model defect found by the radius sweep into the two artifacts
requested: (1) a one-command reproducible counterexample for labs and reviewers, (2) a
public one-page before/after receipt for distribution. The defect is the raw material; the
artifact is a receipt about the instrument, never about the BSD conjecture.

## Status

Spec written, awaiting approval. Nothing below is built until the spec is approved.

## Deliverables

1. `research/cqrf/problems/millennium/tooling/receipt_repro.py`
   Single command: `python3.14 research/cqrf/problems/millennium/tooling/receipt_repro.py`
   - GP block A (survey path): `build_gp_script([(−11,6), (13,14), (−1,0), (0,1)])` through
     the survey's own `run_gp` → `real_period` → `leading_coefficient`, so the "before"
     number is produced by the same code the R=14/R=20 surveys ran.
   - GP block B (witness): for the same four curves, `ellglobalred` → N, `Str(v)`, and
     `ellbsd` at `default(realprecision, 80)`.
   - Prints one line per curve: N, v (hence u), Δ (exact integer), rank, torsion, c, L,
     ellbsd, Ω (Arb enclosure via `_fmt`), before-quotient + enclosure, after-quotient
     (= before / u), L/ellbsd.
   - Checks; non-zero exit on any failure. Each check declares its discriminating
     power (`degenerate` flag, after `core/nulls.py` — a check that would pass even
     with the defect present is labeled regression-only rather than sold as detection):
     - C1 anchors (regression-only, `degenerate: true` for detection): u = 1 and
       v = [1,0,0,0]; before = after; before is the rational square 1/1;
       `period_validation()` passes for both anchors. These would pass with the defect
       present; they pin the convention, they do not detect.
     - C2 defects (discriminating, `degenerate: false`): u = 2; |Δ| = 4096·N exactly;
       `abs(before − 2) <= 1e-45`; `sha_is_rational_square` is False. Power: distance
       from 2 to the nearest rational square is O(1) — a collapsed check cannot hide it.
     - C3 mechanism (discriminating): `abs(u·Ω_ours − ellbsd·tors²/c) <= 1e-45 ·
       (u·Ω_ours)` — PARI's implied minimal-model period equals u times our
       given-model period. This is the check that demonstrates PARI normalizes to the
       minimal model; it assumes no conjecture (ellbsd is Ω_min·∏c_p/t² by PARI's own
       definition — #Sha cancels). Cross-tool: Arb period vs PARI ellbsd.
     - C4 correction (discriminating): `abs(after − 1) <= 1e-45`;
       `abs(L/ellbsd − 1) <= 1e-50` (rank 0: L/ellbsd is #Sha under BSD; values are
       80-digit GP output parsed at PREC = 192 ≈ 58 digits, so 1e-50 sits ~8 orders
       above the parse floor).
   - Refusal at emission (after `agent/epistemic.py` R1–R4 and `tests/test_warrant.py`):
     the repro writes `evidence/receipt_u2.md` **only when every check passes** — a
     failed run leaves no artifact, it exits non-zero with the failing check named.
     Before writing, the receipt body is scanned against `FORBIDDEN_CLAIMS`
     (after `core/guardrails.py` — enforced, not documentary): a hit raises instead of
     being softened. Forbidden strings: "proves BSD", "proves #Sha", "independent
     confirmation", "passes at 1e-", "test passes".
   - Claims are graded on emission using `proof_ledger.GRADES` (the tuple at
     `tools/proof_ledger.py:32` — grades are imported, never invented) and the output
     carries a `NOT_CHECKED` list (positive residual dependencies, after
     `proof_ledger.py:103`): what is not checked, and cannot be here, with the why.
   - Inputs header (after `tools/release_receipt.py`): git commit, PARI/GP version,
     python-flint version, python version, digest of the repro's own stdout. An absent
     input is recorded, not failed.
   - Prints `ALL CHECKS PASS` or fails.

2. `research/cqrf/problems/millennium/evidence/receipt_u2.md`
   One page. Sections: header (what this is / is not, tool versions, inputs header:
   commit / toolchain / repro-output digest), BEFORE, WITNESS, MECHANISM, AFTER,
   CLAIM GRADES (table: every claim above graded with a value from
   `proof_ledger.GRADES`), NOT_CHECKED (the positive residual list), REPRODUCE (the
   one command), SCOPE (what it does not claim).
   `doesNotEstablish` is a first-class field of the receipt body (after
   `tests/test_lk_hadith.py:99`), and the repro's emission check asserts it is
   non-empty and names the shared dependency: the two routes agree — this does
   **not** establish independence, because both consume PARI's L-value, Tamagawa
   product, torsion and rank; only the period is cross-tool (Arb vs PARI).
   Every number in it appears in `receipt_repro.py` output; no hand-typed digits
   (figure-as-fact, after `core/facts.py`: a dual-path mismatch is an error, not a
   footnote — the acceptance test recomputes each figure from the repro output and
   fails on drift).
   Status labels per curve: `STAMPED` (u = 1) / `PLATED (u = 2, quarantined with exact v)`.

3. `research/cqrf/problems/millennium/tooling/registry.py`
   Append `receipt_repro.py` to the BSD scope string. Safe: `test_registry_covers_seven_
   problems` asserts only `TOOLING` keys and `TOOLING[..]["tool"]`, not the scope text.

## Measured facts this spec rests on (verified this session)

| curve | N | v (PARI) | u | Δ | rank/tors/c | Ω_ours (Arb, via `_fmt`) |
|---|---|---|---|---|---|---|
| (−11,6) defect | 17 | [2,−1,1,4] | 2 | 69632 = 4096·17 | 0/4/1 | 3.0941595071022403464191580099458874358609181419181 ± 5.51e-50 |
| (13,14) defect | 55 | [2,−1,1,0] | 2 | −225280 = −4096·55 | 0/2/1 | 2.05733971235637816973348805005830338478414792834688 ± 3.60e-51 |
| (−1,0) anchor | 32 | [1,0,0,0] | 1 | — | 0/4/2 | 5.2441151085842396209296791797822388273655099028632 ± 5.71e-50 |
| (0,1) anchor | 36 | [1,0,0,0] | 1 | — | 0/6/6 | 4.2065463159763627835250572371508824063890666162720 ± 5.04e-50 |

- L and ellbsd (80-digit GP): (−11,6) both equal
  0.38676993838778004330239475124323592948261476773976842013372072279263308862662892;
  (13,14) both equal
  1.0286698561781890848667440250291516923920739641734411087239030516450536529151566.
- PARI `ellbsd(E)` returns c in `L^(r)(E,1)/r! = c·R·S` (GP documentation), so at rank 0
  `L/ellbsd = #Sha` numerically; it equals 1 to all 80 printed digits on both defects.
- Before-quotient is 2 on both defects via the survey's own path; ball ≈ 4e-50 and
  7e-51 (exact strings come from the repro run at build time).
- Display caveat: `str(arb)` at python-flint's 53-bit default renders a 1e-57 ball as
  `[+/- 3.4e-15]`; evidence strings must go through `_fmt` (PREC = 192). The receipt
  quotes `_fmt` output only.

## Claims allowed in the receipt

1. "The value 2 cannot be #Sha(E/Q)" — unconditional case split: if Sha is finite,
   Cassels' theorem forces a perfect square and 2 is not one; if Sha is infinite, a
   report of 2 is wrong either way. No conjecture is needed for the detector.
2. "The stored model is non-minimal at 2" — PARI's `ellglobalred` witness: v = [2,−1,1,4],
   Δ = 4096·N. `short_model_is_minimal` tests only pure scalings (u⁴ | a, u⁶ | b); 16 ∤ −11,
   so the filter cannot see this model — a subgroup test standing in for a full
   change-of-variables test.
3. "The mechanism is a unit scaling" — under the change of variables to the minimal model
   `dx/(2y)` picks up 1/u, so Ω_stored = Ω_min/u and the quotient (which divides by Ω)
   returns u·Sha_true = 2·1 = 2. Confirmed by C3/C4 at ~50 digits against PARI's values.
4. "After dividing by u the quotient is 1" — numerical, ball ≤ 1e-49; two routes
   agree (our Arb period × u, and PARI's ellbsd against the L-value). The receipt
   states in `doesNotEstablish` that agreement is not independence: both routes
   consume PARI's L-value, Tamagawa product, torsion and rank — only the period is
   cross-tool (Arb vs PARI).

## Claim grades (vocabulary imported from `tools/proof_ledger.py: GRADES`)

| claim | grade | evidence |
|---|---|---|
| "2 cannot be #Sha(E/Q)" | `cited` | Cassels (finite Sha ⟹ perfect square); literature, not re-proved here |
| "the stored model is non-minimal at 2: v = [2,−1,1,4], Δ = 4096·N" | `machine_bounded` | PARI `ellglobalred` on four named curves — bounded, not general |
| "dx/(2y) picks up 1/u under the model change" | `hand_proof` | two-line algebra; never machine-checked |
| "before = 2, after = 1 ± ball" | `measured` | repro run, Arb enclosures, quoted via `_fmt` |
| "the two routes agree" | `measured` | numerical agreement at stated balls; not independence |
| BSD itself | `assumption` | status OPEN; never claimed by this receipt |

`NOT_CHECKED` (printed by the repro and published in the receipt):
- #Sha itself is never computed — the quotient is a prediction under the conjecture.
- The L-value is PARI in both routes; no independent L implementation ran here
  (axis blocked: no second toolchain installed).
- Tamagawa product, torsion order and rank are PARI single-source.
- General u > 2 models (u = 3 needs |a| ≥ 81, outside every surveyed radius).
- Any statement about the truth of BSD.

## Claims forbidden

- Anything about the truth of BSD; status stays OPEN. This is evidence about the instrument.
- "Proves #Sha = 1": the route is numerical; phrase as "PARI's numerical assembly gives 1;
  Cassels forces a square".
- "Passes at 1e-45" or any tolerance claim not measured — quote the measured ball widths
  and residuals instead.
- No R=14/R=20 survey totals (those runs are not merged into `bsd_evidence.json`; a
  separate decision).
- No rank-1 or index-3 composition case ((−16,16) stays out): rank 0 only, one defect
  per curve, so the counterexample has exactly one moving part.

## Acceptance

1. `python3.14 research/cqrf/problems/millennium/tooling/receipt_repro.py` → exit 0 and
   `ALL CHECKS PASS`.
2. Every digit printed in `evidence/receipt_u2.md` appears in that run's output;
   the test recomputes each figure and fails on drift (figure-as-fact dual path).
3. Emission checks: with a check forced to fail, no `receipt_u2.md` is written
   (refusal at emission); the written body contains zero `FORBIDDEN_CLAIMS` hits;
   every grade in CLAIM GRADES is a member of `proof_ledger.GRADES`; `NOT_CHECKED`
   and `doesNotEstablish` are non-empty and `doesNotEstablish` names the shared
   PARI dependency; C1 is flagged `degenerate: regression-only`, C2–C4
   `degenerate: false`.
4. Gates re-run on the current tree: `millennium.py --write` then `--check`, the ledger
   check, and `pytest research/cqrf/tests/test_millennium_tooling.py
   research/cqrf/tests/test_millennium_specs.py` → 22 passed.
5. Nothing staged beyond the files named here; nothing committed; nothing pushed.

## Out of scope (pending separate decisions)

- Family fix for the surveys: exclude u > 1 (a) or correct by u (b).
- Merging the radius-14/20 leading-coefficient results and the radius-20 rank survey
  into evidence/spec.
- The four extension axes (Sha > 1 curves, rank-1 derivative path, specific family,
  independent L-value computation).
- Stale PNP/HODGE registry entries.

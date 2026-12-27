# H1 independent review (read-only)

Scope: H1 runs A (primary, `h1/`) and B (fixed-M, `h1_fixedM/`) for curves 0-3, plus `h1/curve3_N274784/DEVIATION_NOTE.md`. No builder was rerun. Scratch recomputation: `/private/tmp/claude-501/-Users-mac-Desktop-QuranFrontier/3b6af33c-a1a7-4251-838b-897d9eb67ec6/scratchpad/mrule.py`.

## Verdict: REJECT the curve-3 deviation as written. Curves 0-2 ACCEPT WITH CONDITIONS (receipt hygiene).

## Root cause (blocks the deviation)

The curve-3 script computes the bound on |1/Gamma| as `acb(1) / acb(...).gamma()` (line 120). Curves 0-2 use `acb(...).rgamma()` on the same box, cells (0.02) and precision. Both are rigorous, but they give different values for the same function, which does not depend on N:

- Gamma-division (curve 3): U = 223.4786. The receipt's own diagnostic says it is about 100x loose.
- rgamma (curves 0-2 receipts): U = 2.067751. Consistent with the sampled max of about 2.

The deviation note says the rigorous enclosure "makes m_G stricter". That is true only of the Gamma-division variant.

Recomputed in scratchpad (Decimal, 120 digits):
- U = 223.48: M_rule = 15467; T/m_G(15467) = 9.9597e-73; T/m_G(15106) = 7.5415e-71. Matches the note.
- U = 2.0678: M_rule = 15076; T/m_G(15106) = 6.978e-73, below 1e-72. The G4 value M = 15106 passes the tail target with the consistently computed bound. No deviation is needed.

Condition for ACCEPT: re-run curve 3 with the rgamma cover used for curves 0-2, keep the rule unchanged, and record that run. I did not run this.

## Checks

1. Receipts, ball, overlap, PARI, exit code
- Receipts exist for all 8 runs: PASS.
- Ball excludes zero, all 8: PASS.
- Ball overlaps the G4 ball (read from `g4/receipt_curveN.json`), all 8: PASS. The flag is stored under three different keys (`overlap_with_g4`, `overlap_with_g4_ball`, `overlap_with_G4_ball`), and some receipts lack one.
- PARI `lfun(L,1,3)` inside ball, all 8: PASS (`pari_cross_check.ball_contains_pari`).
- Exit codes: FAIL as evidence. There are no logs for A (primary) runs. B logs contain no `EXIT=` line, so the 0 values were set afterwards or are script return values. Curve 3 primary says "PATCHED_AFTER_RUN".
- Fields cited but not stored: curve 3 primary has no top-level `M` (it is in `parameters_fixed_before_run.M`). Curve 0 primary has no `outcome` field. Curve 2 primary reads `H1_CONFIRMED`, not a gate label. Fixed curve 2 has `raw_outcome_before_tail_gate: H1_CONFIRMED`.

2. M rule recomputed for curve 3: PASS. Reproduced with U = 223.48 (15467, 9.9597e-73, 7.5415e-71). Also reproduced the curves 0-2 primary M values (7300, 7379, 8481) and their fixed-M tails (6.9674e-73, 6.9352e-73, 6.8519e-73) exactly.

3. Gamma enclosure
- Cover: K = 95, centres from 0.05 and -0.95 at step 0.02. This tiles exactly [0.05,1.95] x [-0.95,0.95], which contains the closed disk |z-1| <= 0.95: PASS.
- Enclosure arithmetic is Arb; floats appear only in K and in sanity checks (not enclosures). 0.99 factor removed: PASS.
- m_G is a valid worst-case lower bound on |G| over the disk. On sigma in [0.05,1.95], N^{sigma/2} >= N^{0.025} and (2pi)^{-sigma} >= (2pi)^{-1.95}: PASS.
- Tightness: FAIL for the curve-3 Gamma-division variant (about 100x loose), see Root cause.

4. Tail formula
- Code uses T(M) = (8/c) e^{-c(M+1)}/(1-e^{-c}) and divides by m_G. The rule is `while not (T_lam(M)/m_G).upper() < target`, so it uses the worst-case m_G: PASS.
- The H2 note's node-by-node |G(z_j)| argument enters only the ball, not the M rule. Its m_G figures (for example 0.01237 for curve 0) are the G4 float values, not H1's.

5. Hashes
- `h1/curve3_N274784/h1_params.json` = 941145f0... : PASS.
- `h1_fixedM/curve3_N274784/h1_params_fixedM.json` = 093a5466... : PASS.
- Curve-3 primary script = 8ae10bef... : PASS.
- Note errors: it says the receipt "does not contain M"; the receipt does (`parameters_fixed_before_run.M`). The note's statement that the exit code came from "the task wrapper" is accurate, but no log captured it.

6. Does the result set support recording curve 3 under the deviation? NO. Blockers:
- The 15467 value comes from a looser Gamma-division bound. The same quantity has a tighter rigorous bound in the other receipts, and that bound passes at 15106.
- The M-selection log was overwritten, so "rule before ball run" cannot be shown.
- Exit codes are not captured from any log.
- The note misstates the M field.

Curves 0-2 (primary and fixed-M) support certified nonvanishing under the H1 bound, subject to the receipt-hygiene fixes: captured exit codes, one outcome field, and a single overlap key.

This review does not claim BSD is proved. It covers only the certified nonvanishing enclosures and the checks above.

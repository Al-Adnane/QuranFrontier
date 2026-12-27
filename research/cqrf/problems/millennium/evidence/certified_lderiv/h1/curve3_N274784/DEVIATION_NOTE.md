> **SUPERSEDED (2026-12-27).** The reviewer (h1_review/REVIEW.md) found that the primary curve-3 run used acb(1)/gamma, which is about 100x looser than the acb.rgamma bound used for curves 0-2. The rgamma rerun (h1_rgamma/curve3_N274784/) keeps the same M rule and gives M = 15076, tail 9.9974e-73 < 1e-72, outcome H1_PASS, exit 0 (log). No deviation from G4's M is needed. This note is kept as a record of the superseded run and is not the certification basis.

# H1 curve 3 (y^2 = x^3 + 19x + 16, N = 274784): documented deviation from G4's M

Date: 2026-12-27. Status: SUPERSEDED. The deviation is withdrawn: the rgamma rerun (h1_rgamma/curve3_N274784/, CAPTURE_NOTE.md present) gives M = 15076 under the unchanged rule and passes. H1 reviewer (h1_review3/REVIEW3.md) reviewed the captured runs.

## Two M values
- **G4 cross-check value, M = 15106.** Run under the fixed-M rule (folder h1_fixedM/curve3_N274784/, outcome H1_FAIL). Tail bound T_L/m_G = 7.541e-71 against the 1e-72 target. Fails. The ball still excludes zero and overlaps the G4 ball.
- **Rule-derived value, M = 15467.** Run under the precommitted rule (folder h1/curve3_N274784/, outcome H1_PASS). Tail bound 9.9597e-73 < 1e-72. Passes.

## Precommitted rule
The parameter file h1/curve3_N274784/h1_params.json records `"M_rule": "unchanged from G4: smallest M with T_Lambda(M)/m_G < 10^-72"` and `"selection_locked_before_run": true`. Its sha256 is 941145f01190c352bdd2d5080c6006e1b926707ff9c235e24647aab46e3d4918.

The fixed-M file h1_fixedM/curve3_N274784/h1_params_fixedM.json records `"M_rule_status": "not applied"`. Its sha256 is 093a546638a105dec33b0840ba4f4884bf2662657d0fad9f568ded93ba737c7c.

## Independent recomputation (2026-12-27)
Using the script's own formula, T_Lambda(M) = (8/c) e^{-c(M+1)} / (1 - e^{-c}) with c = 2π/√N, and m_G = (1/U) · N^{0.025} · (2π)^{-1.95} with U = 223.478578… from the H1 receipt (gamma_lower_bound_on_box = 0.0044747…):
- m_G = 1.6994 × 10⁻⁴
- smallest M with T/m_G < 10⁻⁷²: **15467**, with T/m_G = 9.9597 × 10⁻⁷³
- M = 15106 gives T/m_G = 7.5415 × 10⁻⁷¹

These match the receipts. The earlier mismatch came from omitting the N^{0.025}(2π)^{-1.95} factor in m_G; the script includes it.

## Documentation gaps
- The H1 curve 3 folder h1/curve3_N274784/ has no run log. The log was overwritten by a concurrent run. The derived M = 15467 is therefore confirmed by recomputation, not by the log.
- The receipt h1/curve3_N274784/receipt.json does not contain M as a field. Its exit code, 0, came from the task wrapper, not a captured log.
- Earlier quotes of 6.85e-73 were for curve 88024, not curve 3. Curve 3's rule-derived tail is 9.96e-73.

## Scope
This is a documented deviation from G4's M, under the precommitted rule. It is not a change of method. Options (b) (finer cells near the pole) and (c) (a uniform tail bound from the pasted proposal) are deferred and are not part of this certification.

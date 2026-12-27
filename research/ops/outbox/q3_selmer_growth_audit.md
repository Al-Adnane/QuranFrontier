# Q3: Model-consistent Selmer growth — Audit

**Verdict: EVIDENCE** (not theorem, not sweep done) — empirical t-drift observed on existing 3,827 curves; no F-III.1 sweep run; normalization mismatch flagged.

## Normalization mismatch (CRITICAL)

The 3-isogeny descent scripts run:
- **Tate model**: E_T : y² + A₁xy + A₃y = x³ (from sha3_isogeny_descent.py line 7)
- with T moved to (0,0) via `ellchangecurve` followed by `ellchangecurve` scaling

The Weiss–Zou E_{A,B} normal form: y² + Axy + By = x³ — DIFFERENT parameterization.
- WZ assumes good reduction at 3; our family has additive-at-3 strata
- WZ assumes 27∤B if 3|A; our model is minimal Tate form
- **These are NOT the same family** — the scripts do not use the WZ normal form

This flag means the F-III.1 sweep (if run) would need to either use the Tate model or convert to WZ form. The current 3,827-curve dataset is NOT a WZ-family dataset.

## t distribution (from 3,827 curves)

| t | n | all excess=0 | root_number |
|---|---|---|---|
| -2 | 981 | YES | all +1 |
| 0 | 1980 | YES | all +1 |
| 1 | 12 | YES | all -1 |
| 2 | 817 | YES | all +1 |
| 3 | 4 | YES | all -1 |
| 4 | 33 | YES | all +1 |

**t-drift:** avg|t| decreases from 1.389 (N<10⁴) to 0.980 (N≥10⁵); avg t: +1.167→−0.127
**Excess:** 0 for all 3,827 curves — no growth observed

## Root-number skew by t stratum

| t | w=+1 | w=−1 | Skew |
|---|---|---|---|
| -2 | 981 | 0 | Extreme |
| 0 | 1980 | 0 | Extreme |
| 1 | 0 | 12 | Extreme |
| 2 | 817 | 0 | Extreme |
| 3 | 0 | 4 | Extreme |
| 4 | 33 | 0 | Extreme |

Every t stratum has a single root number — the parity check passes but provides NO discriminating power within strata. This is consistent with rank=2 (w=+1) and rank=3 (w=−1) stratification, not with t distinguishing root-number distributions.

## F-III.1 sweep

**NOT RUN** — no F-III.1 sweep exists in the repo (no file, directory, or spec matches F-III.1 / stratum_sweep).

## Verdict

Empirical stability on existing data is EVIDENCE. dim Sel_3 does not drift in the tested range (excess=0 everywhere), but:
- The normalization mismatch (Tate vs E_{A,B}) means the data does NOT test the WZ model directly
- Root-number skew is degenerate (single root number per stratum)
- The WZ prediction that t-drift forces Sha growth has NOT been tested — no higher-conductor sweep
- No F-III.1 sweep exists. EVIDENCE only, not a theorem.
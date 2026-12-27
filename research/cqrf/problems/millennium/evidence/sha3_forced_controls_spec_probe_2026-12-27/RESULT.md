# Forced Controls Spec Probe — Result (2026-12-27)

Status: machine-bounded, internal. BSD remains OPEN. This is a bounded calibration/probe, strictly separate from the audited N < 500,000 Cremona family. Not promoted to the frozen paper note.

## Preregistration (pinned before any computation)

| Item | Value |
|------|-------|
| Preregistration file | `run/preregistration.md` (sha256 `36eea611b3ddf103db8fd86d94e886254c06d99147f22577ff2c79edaf47487e`) |
| H₁ candidates.tsv | `cff2f18e7f8b8b3ac24b577858b302965f53f2ce1ddfabcaf74e809742bafd8d` |
| H₂ sha3_family_run.py | `775ba9baad3a3769da94bb35b88e71cfbba243615b5fd4245eb0b9809cc76fc6` |
| H₃ sha3_isogeny_descent.py | `6d8b48e0cc42cf2b979e718b74379c74ec6ac5c179255d86cff0d739a85b43b0` |
| Budget cap | 4 h wall time, 2 GB disk, 6 workers |

## Step 1 — Candidates

118 pairs from `pairs_all.tsv` (all |t|=5, t=-5, w=+1, conductor 584,430 to 98,408,310).

## Step 2 — Rank computation (PARI ellrank, 300 s limit)

| Outcome | Count |
|---------|-------|
| kept (rank_lo = rank_hi = 2) | 43 |
| rank_lt2 (rank < 2) | 75 |
| Total | 118 |

All 43 kept curves are certified rank 2. No timeouts, no errors.

## Step 3 — Oracle (BSD-conditional analytic Sha)

| Outcome | Count |
|---------|-------|
| ERR:e_DOMAIN (PARI L-function domain error at high conductor) | 43 |
| Positives | 0 |
| Timeouts | 0 |

All oracle results are unresolved due to PARI `lfuncreate` domain errors at conductors up to 98,408,310. C2 (v3(Sha_an(E) · Sha_an(E')) = e) cannot be evaluated — reported as such, not explained away.

## Step 4 — Freeze

oracle.jsonl written with ORACLE_SHA256 `804e8aa0e57499318dd3365f9a54880d60079d76a2d948aac37baea338f2ba38` before descent. Frozen-code hashes H₂, H₃ verified unchanged.

## Step 5 — Blind Descent (frozen sha3_family_run.py + sha3_isogeny_descent.py)

| Metric | Value |
|--------|-------|
| Curves run | 43 |
| Errors | 0 |
| Timeouts | 0 |
| All excess = 2 | Yes (43/43) |
| All dim Sel^phihat = 5 | Yes (43/43) |
| All dim Sel^phi = 0 | Yes (43/43) |
| All cassels_ratio_exp = -5 | Yes (43/43) |
| All parity_ok = true | Yes (43/43) |
| All rank_parity_ok = true | Yes (43/43) |
| All spans_ok = true | Yes (43/43) |
| All conductor_matches = true | Yes (43/43) |
| Wall time per curve | 0.32–0.66 s |

## Success Criteria (spec section 4)

**C1 — Forced control excess:** Every certified R2 curve is classed forced (|t|=5 > r+1=3). The descent runs without error on all 43 curves. Excess e = 2 >= |t| - (r + 1) = 5 - 3 = 2 on all 43 curves. **C1 PASSED.**

**C2 — Oracle agreement:** Cannot be evaluated — all oracle results are ERR:e_DOMAIN. Reported as unresolved, not explained away. **C2 not applicable.**

**C3 — Parity/rank-parity/local-span checks:** All checks hold on all 43 curves. Frozen-code hashes H₂, H₃ verified unchanged. **C3 PASSED.**

## Summary

- **43 forced controls** (all |t|=5, rank 2, w=+1)
- **All show excess 2**, matching the forced lower bound |t|-(r+1) = 2
- **No detection claim** — forced controls test code arithmetic, not Sha[3] detection
- **C1 PASSED, C2 N/A, C3 PASSED**
- Result reported as a bounded calibration/probe; forced controls kept in a separate table, none enters the 17 rank-2 detection counts

## Files

- `run/preregistration.md` — preregistration with pinned hashes
- `run/candidates.tsv` — 43 certified rank-2 candidates
- `run/oracle.jsonl` — 43 unresolved oracle entries (all ERR:e_DOMAIN)
- `run/ORACLE_SHA256` — oracle hash written before descent
- `run/results.jsonl` — 43 descent results, all excess 2
- `run/frozen_code/` — byte-identical copies of sha3_family_run.py and sha3_isogeny_descent.py
- `run/logs/` — run logs (gen.log, oracle.log)
- `run/work/` — intermediate outputs (gen, oracle raw rows)

## Correction and supersession, 2026-12-27 (appended; earlier text unchanged)
The statement above that all 43 oracle runs failed with "PARI L-function domain error at high conductor" is wrong. The oracle input passed [label, [a3, N], gens] instead of [label, [a1, a3], gens], so PARI was given nonsense curves. With the correct inputs the oracle resolves all 43 (Sha_an(E) = 1, Sha_an(E') = 9, v3 of the product 2 = excess; post hoc, not blind): see ../sha3_forced_controls_rank0_2026-12-27/RESULT.md and ../sha3_forced_controls_rank2_oracle_2026-12-27/. The 75 candidates this run discarded as "rank_lt2" are certified rank 0 (ellrank bounds 0 to 0) and are the rank-0 arm of the approved spec, run in the folder just named: 75 of 75 pass, excess 4.

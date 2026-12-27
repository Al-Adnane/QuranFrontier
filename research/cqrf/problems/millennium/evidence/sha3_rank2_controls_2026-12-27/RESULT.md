# Rank-2 detection controls: preregistered oracle and blind descent (2026-12-27)

Status: internal, machine-bounded, BSD-conditional oracle. **BSD remains OPEN.**
This is an out-of-family calibration test for the 3-isogeny descent, not a new family
theorem and not a proof of BSD or finiteness of Sha. Under spec section 10 decision 7, the
paper note was **not** changed by this result; it waits for owner approval.

## Result

| item | outcome |
|---|---|
| generation box | 0 <= a1 <= 200, 1 <= a3 <= 2000, 500,000 <= N <= 10^8 |
| pairs screened | 402,000 |
| kept after w=+1 and ellrank lower >= 2 | 16,476 |
| certified rank 2, unique | 16,472 (4 excluded as [4,4] rank not certified; 0 duplicates) |
| queue | 16,472; arm T size 4,578; arm T forced (|t|>=5) 0 |
| oracle rows evaluated | 5,400 (9 batches of 600) |
| stopping rule | reached 2026-12-27 12:45:26 UTC at 10 PARI positives, 10 unforced |
| PARI positives | 10, all unforced, t = -3 (8 curves) or t = +3 (2 curves); s = v3(Sha_an(E) Sha_an(E')) = 2 |
| Sage/mwrank verification | 10/10 passed all checks; 7/10 with full mwrank proof rank 2; 2/10 (r2_73_1260, r2_29_1610) with fast mwrank 2-Selmer upper bound on E plus PARI lower=2; 1/10 (r2_124_239) with PARI ellrank lower=upper=2 because mwrank 2-descent stalled (>25 min) |
| blind candidates | 5,400 |
| blind results rows | 5,400 (every candidate has a row) |
| detection success | 10/10 oracle positives have excess 2 |
| MISS | 0 |
| false positives | 0 |
| true negatives | 5,384 |
| oracle unresolved (nonintegral, excluded) | 6; all have excess 0 |
| excess distribution | 0: 5,390; 2: 10 |
| parity / rank-parity / spans / t-matches / conductor-matches | all true on all 5,400 |
| controls excess vs s | e=2, s=2 on 10/10 |
| `all_checks_pass` / oracle classes | 10 `control_unforced`, 5,384 `negative`, 6 `unresolved_nonintegral` |

**Success criteria (spec section 5):** at least 3 unforced controls, 0 failures, 0
unexplained false positives. Observed: 10 unforced controls, 0 failures, 0 false positives.
The oracle is the BSD-conditional analytic order of Sha, as for the rank-0/1 controls.

### Control curves

- t = -3, split dim(Sel^phi, Sel^phihat) = (1,4), excess 2, s = 2:
  r2_73_1260, r2_29_1610, r2_17_1932, r2_29_462, r2_47_1155, r2_16_546, r2_38_1638, r2_11_630.
- t = +3, split (4,1), excess 2, s = 2: r2_124_239, r2_159_449.
- 8 positives have Sha_an(E') = 9 and Sha_an(E) = 1; 2 have Sha_an(E) = 9 and Sha_an(E') = 1.
- All t = +/-3 are boundary **unforced** under the preregistered rule forced = |t| > r+1 = 3.

### Oracle details and caveat

PARI oracle (BSD-conditional, `scripts/oracle_worker.gp`, realprecision 57):
minimal models, `ellrank` generators, `ellsaturation` bound 1000 on E and E',
`ellheightmatrix` regulators, `ellbsd`, `lfun(L,1,2)/2`; positive iff Sha_an(E) and
Sha_an(E') are within 1e-10 of integers, perfect squares, and 3 divides their product.
Sage/mwrank verification (`work/sage/verify.jsonl`): root number +1, saturation index 1,
regulator and L''(1) agree with PARI to <1e-20, modular symbol L(E,1)/Omega+ = 0, Sage
`an_numerical` agrees with PARI, rank 2. For 7 controls the rank check is full mwrank proof rank 2 (original full script).
For 2 controls (r2_73_1260, r2_29_1610) the fast fallback uses mwrank
`two_descent(selmer_only=True)` 2-Selmer upper bound 2 on E (E' inherits rank 2 by
isogeny invariance) plus the PARI ellrank lower=upper=2 certificate and Sage points.
For r2_124_239, mwrank's 2-descent (`two_descent(selmer_only=True)`) was still in
`rank1::getquartics` after >25 min; its record uses PARI ellrank lower=upper=2 (certified
in `work/gen/out_*.tsv` and in Sage `E.rank(algorithm='pari', proof=True)`) plus Sage
saturation, regulator, L-value, modular-symbol and Sha checks. `make_oracle_files.py`
accepts `rank_pari` only when `rank_mwrank` is null; this is recorded in the record's
`rank_mwrank_method`. See `scripts/sage_verify_fast*.sage` and `work/sage/verify_{5,6,7}.jsonl`.

## Preregistration and freeze

- `PREREGISTRATION.md` sha256 `9d4e60b4258baa3441e45afbc1273fd9016a9eb9d7ae6ed42985b8a8b26a28dd`
  (logged in `logs/preregistration_sha256.txt`).
- `candidates.tsv` 5,400 rows, sha256 `1a6575c37ebb42587ac80a8c7e88d6a111e851bba6130aab59f5832a6eaab313`.
- `oracle.jsonl` sha256 `7c1d938fb6756e4a3a446e4e56b23970c1c09eed605b1bb0649f0992bb46b7fc`;
  recorded in `ORACLE_SHA256` before the blind run starts (written 2026-12-27 13:35:57 UTC).
- Frozen descent code used by the blind run: `frozen_code/sha3_isogeny_descent.py`
  `6d8b48e0...`, `frozen_code/sha3_family_run.py` `775ba9ba...` (byte-identical to the
  stored family run; these are pre-hardening hashes; the hardened working-tree code
  reproduces the family results).
- Blind run: `python3.14 frozen_code/sha3_family_run.py candidates.tsv results.jsonl --workers 6`.
  `results.jsonl` sha256 `e6d19d0842b2c8d5265a252702e15252a6be636f493b70ca1dc5853fe4758250`.
- `comparison.json` written by `scripts/compare.py`; BSD status remains OPEN.

## Files

- `work/` — generation, queue, oracle raw rows, Sage verification records, timing.
- `oracle.jsonl`, `ORACLE_SHA256`, `candidates.tsv`, `results.jsonl`, `comparison.json`.
- `scripts/` — `gen_worker.gp`, `run_gen.py`, `run_oracle.py`, `oracle_worker.gp`,
  `sage_verify.sage`, `sage_verify_fast*.sage`, `make_oracle_files.py`, `compare.py`,
  `make_pairs.py`.
- `logs/`, `frozen_code/`, `SHA256SUMS`, `INDEX.md`.
- `direct_selmer/` — follow-up direct Selmer check on all 10 positives, side
  determination (`sha_side.jsonl`), explicit Selmer/cohomology classes
  (`sha_classes.jsonl`, `phi_side_classes.jsonl`), and `RESULT.md`. All 10 are direct
  Selmer verified with excess 2; 8 have `Sha(E')[3]` of dimension 2, 2 have `Sha(E)[3]`
  of dimension 2. Torsor equations are not yet constructed.

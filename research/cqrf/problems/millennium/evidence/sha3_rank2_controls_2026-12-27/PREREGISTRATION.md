# Pre-registration of the run plan (written before any Sha value was computed)

Spec: `specs/SHA3_RANK2_DETECTION_SPEC_2026-12-27.md` (approved by the owner 2026-12-27, section 10).
This file fixes the arms, order, stopping rule and acceptance tests. Its sha256 is recorded in
`logs/preregistration_sha256.txt` before the oracle step starts. BSD remains OPEN.

## Re-plan after the ellrank timing (spec section 4, first step)
- `logs/timing_ellrank.txt`: 21 `ellrank` calls on box curves above 500k, mean 14 ms, max 29 ms (load ~38 on 8 cores).
  Oracle probe on 7 rank-2 curves: 0.2 to 0.6 s per curve (`work/oracle_probe/`). Sage/mwrank check: 10 to 70 s per curve.
- Consequence: the whole box (402,000 pairs) goes through generation and the rank filter; the
  50,000 cap on rank-filtered curves is not binding if the kept count stays below it.

## Generation (spec 3.1)
- Box 0 <= a1 <= 200, 1 <= a3 <= 2000, model y^2 + a1 xy + a3 y = x^3, T = (0,0).
  Primitive pairs only (no prime p with p | a1 and p^3 | a3); nonsingular; 500,000 <= N <= 10^8.
- Processing order: fixed-seed shuffle (seed 20261227), `work/order.tsv`.
- Keep w(E) = +1 and `ellrank` lower bound >= 2 (timeout 300 s, logged).
- Rank certification: `ellrank` lower = upper = 2; anything else is excluded and listed (`work/excluded_rank.tsv`).
- Dedupe by isomorphism class: j-invariant plus minimal model (`work/duplicates.tsv`).
- t = sum_p v3(c_p(E')/c_p(E)) + v3(u_E') - v3(u_E), computed in generation (same formula as the descent's Cassels ratio; recomputed independently in gp).

## Arms (fixed now)
- Arm T: unique certified curves with |t| >= 3 (t is odd when w = +1), ordered by |t| descending, ties by the shuffled order.
- Arm U: fixed-seed (20261228) random permutation of all unique certified curves; the sample is the prefix reached when the run stops.
- Queue (`work/queue.tsv`): T1, U1, T2, U2, ..., skipping curves already queued.
- Label: forced if |t| > r + 1 = 3, otherwise unforced (applies in both arms).

## Oracle (spec 3.3; BSD-conditional)
- PARI (`scripts/oracle_worker.gp`, realprecision 57 digits): minimal models of E and E';
  ellrank generators mapped to E' by the isogeny; `ellsaturation` with bound 1000 on both; regulators from
  `ellheightmatrix`; `ellbsd`; L''(1)/2 from `lfun(L,1,2)/2`. Timeout 600 s per curve, logged.
- PARI-positive: Sha_an(E) and Sha_an(E') within 1e-10 of integers, both perfect squares, 3 | Sha_an(E) Sha_an(E').
- Batches of 600 curves on 6 gp workers in queue order. Stopping rule checked after every batch:
  stop when PARI-positives >= 10 with >= 3 unforced, or at the oracle deadline 2026-12-27 16:00 UTC
  (keeps the descent and the Sage checks inside the 8-hour budget), or when the queue is exhausted.
- Every PARI-positive then gets the Sage 10.9 checks (`scripts/sage_verify.sage`) for E and E':
  mwrank rank with proof = 2, regulator of mwrank's fully saturated generators equal to PARI's (rel. 1e-20),
  Sage L''(1) equal to PARI's to 20 digits, numerical modular symbol L(E,1)/Omega+ = 0 exactly, root number +1,
  Sage `an_numerical` equal to PARI's Sha_an. A positive that fails any check is "positive_unverified", not a control.
  If verified controls then fall below the stopping rule, the oracle resumes.
- L(E,1) = 0 also follows from the certified rank 2 by Kolyvagin (L(E,1) != 0 implies rank 0); recorded as the theorem-based reason, the modular symbol as the computed one.

## Blind descent (spec 3.4)
- `candidates.tsv` = every queued curve that received an oracle row (any status), runner format, no Sha field.
- `oracle.jsonl` written and hashed into `ORACLE_SHA256` before the descent starts.
- Descent: `frozen_code/sha3_family_run.py candidates.tsv results.jsonl --workers 6`, frozen copies byte-identical
  to `evidence/sha3_family_2026-12-27/INPUT_SHA256SUMS` (checked, `logs/frozen_code_check.txt`). Run once.
- `scripts/compare.py` writes `comparison.json`.

# Pre-registration, part 2 of the rank-2 detection run (written before any part-2 oracle work)

Written 2026-12-27 ~16:47 UTC. BSD remains OPEN. The oracle (analytic Sha) is BSD-conditional and
is labelled so everywhere; nothing here claims Sha finite or BSD proved.

## Authority and what changes
- Part 1 (`../sha3_rank2_controls_2026-12-27/`, files untouched) stopped by its preregistered stopping rule
  (10 PARI positives, >= 3 unforced) after 5,400 of 16,472 queue entries.
- The owner approved widening beyond that rule: "run the rank-2 queue". The part-1 stopping rule therefore
  **no longer applies** in part 2. **Every** remaining queue entry is evaluated; there is no stopping at 10
  positives. Only guards: wall-clock deadline 2026-12-27 20:30 UTC for the oracle stage, and a disk guard
  (stop and checkpoint if free space on /Users/mac < 2 GiB).
- Nothing else changes. `scripts/run_oracle_part2.py` differs from part-1 `run_oracle.py` only in the removed
  stopping rule and the added disk guard (diff reproduced in `logs/run_oracle_diff.txt`).

## Queue positions covered
- Queue positions 5,400 to 16,471 inclusive (0-indexed; lines 5,401 to 16,472 of part-1 `work/queue.tsv`),
  11,072 curves, same order. Arm composition: 1,240 queued by arm T, 9,832 by arm U. Part 1 covered positions 0 to 5,399
  (checked: the part-1 candidate labels equal the first 5,400 queue labels). Part 1 + part 2 = all 16,472.
- `work/queue.tsv` (part 2) sha256 `4d7dacc13dbb3a06ee391a4913b75423633c2df9154016ae65a8c36c690c5f59`.

## Pipeline (identical to part 1, spec `specs/SHA3_RANK2_DETECTION_SPEC_2026-12-27.md` sections 3 to 5, 10)
1. Oracle first: `oracle_worker.gp` (byte-identical copy), realprecision 57, `ellsaturation` bound 1000 on E and E',
   timeout 600 s per curve, batches of 600 on 6 gp workers, in queue order. Checkpoint to disk every batch; resumable.
   PARI-positive rule unchanged: status ok, Sha_an(E) and Sha_an(E') within 1e-10 of integers, both perfect squares,
   3 | Sha_an(E) Sha_an(E').
2. Every PARI-positive gets the part-1 Sage/mwrank verification (`sage_verify.sage`: mwrank rank with proof = 2, saturated
   generators and regulator vs PARI to 1e-20, L''(1) to 20 digits, modular symbol L(E,1)/Omega+ = 0, root number +1, Sage
   an_numerical equal to PARI). Where mwrank's full 2-descent stalls, the part-1 fallbacks are used and labelled as in part 1
   (`sage_verify_fast.sage`: 2-Selmer upper bound + PARI lower 2; `sage_verify_fast4.sage`: PARI ellrank lower=upper=2 certificate,
   `rank_mwrank` null). A positive failing any check is "positive_unverified", not a control.
3. `oracle.jsonl` (all 11,072 rows) and `ORACLE_SHA256` are written **before** the descent runs
   (`make_oracle_files.py`, byte-identical copy).
4. Blind descent: `python3.14 frozen_code/sha3_family_run.py candidates.tsv results.jsonl --workers 6` (no -I), using the byte-identical
   frozen copies, whose sha256 must equal `6d8b48e0cc42cf2b979e718b74379c74ec6ac5c179255d86cff0d739a85b43b0`
   (sha3_isogeny_descent.py) and `775ba9baad3a3769da94bb35b88e71cfbba243615b5fd4245eb0b9809cc76fc6` (sha3_family_run.py);
   stop and report if not. Working-tree `tooling/` files are never used (they were hardened afterwards).
5. `compare.py` writes `comparison.json`. A combined part 1 + part 2 table is computed by `scripts/combine_parts.py`
   (reads part-1 files read-only).

## Scoring rules (spec section 5, unchanged, not to be adjusted after seeing results)
e = excess (dim Sel^phi + dim Sel^phihat minus the isogeny-forced baseline, as reported by the frozen descent); s = v3(Sha_an(E)) + v3(Sha_an(E')).
- detection_success: verified control (s > 0) with e > 0. MISS: verified control with e = 0 (counts against the descent).
- false_positive: e > 0 with oracle negative (s = 0). true_negative: e = 0 with oracle negative.
- positive_unverified, oracle_unresolved (nonintegral, timeout, error), descent_error: reported, not counted.
- forced = |t| > 3, unforced otherwise; forced controls are listed separately and do not count toward detection success.
- Any MISS, false positive, unresolved, timeout is reported prominently.

## Hashes of part-1 inputs reused (read-only)
- part-1 `work/queue.tsv` `0172bb8dd3677ff42eaf8d76ac7354f43a52c5856f45e112b992ab46f43b8d0e`
- part-1 `candidates.tsv` `1a6575c37ebb42587ac80a8c7e88d6a111e851bba6130aab59f5832a6eaab313`
- part-1 `oracle.jsonl` `7c1d938fb6756e4a3a446e4e56b23970c1c09eed605b1bb0649f0992bb46b7fc`
- part-1 `results.jsonl` `e6d19d0842b2c8d5265a252702e15252a6be636f493b70ca1dc5853fe4758250`
- scripts (copied byte-identical into `scripts/`): oracle_worker.gp
  `46cb232b13773e10bed4ec7dedc97b8160e7aa691c2e09f3cf8610c803ccc82f`; run_oracle.py `e0f451a5c99b4eac0abf6864534edaebc740653409874864d9791a02fe6e519a`;
  sage_verify.sage `47fdef2b4c80cf51c8be635b35a11bdcd9cfe8e5ea6283b1647ef27bac78f00c`;
  sage_verify_fast.sage `9273c8a469319d11bd95dacf1c5f73f17d9c161bbc3eb92e4ffaa29119102f45`;
  sage_verify_fast4.sage `845792d6f55d6cfd2a4d1ad5c84e7b9474094e4f6fd8f9129f57e1b946a40e85`;
  make_oracle_files.py `a5518458bb3fa8d08d2290120c37362a4d08567aabca6c004998ec130d12800b`;
  compare.py `1f97e3f63198f70ff5f6bad66f80e19eb51dcd6686580de3115bfb0f03590143`;
  combine_sage.py `354c358a7f3ce98a20a8c6af3779a8ab75d0ea54844b5b46f6311def0f2bebde`.
- new in part 2: `scripts/run_oracle_part2.py` `d141d4e97f996460660216922965ee7a45c17893f795df329f14416e89709a65`.
- frozen descent code: sha3_isogeny_descent.py `6d8b48e0cc42cf2b979e718b74379c74ec6ac5c179255d86cff0d739a85b43b0`,
  sha3_family_run.py `775ba9baad3a3769da94bb35b88e71cfbba243615b5fd4245eb0b9809cc76fc6` (verified equal 2026-12-27 16:46 UTC).

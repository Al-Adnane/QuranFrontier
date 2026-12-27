# Specification and verification document: forced controls for the 3-isogeny descent (2026-12-27)

Status: SPECIFICATION ONLY, awaiting the owner's approval. No rank, analytic Sha or descent has been run for this spec; only the exponent t was computed, in a probe (section 2). BSD remains OPEN; nothing here bears on it.

## 0. Background (from project files)
- `specs/SHA3_RANK2_DETECTION_SPEC_2026-12-27.md`, S3: if |t| > r + 1 the excess is forced to be positive by the formula itself, so a forced control tests the code's arithmetic and the Tamagawa/scaling inputs, not detection. The rank-2 queue (16,472 curves) contained no forced curve (all 17 controls have |t| = 3 = r + 1). Result: `evidence/sha3_rank2_controls_part2_2026-12-27/RESULT.md`.
- The identity (`tooling/sha3_isogeny_descent.py`, docstring items 5 and 6): dim Sel^phi - dim Sel^phihat = t, with t = sum over p | N and p = 3 of v3(c_p(E')/c_p(E)) + v3(u_E') - v3(u_E); and dim Sel^phi + dim Sel^phihat = r + 1 + e, where e = dim Sha(E)[phi] + dim Sha(E')[phihat] is the excess and r is the true rank.
- Consequence: dim Sel^phi + dim Sel^phihat >= |t|, so e >= |t| - (r + 1) whenever r is bounded above. This uses an upper bound for r, so the forcing is only as good as the rank certificate.
- Parity: the root number w gives r mod 2, and in the probe w = +1 occurred only with odd t (and w = -1 only with even t), as the parity relations for isogeny Selmer groups predict (not re-derived here; the code's rank-parity check reports it per curve). At rank 2 the first forced value is therefore |t| = 5, which forces e >= 2 when e is even, as it was on every curve of the rank-2 queue.

## 1. What a forced control tests, and what it does not
Tests: (a) that the local Tamagawa numbers and scaling exponents used for t (PARI `elllocalred`, `ellglobalred`) agree with an independent computation of the analytic order of Sha, because a forced curve must have 3^e dividing Sha_an(E) * Sha_an(E') if the Birch and Swinnerton-Dyer conjecture holds; (b) that the descent returns the exact excess and not merely a positive one, with Selmer dimensions up to 5 or 6 (the code supports 729 classes).
Does not test: detection of Sha[3] where the local data do not force it. That was done in the rank-2 queue (17 controls, `evidence/sha3_rank2_controls_part2_2026-12-27/`). Forced controls are reported separately and never added to the detection counts.
A forced curve with a certified rank at most r proves, unconditionally on BSD, that dim Sha(E)[phi] + dim Sha(E')[phihat] >= |t| - (r + 1). That statement depends on the descent formula (Schaefer's lemma, Cassels' ratio) and on the rank certificate, as in the family theorem; it is not an independent verification of those inputs, which is why the analytic Sha comparison in (a) matters.

## 2. Probe results (computed 2026-12-27, exponent t only)
Folder: `evidence/sha3_forced_controls_spec_probe_2026-12-27/` (README, scripts, outputs, SHA256SUMS). Count of pairs (a1, a3), Tate form y^2 + a1 xy + a3 y = x^3, T = (0,0), primitive, with conductor N in [500,000, 10^8], root number +1:

| box (a1 x a3) | pairs with w = +1, N in range | pairs with |t| = 5 | pairs with |t| >= 7 |
|---|---|---|---|
| 0..200 x 1..2000 (the rank-2 queue box) | 72,488 | 0 | 0 |
| 0..100 x 2001..10000 | 99,666 | 79 | 0 |
| 0..60 x 10001..40000 | 38,020 | 33 | 0 |
| 0..20 x 40001..120000 | 5,637 | 6 | 0 |

(The w = +1 counts are the in-range totals of the probe outputs, the sum of the entries with |t| = 1, 3, 5; they are for scale only. In every box the probe found w = +1 only with odd |t| and w = -1 only with even |t|.) All 118 pairs with |t| = 5 have t = -5 and w = +1 (`pairs_all.tsv`, sha256 `cff2f18e7f8b8b3ac24b577858b302965f53f2ce1ddfabcaf74e809742bafd8d`); conductors run from 584,430 to 98,408,310. Pairs with |t| = 6 occur only with root number -1. No pair with |t| >= 7 was found in these boxes. Not covered: a1 > 200, a1 beyond the stated limits in the larger boxes, a3 > 120,000.

What the 118 can be (w = +1 gives an even rank; t = -5 forces dim Sel^phihat >= 5, so r + e >= 4):
- rank 0: forced e >= 4, so Sha of order at least 81 on E or E' (an order-81 control, with the rank proved by analytic rank 0);
- rank 2: forced e >= 2 (Sha of order at least 9);
- rank 4: no forcing (e >= 0).
The mix is unknown until the rank is computed. Order 81 at rank 2 would need |t| = 7, which the probe did not find.

## 3. Method (reuse of the rank-2 pipeline; no new code except a candidate list)
1. Candidates: the 118 pairs of `pairs_all.tsv` (and any pair the owner adds by widening the boxes, section 7). Remove duplicates by minimal model and j-invariant.
2. Rank: PARI `ellrank` with a 300 s limit per curve (as in `evidence/sha3_rank2_controls_2026-12-27/scripts/gen_worker.gp`); record rank_lo, rank_hi, generators. Arms by certified rank: R0 (analytic rank 0, rank 0 by L(E,1) != 0 and the known implication), R2 (lower = upper = 2, second implementation by Sage `mwrank` as in the rank-2 pipeline), R4 or uncertified (reported, excluded from forcing claims).
3. Oracle (BSD-conditional): analytic orders of Sha of E and E' with the scripts of `evidence/sha3_rank2_controls_2026-12-27/scripts/oracle_worker.gp` (saturation at 3 proved, regulator from `ellheightmatrix`, `ellbsd`, `lfun`; for rank 0 the regulator is 1). Accept as integral if within 10^-10 of an integer and a square; otherwise "oracle unresolved" and excluded, as before.
4. Freeze: write the candidate list (no Sha field) and `oracle.jsonl` with its sha256 in `ORACLE_SHA256` before the descent runs, and record the preregistration file hash first, as in the rank-2 runs.
5. Blind descent: `tooling/sha3_family_run.py` with the frozen files (sha256 prefixes 6d8b48e0 and 775ba9ba, copies in `evidence/sha3_rank2_controls_2026-12-27/frozen_code/`), `python3.14` without `-I`, 6 workers.
6. Compare with the existing `compare.py`, extended only to label forced curves (|t| > r + 1) and to compare e with v3(Sha_an(E) * Sha_an(E')).

## 4. Success criteria (fixed before any run)
- C1: every certified R0 or R2 curve is classed forced; the descent runs without error and returns excess e >= |t| - (r + 1) (that is, >= 4 at rank 0 and >= 2 at rank 2). A smaller excess is a defect in the code or the inputs and stops the run for investigation; it is not resolved silently.
- C2: for every curve with a resolved oracle, v3(Sha_an(E) * Sha_an(E')) = e. A mismatch is reported as a conflict between sources and not explained away in the same run.
- C3: parity, rank-parity and local-span checks hold on every curve; no frozen-code hash changes.
- Reporting: counts per arm; list of every curve with t, rank certificate, e, oracle values. Forced controls are a separate table; none enters "detection" statistics. If fewer than 5 certified forced curves exist, the result is reported as too small for any statement beyond the listed curves.

## 5. Budget and tools
- 118 curves at most; `ellrank` limit 300 s each; oracle and Sage steps as in the rank-2 run (rank-2 part 2 took about 1 h 16 min for 11,072 curves; conductors up to 10^8 are the expensive part). Proposed cap: 4 h wall time, 2 GB disk, 6 workers.
- Tools already installed: PARI/GP 2.19.1, Sage 10.9, python3.14. No downloads, no LMFDB access, no new software. Stop if free disk falls below 3 GB.

## 6. Risks and limits
- The forced curves have large Selmer groups (dim Sel^phihat >= 5), so local-image sampling and the 3^|S| enumeration are heavier than in any earlier run; a few curves may time out. Timeouts are reported, not dropped.
- A forced control cannot fail to show positive excess unless the local data are wrong, so a clean run shows agreement of arithmetic, not an independent check of the theory. C2 (the analytic Sha) is the substantive test.
- The oracle is BSD-conditional. A rank certificate that is too low hides Sha and one that is too high mislabels a control; rank 2 needs the upper bound.
- t = -5 only; the sign +5 was not found, so only one direction (Sha mostly on E') is exercised.
- Below the conductor cut the probe counts many pairs with |t| = 5 and w = +1 (859, 5,972 and 10,326 in the three larger boxes with N < 500,000). Their ranks are unknown and they need not be in Cremona's tables; any that have rank 0 would be cheap forced controls of order 81, but they are outside this spec unless the owner adds them (decision 2).
- No claim about the 3,827-curve family, no BSD claim, no change to the note.

## 7. Decisions needed from the owner
1. Approve the 118-pair candidate list and the arms (R0, R2, R4/uncertified), or widen the boxes (a1 > 200 or a3 > 120,000; each widening costs scan time only).
2. Whether to add the pairs with |t| = 5 and N < 500,000 (rank unknown; those of rank 0 would be forced controls of order 81) as an extra arm, with the same pipeline.
3. Whether forced controls may be mentioned in the note, in one sentence in the calibration section, labelled forced and BSD-conditional, with a manifest entry. Default: not mentioned until the owner decides after the result.
4. The budget cap (4 h, 2 GB).

## 8. Verification checklist (for delivery)
- [ ] Preregistration file hash recorded before the first rank computation.
- [ ] Candidate list identical to `pairs_all.tsv` (sha256 above) unless widened with the owner's approval; duplicates handled.
- [ ] Every curve has a row; unresolved ones are listed with the reason (timeout, uncertified rank, non-integral oracle).
- [ ] Oracle file hash written before the descent started; timestamps checked.
- [ ] Frozen-code hashes unchanged.
- [ ] C1, C2 and C3 evaluated per curve and in total; mismatches listed.
- [ ] Forced and unforced results kept in separate tables; the 17 rank-2 detection counts untouched.
- [ ] All new files hashed in a SHA256SUMS; manifest updated only if the owner approves a mention in the note.
- [ ] No download, no LMFDB, no deletion, no edit of protected files, no commit without approval.

## Execution record, 2026-12-27 (appended)
Approved by the owner in chat. Rank-0 arm (75 curves): C1, C2, C3 pass on all 75, blind, excess 4, Sha_an (1, 81). Rank-2 arm (43 curves): descent excess 2 (run earlier by another session, before approval), oracle rerun post hoc, C2 passes 43/43, Sha_an (1, 9). Rank-4 or uncertified curves: none in the 118 (43 + 75 = 118). Details: evidence/sha3_forced_controls_rank0_2026-12-27/RESULT.md. Decisions 2 (pairs below conductor 500,000), 3 (mention in the note) and the widening of the boxes remain open.

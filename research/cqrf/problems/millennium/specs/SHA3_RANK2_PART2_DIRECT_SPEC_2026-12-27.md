# Specification and verification document: direct Selmer, Sha side and explicit classes for the 7 part-2 rank-2 controls (2026-12-27)

Status: SPECIFICATION ONLY, awaiting the owner's approval. Nothing in this spec has been run. BSD remains OPEN; nothing here bears on it. The oracle that selected the curves (analytic Sha) is BSD-conditional.

## 0. Background (from project files)
- The rank-2 detection queue found 17 positive controls: 10 in part 1 and 7 in part 2 (`evidence/sha3_rank2_controls_2026-12-27/`, `evidence/sha3_rank2_controls_part2_2026-12-27/`). All 17 have descent excess 2 and analytic Sha of order 9 on one side.
- For the 10 part-1 controls a second, independent computation exists (`evidence/sha3_rank2_controls_2026-12-27/direct_selmer/`): Sel^phi and Sel^phihat rebuilt directly over Q(zeta_3) without Cassels' ratio (`evidence/sha3_repro_2026-12-27/sel_phi_direct.py`), the side of Sha that carries the excess (`research/ops/rank2_sha_side.py`), and explicit nontrivial classes (`research/ops/extract_rank2_selmer_classes.py`, `extract_rank2_phi_classes.py`). Result there: 10 of 10 complete, dimensions agree with the descent, 8 curves on the E' side and 2 on the E side.
- The 7 part-2 controls have no such package. The scripts in `research/ops/` are written for the 10 part-1 labels and the part-1 folders; they must not be edited (they produced committed evidence), so this spec uses copies.
- The 7 curves, by oracle and t (`oracle.jsonl` of part 2): t = -3 with (Sha_an(E), Sha_an(E')) = (1, 9): r2_20_910, r2_50_780, r2_25_1740, r2_52_1980, r2_24_1365. t = +3 with (9, 1): r2_155_1331, r2_174_1009. r2_155_1331 has its rank certified by PARI's matching lower and upper bounds only (mwrank did not finish); the rank for the other six was proved by mwrank.

## 1. Goal
For each of the 7 curves, establish by code written independently of the descent tool: (a) dim Sel^phi and dim Sel^phihat; (b) which side of Sha carries the excess; (c) explicit nontrivial Selmer classes not coming from rational points. This closes the gap between 10 of 17 and 17 of 17 for the rank-2 controls.

Non-goals: no torsor (genus-1 curve) construction (the existing toolchain has no map from classes to plane cubics beyond the case-by-case work in `evidence/sha3_torsor_r2_*`; that is a separate spec); no Cassels-Tate pairing; no claim about the 3,827-curve family; no BSD claim.

## 2. Predictions fixed before the run
From the descent results and the oracle, which the direct computation must reproduce independently:
- t = -3 curves (5): (dim Sel^phi, dim Sel^phihat) = (1, 4); excess 2; rank-2 point images of dimension 1 on the phi side and 2 on the phihat side; dim Sha(E)[phi] = 0 and dim Sha(E')[phihat] = 2.
- t = +3 curves (2): (4, 1); excess 2; point images of dimension 2 and 1; dim Sha(E)[phi] = 2 and dim Sha(E')[phihat] = 0.
These are the same values as for the 10 part-1 controls of the same sign of t. A different outcome on any curve is reported as a conflict between sources and the run stops for investigation, not explained away.

## 3. Method (copies of the part-1 pipeline; originals untouched)
1. New folder `evidence/sha3_rank2_part2_direct_2026-12-27/`. Copy `sel_phi_direct.py`, `rank2_sha_side.py`, `extract_rank2_selmer_classes.py`, `extract_rank2_phi_classes.py` into `scripts/` and change only the label list, input and output paths, and the number "10". Record the diff against the originals and the SHA-256 of both versions. The Selmer logic is not changed.
2. Inputs: the 7 rows of part 2's `candidates.tsv` (label, Tate-form a-invariants, T, rank, generators) and the saturated bases for E and E' from `oracle.jsonl` (saturation proved at 3 in the oracle run; B = 1000).
3. Direct Selmer: run `sel_phi_direct.py` on the 7 curves. Required: `complete: true`, and the global alpha norms are cubes.
4. Sha side: run the copy of `rank2_sha_side.py`; it computes the point images of E'/phiE and E/phihatE' from the saturated bases and subtracts from the Selmer dimensions.
5. Classes: for the five t = -3 curves use the copy of `extract_rank2_selmer_classes.py` (classes in Q(S,3)); for the two t = +3 curves use the copy of `extract_rank2_phi_classes.py` (classes in the minus part of K(S,3), K = Q(zeta_3)). Each class is tested modulo the image of rational points.
6. Compare with `sha3_rank2_controls_part2_2026-12-27/results.jsonl` (descent) and `oracle.jsonl` (analytic Sha), per curve.

## 4. Success criteria (fixed before any run)
- D1: 7 of 7 direct records complete and the alpha norms are cubes.
- D2: direct dimensions equal the descent's (1,4) or (4,1) and the predictions of section 2 on all 7.
- D3: the Sha-side table matches section 2: dim 2 on the E' side for the five, on the E side for the two, zero on the other side.
- D4: at least one explicit class not in the point image is produced for each curve, with the exponent vector or representative recorded and a recheck that it satisfies every local condition.
- D5: the part-1 files and the committed scripts are unchanged (SHA-256 before and after).
- Reporting: one table per criterion; any incomplete or mismatching curve listed with the reason. If a curve is INCOMPLETE the criterion is reported as failed for that curve and not repeated with weaker settings in the same run.

## 5. Budget and tools
- Tools already installed (PARI/GP 2.19.1, Sage 10.9, python3.14, without `-I`). No downloads, no LMFDB, no Magma. The 7 conductors run from 14,379,420 to 65,283,309 (`oracle.jsonl`); per-curve cost was seconds to minutes for part 1 (run time per curve was not recorded there, so this is an estimate to be checked on the first curve).
- Proposed cap: 2 hours wall time, 1 GB disk, 3 workers. Stop if free disk falls below 3 GB.

## 6. Risks and limits
- The direct script samples local images and can report INCOMPLETE where local sampling fails (at primes of bad reduction with many components); completeness is certified through local Tate duality, as in part 1.
- r2_155_1331 has a weaker rank certificate (PARI bounds only). The saturated bases and the point-image dimensions depend on it; the Sha-side result for that curve is conditional on the rank being exactly 2 and is labelled so.
- The direct check shares PARI with the descent for number-field arithmetic and Tamagawa-free local images but not for the Selmer logic; it is a second implementation, not a method independent of PARI.
- It does not produce torsors, so the two phi-side curves still have no explicit genus-1 model (only r2_124_239 has one, `evidence/sha3_torsor_r2_124_239_2026-12-27/`).

## 7. Decisions needed from the owner
1. Approve the spec and the 2 h cap.
2. Whether the torsor for r2_159_449 and torsors for the two part-2 phi-side curves (r2_155_1331, r2_174_1009) get a separate spec afterwards (they are a larger piece of work).

## 8. Verification checklist (for delivery)
- [ ] Predictions of section 2 written into the run folder (with hash) before the first run.
- [ ] Script copies with recorded diffs against the originals; originals' SHA-256 unchanged.
- [ ] One row per curve in each table; failures listed with reasons.
- [ ] D1 to D5 evaluated per curve and in total; mismatches reported as conflicts.
- [ ] All new files hashed in a SHA256SUMS and the manifest updated.
- [ ] No download, no LMFDB, no deletion, no edit of protected files, no commit without approval.

## Execution record, 2026-12-27 (appended)
Approved by the owner in chat and run. D1 to D5 pass on all 7 curves, with one documented deviation: the copy of rank2_sha_side.py was patched to include the rational 3-torsion point of E' in the phi-side image (r2_155_1331 has E'(Q)[3] = Z/3; the unpatched copy stopped on its own assertion). Details: evidence/sha3_rank2_part2_direct_2026-12-27/RESULT.md. Decision 2 (torsors for r2_159_449, r2_155_1331, r2_174_1009) remains open.

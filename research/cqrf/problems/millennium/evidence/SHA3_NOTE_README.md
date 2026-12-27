# Sha[3] family note: referee entry point (2026-12-27)

Status: internal, not externally reviewed. BSD remains OPEN. Nothing here proves BSD, finiteness of Sha, or #Sha = 1 for any curve. Paths are relative to `research/cqrf/problems/millennium/`.

## The claim (frozen in `specs/SHA3_NOTE_ACTION_PLAN_2026-12-27.md`)
For all 3,827 Cremona curves of conductor < 500,000 with rank >= 2 and a rational point T of order 3 (3,811 rank 2, 16 rank 3; 3,563 isogeny classes), the descent by the 3-isogeny phi : E -> E' = E/<T> gives excess dim Sel^phi(E) + dim Sel^phihat(E') - (r + 1) = 0. Hence Sha(E)[3] = 0 and Sha(E')[3] = 0. The 3,827 curves span 3,563 isogeny classes: the 264 same-class curves are dependent (duplicate) verifications, so the effective independent content is counted by classes — isogenies of degree prime to 3 induce isomorphisms on the 3-primary part of Sha, and each descent proves both sides of its 3-isogeny pair.

## What is proved, given the cited lemmas
- The step "excess 0 implies Sha(E)[3] = Sha(E')[3] = 0" is the exact-sequence squeeze written out in `specs/SHA3_P3_PROOF_2026-12-27.md` (section 4). It needs only the rank r, not generators or saturation, and no finiteness hypothesis. Cassels-Tate is not used for excess-0 curves.
- Local images: sizes from Schaefer's lemma (J. Number Theory 1996, Lemma 3.8; proof sketched in the proof file, section 1), realised exactly by sampled p-adic points at every prime of S. The size never exceeded the formula (the code aborts if it does).
- Sel^phi is obtained from Sel^phihat by Cassels' ratio (J. reine angew. Math. 217, 1965) in the main computation. A full independent rebuild over Q(zeta_3) matched all 3,827 family curves with 0 mismatches, 0 errors, 0 incomplete (`sha3_direct_selmer_full_2026-12-27/`); the main computation still uses Cassels' formula.

## What it is conditional on
- Ranks. The family descent took ranks from Cremona's tables (mwrank). They were rechecked with PARI `ellrank` on all 3,827 curves: lower bound = upper bound = table rank everywhere (`sha3_family_2026-12-27/rank_check/`). The three named curves used `ellrank` directly. Both are 2-descents.
- The cited results: Schaefer's lemma and Cassels' formula.
- Correctness of PARI/GP and Sage. The p = 3 inputs (c3(E), c3(E'), phi'(0) on Neron differentials) were rechecked by Sage for all 3,827 curves with 0 mismatches (`sha3_family_2026-12-27/P3_FORMULA_CHECK.md`). Agreement between two programs is a cross-check, not a proof.
- Further checks: p-parity holds for every curve. It checks only the parity of the product of the local factors. Cremona's analytic Sha tables (`allbigsha`) contain no rank >= 2 curve with 3 | Sha_an in the range (`sha3_family_2026-12-27/allbigsha_comparison.json`), so the result agrees with the 3-part of the BSD prediction everywhere.

## Calibration (detection of nonzero Sha[3])
- 7 rank-0 curves with Sha_an = 9 (1638j3, 1953g3, 2366d1, 2709b3, 4914n1, 5514a2, 5859e1): excess 2 each; three (1638j3, 1953g3, 2709b3) have phi'(0)_N = 3. Also 14a1 (Sha_an = 1): excess 0. Certificates: `sha3_isogeny_descent_ctrl_*.json` and `paper/audit/ctrl0_extra_results.jsonl` for 2709b3 and 5859e1.
- 28 rank-1 curves with Sha_an = 9 and 3-torsion (all such curves in the table): excess 2 on 28 of 28 (`sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md`). For the 17 with split (4, 0), Sha(E)[3] = (Z/3)^2 follows from the descent alone. For the 11 with split (3, 1), the descent gives 1 <= dim Sha(E)[3] <= 2; a rational-point computation in `paper/checks/alpha_T_check.out` shows dim E(Q)/phihat E'(Q) >= 1 in all 11, hence Sha(E')[phihat] = 0 and Sha(E)[3] = (Z/3)^2. (The earlier Cassels-Tate route for these 11 is no longer needed.)
- Total: excess 2 on all 35 controls with 3 | Sha_an (7 rank 0 + 28 rank 1). No miss.
- Rank 2, out-of-family preregistered test (`sha3_rank2_controls_2026-12-27/RESULT.md`): 5,400 queued curves blinded after a BSD-conditional oracle found 10 unforced positives (8 t=-3 split (1,4), 2 t=3 split (4,1), s=2); blind descent gave excess 2 on 10/10, 5,384 true negatives, 6 oracle-unresolved (excess 0), 0 misses, 0 false positives. 7/10 positives have full mwrank proof rank 2; 2/10 use mwrank's 2-Selmer upper bound on E plus the PARI lower=2 certificate; r2_124_239 uses the PARI ellrank lower=upper=2 certificate because mwrank's 2-descent stalled, with all other Sage checks run. The frozen oracle hash is `7c1d938f...`; under spec decision 7 the paper note was not changed by this out-of-family result. Follow-up `direct_selmer/RESULT.md`: all 10 are direct-Selmer verified with excess 2; 8 have `Sha(E')[3]` dim 2, 2 have `Sha(E)[3]` dim 2; explicit Selmer classes are extracted (torsor equations not yet constructed).
- E5 Gate I-2 certificate: `e5_direct_local_certificate_2026-12-27.md` (local duality sums complete at p=2,3,7,19).
- E5 conditional Cassels–Tate ledger: `e5_cassels_tate_residual_ledger_2026-12-27.md` (audited B=3; finiteness assumed).
- `weiss_zou_pilot_2026-12-27/RESULT.md` — T=10^3/T=10^4 `E_t` rank/root-number pilot; `dim Sel_3`/`delta_3` explicitly not computed (no 3-descent engine).
- Review pack: `EXTERNAL_REVIEW_PACK_2026-12-27.md`; full chat achievements dossier: `CHAT_ACHIEVEMENTS_FOR_EXTERNAL_REVIEW_2026-12-27.md`; blocked/deferred items: `BLOCKED_AND_DEFERRED_2026-12-27.md`; audit-fix record: `AUDIT_FIXES_2026-12-27.md`; conditional rank-2 Selmer classes in `sha3_rank2_controls_2026-12-27/direct_selmer/`.

## Open
1. Detection at rank >= 2 in the family remains untested because no such curve exists below conductor 500,000; the out-of-family rank-2 test above passed (10 unforced controls, 0 misses, 0 false positives) as a calibration only.
2. External review of the local-image formula, the exact-sequence step and the novelty statement is pending. Internal adversarial review, clean rerun (`evidence/sha3_repro_2026-12-27/`), hardening (full 3,827-row reproduction, 0 mismatches: `evidence/sha3_code_hardening_2026-12-27/`), and the full direct Selmer check (3,827/3,827, 0 mismatches: `evidence/sha3_direct_selmer_full_2026-12-27/`) are internal checks, not external review.
3. Miller (LMS J. Comput. Math. 14, 2011): the published Theorem 8.2 (p. 342) states N < 5000 and r_an <= 1; the arXiv v3 Theorem 7.2 omits the rank clause. Definition 1.1 includes rationality of #Sha_an, not known at rank > 1, and the paper states no rank-2 per-curve result. The 8 family curves below 5000 are therefore not covered; `research_notes/bsd_10_agents/22_miller_2011_resolution.md` records the published-vs-arXiv comparison.
4. Novelty of the method: none is claimed. The method is standard, and Magma could reproduce it.

## How to reproduce
```
cd research/cqrf/problems/millennium
bash tooling/reproduce_sha3_note.sh        # about 12 s with 6 workers
```
It reruns, into a fresh temporary directory:
- (A) the 9 descent certificates (3 named curves plus 6 rank-0 controls);
- (B) the 28 rank-1 controls;
- (C) a fixed, seeded sample of 50 family curves.

It compares the results with the stored files, prints PASS/FAIL per block, and exits nonzero on any mismatch. The stored certificate digests in (A) are not compared, because the certificates predate the field `local_cassels_exp`. The mathematical fields are compared instead. In (B) and (C), every stored field except timing is compared, including digests. Run of 2026-12-27: PASS on A 9/9, B 28/28 and C 50/50 (`reproduce_sha3_note_run_2026-12-27.log`, which also records a negative test).

The full family run: `python3.14 tooling/sha3_family_run.py evidence/sha3_family_2026-12-27/family_list.tsv OUT.jsonl --workers 6`. Use a new OUT path; the runner skips labels already present in OUT. Then run `python3.14 tooling/sha3_family_summary.py OUT.jsonl`.

Software:
- PARI/GP 2.19.1 (`/opt/homebrew/bin/gp`, with elldata) and Python 3.14 for all descents.
- SageMath 10.9 only for the cross-checks. It is installed off PATH at `~/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage`. Provenance: `sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`. An earlier claim that the Sage outputs were fabricated was refuted by timed reruns.

## Where everything is
- Every cited artifact, with sha256, size and role: `SHA3_NOTE_MANIFEST.json`. After the freeze, any change to a listed file needs a new manifest entry.
- Scripts: `tooling/sha3_isogeny_descent.py`, `sha3_family_run.py`, `sha3_family_summary.py`, `allbigsha_check.py`, `reproduce_sha3_note.sh`.
- Family: `sha3_family_2026-12-27/` (`FAMILY_RESULT.md`, `family_list.tsv`, `results.jsonl`, `summary.txt`, `rank_check/`, `p3_check/`, `P3_FORMULA_CHECK.md`, allbigsha comparison).
- Controls: `sha3_isogeny_descent_ctrl_*.json` (rank 0), `sha3_positive_rank_controls_2026-12-27/` (rank 1), and `sha3_rank2_controls_2026-12-27/` (rank 2 out-of-family, preregistered).
- Full direct Selmer check over Q(zeta_3): `sha3_direct_selmer_full_2026-12-27/` (`RESULT.md`, `comparison.json`: 3,827/3,827, all_match true).
- Named curves: `sha3_isogeny_descent_{1862a1_E5,201042o1,308691b1}.json`, `sha3_isogeny_descent_2026-12-27.md`, `sha3_isogeny_descent_verification_2026-12-27.md`.
- Sage cross-checks: `sage_crosscheck_2026-12-27/` and `sage_rerun_2026-12-27/`.
- Argument: `specs/SHA3_P3_PROOF_2026-12-27.md`. Earlier three-curve draft (superseded as the main statement): `specs/SHA3_DATA_NOTE_DRAFT_2026-12-27.md`. The note: `paper/` (another agent).
- Stale-claim sweep: `SHA3_STALE_SWEEP_2026-12-27.md`.
- Checksum status: `FAMILY_RESULT.md` line in `sha3_family_2026-12-27/CHECKS_SHA256SUMS` refreshed (0c47f9b9...) after the full-direct update; `SHA3_NOTE_MANIFEST.json` regenerated after all local 2026-12-27 runs; new `SHA256SUMS` files in `sha3_direct_selmer_full_2026-12-27/`, `sha3_rank2_controls_2026-12-27/` (including `direct_selmer/`) and `weiss_zou_pilot_2026-12-27/` pass. `allbigsha_SHA256SUMS` covers 50 public source files that are deliberately not stored here. Older per-folder checksum files may describe pre-hardening snapshots where noted in those files.

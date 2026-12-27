# Local action plan — post rank-2 / CT-pairing state (2026-12-27)

Status: plan only. Local-only work; nothing here needs LMFDB, Magma, paid APIs, or
external reviewers. BSD remains OPEN; Sha finiteness and exact `#Sha` are not claimed.
Priority is to turn the existing evidence into a referee-ready, internally consistent
package and close the remaining bounded gaps.

## 0. Current state (verified on disk)

| Asset | State | Path |
|---|---|---|
| Family Sha[3]=0 | 3,827 curves; direct Selmer matches all; 3,563 classes | `sha3_family_2026-12-27/`, `sha3_direct_selmer_full_2026-12-27/` |
| Rank-2 blind test | 16,472 curves; 17 positives (10 part1 + 7 part2), 0 misses / 0 false positives; 17 oracle-unresolved (6+11) | `sha3_rank2_controls_2026-12-27/`, `..._part2_2026-12-27/` |
| Direct Selmer follow-up | part-1 10 controls done (`sha_side`, classes) | `sha3_rank2_controls_2026-12-27/direct_selmer/` |
| CT pairing | `r2_11_630` computed: matrix alternating rank 2 on `<2,3,5,7>`, Sha block `[[0,1],[2,0]]`; Sha(E)[3]=0, Sha(E')[3]=(Z/3)^2; vBF Example4.2 reproduced | `sha3_cassels_tate_pairing_2026-12-27/` |
| Explicit torsors | 8 `Sha(E')[φ̂]` curves (r2_11_630 + seven) + `r2_124_239` = 9/10 part-1 controls; `r2_159_449` missing | `sha3_cassels_tate_2026-12-27/`, `r2_rank2_seven_torsors_2026-12-27/`, `sha3_torsor_r2_124_239_2026-12-27/`; newer overlapping `r2_rank2_eight_torsors_2026-12-27/` needs reconciliation |
| Pairing/ISO checks | `r2_11_630` theorem verifier all PASS; seven torsors local/Jacobian PASS | `r2_11_630_theorem_verification.*`, `tooling/verify_r2_11_630_theorem.py` |
| Mutation test | 4 mutations on 239 controls; M1 consistent swap benign, M2/M3 caught 239/239, M4 caught 196/239; one gap: inconsistent φ/φ̂ swap untested | `sha3_mutation_test_2026-12-27/` |
| Forced controls probe | 43 rank-2 |t|=5, excess 2 on 43/43; analytic oracle ERR:e_DOMAIN on all 43 | `sha3_forced_controls_spec_probe_2026-12-27/` |
| OpenAI audit | 19/19 fetched checksums, 6/6 PDFs, no Selmer API in fetched Lean; spec diff | `openai_bsd_claim_check_2026-12-27/SPEC_DIFF.md` |
| Lean finite certificates | E5 arithmetic / mod-3 pairing; arithmetic-only | `lean/E5Certificate.lean`, `lean/E5FiniteCertificate.lean` |

## A. Priority 1 — referee-ready package (1–2 days)

| ID | Task | Status | Deliverable / acceptance |
|---|---|---|---|
| A1 | Decide paper scope: add short rank-2 section (r2_11_630 witness, 8 E'-side torsors, r2_124_239, CT matrix, exact limitations). | pending owner | `paper/sha3_family_note.tex` updated; abstract/limitations checked; `NUMBERS.md` + `NUMBER_AUDIT.md` updated; PDF rebuilds |
| A2 | Move contradictions to a single status: old notes saying “CT not computed” are superseded by `sha3_cassels_tate_pairing_2026-12-27/RESULT.md`. | pending | no contradictory claim in README/PENDING/CHAT achievement files; superseded links included |
| A3 | Refresh `SHA3_NOTE_MANIFEST.json` with newest folders currently absent: `sha3_cassels_tate_pairing_2026-12-27`, `sha3_pairing_literature_2026-12-27`, `sha3_rank2_controls_part2_2026-12-27`, `r2_rank2_eight_torsors_2026-12-27`, `sha3_forced_controls_spec_probe_2026-12-27`, `sha3_mutation_test_2026-12-27`, `sha3_torsor_r2_11_630_2026-12-27`, `sha3_torsor_r2_124_239_2026-12-27`, `r2_rank2_seven_torsors_2026-12-27`, `openai_bsd_claim_check_2026-12-27/SPEC_DIFF.md`. | pending | manifest hash/computed count refreshed; one-command check passes |
| A4 | Make `verify_r2_11_630_theorem.py` a genuine from-input verifier: recompute direct Selmer and image dimensions (not read stored JSON); fix shared `found_primes` accumulator; check each torsor independently; explicit p=11 point/smoothness. | pending | script passes from clean inputs; log/JSON regenerated; T.5–T.11 no longer read prior outputs |
| A5 | Consolidate `r2_rank2_eight_torsors_2026-12-27` with `r2_rank2_seven_torsors_2026-12-27` + `sha3_cassels_tate_2026-12-27`: decide one authoritative list of 8 E'-side torsors and archive duplicate attempts. | pending | one table with hashes; duplicate/partial outputs marked superseded |
| A6 | Run final local checks: `python3.14 -m pytest research/cqrf/tests/test_millennium_tooling.py -q`, theorem verifier, manifest check, `git diff --check`. | pending | all pass; log stored |

## B. Priority 2 — complete rank-2 computational coverage (2–4 days)

| ID | Task | Status | Deliverable / acceptance |
|---|---|---|---|
| B1 | Extend direct Selmer / Sha-side / class extraction to the **7 part-2 rank-2 positives**. Part 1's 10 controls have direct follow-up; part 2's 7 detections currently have only blind-descent results. Check whether any is `Sha(E)[φ]`-side and extract classes. | pending | 17/17 positives have direct Selmer dims, side, and explicit class reps; update combined table |
| B2 | Construct explicit torsor for `r2_159_449` (last missing part-1 control) using the `r2_124_239` minus-part \(K(S,3)\) construction. | pending | 10/10 part-1 controls have explicit locally soluble torsors; Jacobian, Selmer dictionary, local checks PASS |
| B3 | If B1 yields `Sha(E')[φ̂]`-side part-2 positives, construct their Cassels–Fisher torsors with the same formula; if only `Sha(E)[φ]`-side, record the dual-case decision. | pending | at least all E'-side positives have explicit torsors; table states 17/17 status |
| B4 | Add `r2_rank2_eight_torsors` any missing checks (local points/Jacobian/independence) if its output is newer than A5 consolidation. | pending | no unverified duplicate remains |

## C. Priority 3 — close calibration and oracle loose ends (2–4 days)

| ID | Task | Status | Deliverable / acceptance |
|---|---|---|---|
| C1 | Diagnose the **17 oracle-unresolved** rank-2 rows (6 part1 + 11 part2): inspect their exact `oracle_unresolved` reason (nonintegral / error / timeout), rerun at higher precision or with exact saturation/regulator where appropriate. | pending | each of 17 either resolved with exact analytic Sha or documented with exact failure reason; comparison counts updated |
| C2 | Forced controls follow-up: the 43 rank-2 `|t|=5` probe passed descent (`excess=2` 43/43, C1/C3 PASS) but all 43 oracle runs failed `ERR:e_DOMAIN`. Retry with lower L-function precision/alternative `lfun` settings or search lower-conductor `|t|=5` curves until at least one analytic oracle value is integral; if still blocked, record bounded failure. | pending | at least one analytic-verified forced control or explicit bounded blocker; `forced` table separate from detection counts |
| C3 | Close mutation-test gap: add **inconsistent** φ/φ̂ swap mutation (swap class computation but not formula, or vice versa) and rerun on the 239-curve control set; keep deterministic rerun. | pending | new mutation column in `DETECTION_RESULT.md`; expected caught or explain why mathematically equivalent |
| C4 | Re-run 239-curve mutation test with a clean copy of current direct-Selmer script if any A4 changes touch it. | pending | baseline/mutations reproducible hashes updated |

## D. Priority 4 — optional pairing extension (3–7+ days; not needed for Sha≠0)

| ID | Task | Status | Deliverable / acceptance |
|---|---|---|---|
| D1 | Implement van Beek–Fisher §2.2 μ3-nonsplit pairing in `ct_setup_mu.gp`: build `E'`'s 3-division field/basis S,T, relative norm equation over L1 (rnfisnorm), local wild p=3 terms. | optional | reproduce vBF Example 4.1 (`63531c`) matrix first |
| D2 | Run on `r2_124_239` (E-side / Sha(E)[φ]); check alternating, bilinear, point classes kernel, rank; compare with torsor/descent prediction. | optional | E-side pairing matrix recorded; update pairing completeness table |
| D3 | Optionally extend §2.3 pairing to all eight E'-side rank-2 controls where not already done. | optional | per-curve matrices/limits documented |

## E. Priority 5 — repository hygiene and commit (0.5 day)

| ID | Task | Status | Deliverable / acceptance |
|---|---|---|---|
| E1 | Update `PENDING_ELEMENTS_UPDATE`, `SHA3_NOTE_README`, `INDEX`, `CHAT_ACHIEVEMENTS...`, `BROKEN/DEFERRED` with current statuses and new files. | pending | no stale statement (“CT not computed”, “seven blocked”) remains |
| E2 | Curated commit on `cqrf/sixteen-layers` using explicit paths; exclude `specs/BSD.md`, `tooling/registry.py`, unrelated Fatiha/Quran/CATALOG/qmath changes. | pending owner approval | staged diff reviewed; commit contains BSD/sha3 slice; protected files still unstaged |
| E3 | Record source/doc link decisions in `openai_bsd_claim_check/` only; do not edit protected spec/paper scope without decision. | pending owner | external-claim note stays separate |

## Explicitly out of scope

- external source reading (Cassels theorem number, Schaefer corrigendum, Miller p.342);
- external reviewer emails, arXiv submission, referee round;
- LMFDB sieve, Magma/3-descent from scratch, full Lean cohomology formalization;
- any claim of BSD, Sha finiteness, exact #Sha, or Sha[3∞] vanishing;
- OpenAI compatibility computations beyond the existing spec-diff/checksum note.

## Immediate next 5 actions

1. A2/A3/A5: clean stale claims, refresh manifest, consolidate eight-torsor duplicate.
2. A4: make theorem verifier recompute Selmer/image.
3. B1: extend direct Selmer/classes to seven part-2 positives.
4. B2: construct `r2_159_449` torsor.
5. C1/C2/C3: resolve/kill 17 oracle-unresolved, retry forced oracle, inconsistent-swap mutation.

Acceptance for the whole plan: a single clean local run reproduces all rank-2 positive
dims/sides/classes (17/17), 10/10 part-1 torsors, the `r2_11_630` CT matrix, forced
control status (or bounded blocker), mutation coverage, refreshed manifest, and a
paper/package with one consistent claim ledger.

## STATUS UPDATE 2026-12-27 (subagent results landed)

Completed since plan: 17/17 positive direct-Selmer/side/classes; 17/17 explicit torsor coverage; 17 oracle-unresolved diagnosed; forced controls rank0 75/75 and rank2 43/43 post hoc resolved; inconsistent-swap mutation caught; verifier self-contained 13/13; μ3-nonsplit prototype reproduces vBF Example 4.1 and computes r2_124_239 E-side rank-2 matrix; F2 p=3 basis conversion/annihilator and Arb Ω intervals done; paper consistency audit report written (paper edits deferred by owner); manifest/checksum/stale-note integration in progress.
Remaining: paper/PDF integration (deferred), final manifest refresh and checksum sweep, optional independent validation of μ3 prototype, final scoped commit.

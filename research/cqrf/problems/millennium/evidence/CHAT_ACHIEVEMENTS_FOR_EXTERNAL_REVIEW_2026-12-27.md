# Achievements in this chat — external-review dossier (2026-12-27)

Status: internal synthesis for external review. **BSD remains OPEN.** Nothing in this
document proves BSD, finiteness of Sha, or `#Sha = 1` for any curve. All computational
claims are machine-bounded and conditional unless explicitly stated otherwise. This is
the BSD-only research track (D1-b separation: no Quran content or lens enters BSD claims).

## 1. Executive summary

Completed in this chat:

1. **3,827-curve family result:** for all Cremona curves of conductor `< 500,000` with
   rank >= 2 and a rational point of order 3, the 3-isogeny descent gives
   `excess = dim Sel^phi + dim Sel^phihat - (r+1) = 0`; hence
   `Sha(E)[3] = Sha(E')[3] = 0` under the stated conditional inputs.
2. **Full direct Selmer verification:** an independent direct reconstruction over
   `Q(zeta_3)` matched the stored family result on **3,827 / 3,827** curves: 0 errors,
   0 incomplete, 0 mismatches, excess 0 on every direct record.
3. **Preregistered rank-2 detection test:** 5,400 queued curves screened with a
   BSD-conditional oracle; blind descent detected **10 / 10** oracle positives with
   excess 2, **5,384** true negatives, 6 oracle-unresolved rows, **0 misses and 0 false
   positives**.
4. **Direct Selmer verification of the 10 rank-2 controls:** all 10 have direct
   `excess = 2`; the nonzero Sha side is identified for each, and explicit
   Selmer/cohomology classes are extracted.
5. **E5 Gate I-2 local certificate:** direct local-image certificate at p=2,3,7,19 with
   local Tate-duality completeness.
6. **E5 conditional Cassels–Tate residual ledger:** audited bound B=3; under finiteness
   and nondegenerate Cassels–Tate pairing,
   `#Sha(E5) in {1} U {n^2 : n>1, gcd(n,6)=1}`, minimum non-1 order 25.
7. **Bounded pilot data for the proposed E_t sweep:** T=10^3 (2,001 curves) and T=10^4
   (20,001 curves) rank/root-number/2-Sha data; `dim Sel_3`/`delta_3` explicitly not
   computed because no full 3-descent engine is available.
8. **Hardening and reproducibility:** 22 tests pass; hardening checks D-M2/3/5/6;
   full 3,827-row hardened-class rerun (80,367 field comparisons, 0 mismatches);
   one-command reproduction PASS (9/9 certificates, 28/28 rank-1 controls, 50/50 sample).
9. **Literature and claim corrections:** Miller 2011 published-vs-arXiv resolution
   (Theorem 8.2 rank <= 1), Weiss–Zou overlap checked (0 family curves), Cassels ratio
   citations moved to DD2011/Weiss–Zou, parity citations corrected, Sage fabrication
   allegation retracted and provenance restored.

## 2. Main family theorem (conditional, machine-bounded)

Let `E/Q` have rational point `T` of order 3, `phi: E -> E' = E/<T>`, dual
`phihat: E' -> E`. `mathcal F` is the set of Cremona curves in PARI `elldata` with
`N < 500,000`, rank >= 2 and `3 | #E(Q)_tors`.

- **Size and shape:** 3,827 curves; 3,811 rank 2, 16 rank 3; 3,563 isogeny classes;
  264 same-class duplicate verifications; torsion `Z/3` 3,555, `Z/6` 271,
  `Z/2 x Z/6` 1; conductors 1,862 to 499,985; 8 curves with N < 5,000; 3,819 with
  N >= 5,000.
- **Result:** all 3,827 have `excess = 0`; Selmer splits:
  rank 2 `(1,2)` 1,980, `(0,3)` 981, `(2,1)` 817, `(3,0)` 33; rank 3 `(2,2)` 12,
  `(3,1)` 4. Rank-2 root number +1 on all 3,811; rank-3 root number -1 on all 16.
- **Conclusion:** by the exact-sequence squeeze,
  `0 -> Sha(E)[phi] -> Sha(E)[3] -> Sha(E')[phihat]` and the mirror sequence force
  `Sha(E)[3] = Sha(E')[3] = 0`; this uses only the rank lower bound (no saturation,
  no Cassels–Tate pairing, no finiteness of Sha).
- **Conditional inputs:** Schaefer's local formula (Lemma 3.8; 3.10 for the real place),
  Cassels' Selmer ratio (cited via DD2011 Thm 5.2 / Weiss–Zou (1.1)), rank lower bounds
  witnessed by explicit points/tabulated generators (checked with PARI `ellrank`),
  and correctness of PARI/GP 2.19.1 and Sage 10.9.
- **Extra 2-primary statement:** PARI `ellrank` returned `s = 0` on all 3,827 curves,
  so under the same machine-bounded inputs `Sha(E)[2] = 0` and `Sha(E)[6] = 0`.
- **Not claimed:** finiteness of Sha, `#Sha = 1`, or BSD for any curve. The result agrees
  with Cremona's analytic Sha tables for the 3-part at all family curves; no rank >= 2
  curve below 500,000 has `3 | Sha_an`.

Files: `evidence/sha3_family_2026-12-27/FAMILY_RESULT.md`, `results.jsonl`,
`summary.txt`, `rank_check/`, `p3_check/`, `allbigsha_comparison.json`.

## 3. Literature / novelty corrections

- **Miller 2011:** published LMS J. Comput. Math. 14, Theorem 8.2 (p. 342) states
  `N < 5000 and r_an <= 1`; arXiv v3 Theorem 7.2 omits the rank clause. Definition 1.1
  includes finiteness and rationality of `#Sha_an`, not known at rank > 1. The published
  paper proves no rank-2 per-curve result; "1862" occurs in neither text. Therefore the
  8 family curves with N < 5000 are not covered; no priority claim is made for them.
  Details: `research_notes/bsd_10_agents/22_miller_2011_resolution.md`.
- **Weiss–Zou 2026 (`arXiv:2609.31330`):** same normal form; good-reduction-at-3
  hypothesis `3∤AB`; no Sha/rank statements. 1,345 family curves meet the hypothesis,
  2,482 lie outside (980 multiplicative, 1,502 additive at 3); no family curve occurs in
  their experiments; family height below `1000^3`, largest least prime factor 31 versus
  sieve cutoffs >=100.
- **Cassels / local formula citations:** ratio now cites DD2011 Thm 5.2 and Weiss–Zou
  eq. (1.1); parity uses DD2010 Thm 1.4 plus DD2011 Thm 5.2/5.7/Cor. 5.8 (no reduction
  hypothesis at 3); old semistability-restricted Fisher/DD2008 chain identified.
- **Other prior work:** Creutz–Miller p=5,7 rank 0/1; Miller–Stoll prime degree >3;
  Cohen–Pazuki; Schaefer–Stoll; CFOSS; Stein–Wuthrich p-adic bounds refused the named
  curves; LMFDB analytic-rank/analytic-Sha scope noted. No published per-curve Sha[3]
  statement found for the family above N=5000; limited search, not proof of novelty.
- **Q4/Q15 report errors corrected in review:** "Sha[odd]=0 across 3,563 classes" is
  false (only 2- and 3-primary known); class-group/GRH warning does not apply to
  `Q(S,3)` descent; numerical height determinant is not exact saturation; heuristic
  conductor-room claims are speculative; the rank-2 control search was launched.

## 4. Hardening and reproducibility

- **Review findings D-M2/D-M3/D-M5/D-M6** implemented:
  - D-M2: `ratio_from_local_dims` relabelled consistency identity, not independent
    duality check;
  - D-M3: sampled `p`-adic values checked for relative precision (thresholds 2 at p=3,
    1 elsewhere); insufficient precision raises; documented zero-value filter limitation;
  - D-M5: numerical generator-independence check via height matrix (60-digit);
  - D-M6: wording/types corrected.
- **Test status:** 22 tests pass (`pytest`).
- **Hashes:** stored family run code `6d8b48e0...` / `775ba9ba...`; hardened-class run
  `5b2814fb...` / `b645e218...`; current `tooling/sha3_isogeny_descent.py` is
  `64ff9cfe...`, which differs from the full-run `5b2814fb...` only by an added
  documentation comment (verified by diff); `sha3_family_run.py` is `b645e218...`.
  The full 3,827-row hardened rerun itself was executed at `5b2814fb...`.
- **Hardened full-family comparison:** 3,827/3,827 identical, 80,367 field comparisons,
  0 mismatches, 0 errors; 22 tests passed; `reproduce_sha3_note.sh` PASS 9/9, 28/28,
  50/50 (current run 2026-12-27 13:11:46 UTC, exit 0; block A stored digests differ only
  because certificates predate `local_cassels_exp`).
- **Out-of-sample control:** all 995 Cremona curves with `N <= 2500`, rank 0 or 1 and
  rational 3-torsion: 942 excess 0, 53 excess 2 (3+49+1); matches analytic Sha of E/E'
  (adversarial-review D-T1).
- Files: `evidence/sha3_code_hardening_2026-12-27/`, `evidence/sha3_repro_2026-12-27/`,
  `evidence/sha3_out_of_sample_2026-12-27/`, `tooling/reproduce_sha3_note.sh`.

## 5. Full direct Selmer verification (Gate I-1)

- `evidence/sha3_repro_2026-12-27/sel_phi_direct.py` (SHA-256 `b936ae91...`) rebuilds
  both Selmer groups directly over `Q(zeta_3)` without Cassels' ratio, Schaefer's lemma,
  Tamagawa numbers or minimal scaling. It uses sampled local images and completeness from
  local Tate duality (exact when both dual spans attain `dim H^1(Q_p,Z/3)`).
- **Full family run on 3,827 curves:** 3,827 records; **0 mismatches, 0 errors, 0
  incomplete**; direct excess `{0: 3827}`; stored excess `{0: 3827}`;
  `all_match: true`.
- Timing: 12,998.1 CPU seconds total (mean 3.396 s, median 3.04 s, max 16.34 s); the
  run was parallelized in 4 chunks and resumed for the final 91 curves after an
  interruption.
- Caveat: still assumes PARI/GP 2.19.1 and tabulated ranks/generators (rank check
  separate); it is a cross-check of the main computation, not a formal proof of software.
- Files: `evidence/sha3_direct_selmer_full_2026-12-27/RESULT.md`, `comparison.json`,
  `results.jsonl` (SHA-256 `da6eee87...`, comparison `5634d16d...`),
  `research/ops/run_direct_full.py`, `research/ops/resume_direct_full.py`.

## 6. Controls at rank 0 and rank 1

- **Rank 0:** seven curves with `Sha_an = 9` (1638j3, 1953g3, 2366d1, 2709b3, 4914n1,
  5514a2, 5859e1) all give excess 2; 14a1 (`Sha_an=1`) gives excess 0; 1638j3, 1953g3,
  2709b3 have `phi'(0)_N=3`.
- **Rank 1:** all 28 curves with 3-torsion and `Sha_an = 9` below 500,000 give excess 2;
  17 split `(4,0)` and 11 split `(3,1)`; rational-point computations show all 28 have
  `Sha(E)[3] = (Z/3)^2` by descent (the earlier Cassels–Tate route for the 11 is
  unnecessary).
- Total: 35 controls with `3 | Sha_an` all give excess 2; no miss.
- Files: `evidence/sha3_isogeny_descent_ctrl_*.json`,
  `evidence/sha3_positive_rank_controls_2026-12-27/`, `paper/checks/alpha_T_check.*`.

## 7. Preregistered rank-2 controls and direct follow-up

### 7.1 Preregistered search and blind descent

- Box `0 <= a1 <= 200`, `1 <= a3 <= 2000`, model `y^2 + a1 xy + a3 y = x^3`,
  `500,000 <= N <= 10^8`; 402,000 pairs screened; 16,476 kept after `w=+1` and rank
  lower >=2; 16,472 certified rank-2 unique; 4 excluded as `[4,4]`; 0 duplicates; queue
  16,472; arm T size 4,578; arm T forced `|t|>=5`: 0.
- Preregistration SHA-256: `9d4e60b4...`.
- PARI oracle (BSD-conditional analytic Sha) evaluated 5,400 queued curves in 9 batches
  of 600, stopping 2026-12-27 12:45:26 UTC at 10 PARI positives / 10 unforced.
  Positives: 8 with `t=-3`, split `(1,4)`; 2 with `t=+3`, split `(4,1)`; all `s=2`;
  8 have `Sha_an(E')=9, Sha_an(E)=1`; 2 have `Sha_an(E)=9, Sha_an(E')=1`.
  `oracle.jsonl` SHA-256 `7c1d938f...`; `ORACLE_SHA256` written before blind run.
- Sage/mwrank verification: 10/10 records passed all checks; 7/10 full mwrank rank proof;
  2/10 (`r2_73_1260`, `r2_29_1610`) use fast mwrank 2-Selmer upper bound on E plus PARI
  lower=2; `r2_124_239` uses PARI `ellrank` lower=upper=2 because mwrank's 2-descent
  stalled >25 min, with all other Sage checks (saturation, regulator, L''(1), modular
  symbol, analytic Sha) completed. `work/sage/verify.jsonl` combines all 10.
- Blind descent on all 5,400 candidates (frozen pre-hardening code hashes
  `6d8b48e0...` / `775ba9ba...`, byte-identical to family run): `results.jsonl` SHA-256
  `e6d19d08...`; comparison:
  - detection success: **10** (excess 2; `e=2,s=2` on 10/10);
  - true negatives: **5,384**;
  - oracle unresolved nonintegral: **6** (all excess 0);
  - MISS: **0**; false positives: **0**;
  - excess distribution: `0: 5,390`, `2: 10`;
  - parity, rank-parity, local spans, Cassels-ratio match, conductor match: all true on
    all 5,400; every candidate has a row.
- Success criteria met: >=3 unforced controls (10), 0 failures, 0 false positives.
  The oracle is BSD-conditional; this is an out-of-family calibration.
- Files: `evidence/sha3_rank2_controls_2026-12-27/RESULT.md`, `comparison.json`,
  `PREREGISTRATION.md`, `candidates.tsv`, `results.jsonl`, `work/`, `scripts/`, `logs/`.
- Under spec section 10 decision 7, this out-of-family result was **not** inserted into
  the paper note; it waits for owner approval.

### 7.2 Direct Selmer check and Sha-side extraction

- `sel_phi_direct.py` on all 10 positives: 10/10 `complete: true`, dimensions match the
  ratio-based blind descent, all `excess_direct = 2`, global alpha norms all cubes.
- Saturated `E` and `E'` bases and Kummer maps give:
  - 8 curves with `Sha(E)[phi]=0` and `Sha(E')[phihat]` dim 2, hence
    `Sha(E')[3]` dim 2: `r2_11_630`, `r2_16_546`, `r2_17_1932`, `r2_29_1610`,
    `r2_29_462`, `r2_38_1638`, `r2_47_1155`, `r2_73_1260`;
  - 2 curves with `Sha(E')[phihat]=0` and `Sha(E)[phi]` dim 2, hence
    `Sha(E)[3]` dim 2: `r2_124_239`, `r2_159_449`.
  All rows satisfy `dim E'/phiE + dim E/phihatE' = 3` (rank+1) and the displayed
  exact-sequence forcing.
- **Explicit Selmer classes:** `direct_selmer/sha_classes.jsonl` gives explicit
  exponent vectors/rational representatives in `Q(S,3)` outside `E(Q)` for the 8
  `Sha(E')[3]` curves; `direct_selmer/phi_side_classes.jsonl` gives explicit minus-part
  `K(S,3)` classes outside `E'(Q)` for the 2 `Sha(E)[3]` curves. These are explicit
  cohomology/Selmer classes, **not genus-1 torsor equations**; a 3-covering construction
  remains open.
- Caveats: rank-2 blind descent used the frozen pre-hardening ratio code (direct check
  here matches all 10); oracle selection BSD-conditional; all group identifications are
  machine-bounded and conditional on PARI/direct implementation and ranks; no Sha
  finiteness or `#Sha` claim.
- Files: `direct_selmer/RESULT.md`, `results.jsonl`, `sha_side.jsonl`,
  `sha_classes.jsonl`, `phi_side_classes.jsonl`, `controls.tsv`, `run.log`.

## 8. E5 Gate I-2 and I-3

### 8.1 E5 direct local certificate

Record `1862a1` in the full direct results: `dim Sel^phi_direct = 2`,
`dim Sel^phihat_direct = 1`, `excess_direct = 0`, `complete = true`.

| p | place | dim H^1(Q_p,Z/3) | dim W_phi | dim W_phihat | duality_sum_ok |
|---:|---|---:|---:|---:|---|
| 2 | inert | 1 | 1 | 0 | true |
| 3 | ramified | 2 | 1 | 1 | true |
| 7 | split | 2 | 1 | 1 | true |
| 19 | split | 2 | 2 | 0 | true |

These match the prior hand table `d_phi = 1,1,1,2`, `d_alpha = 0,1,1,0`. The direct
record supplies local duality-sum completeness at every prime in S={2,3,7,19}. Still
machine-bounded and dependent on PARI/precision/rank inputs.
File: `evidence/e5_direct_local_certificate_2026-12-27.md`.

### 8.2 E5 Cassels–Tate residual ledger (conditional)

- Audited vanishing: `Sha(E5)[2]=0` from PARI `ellrank([-7,0,7,0,0])=[2,2,0]`;
  `Sha(E5)[3]=0` from the direct Selmer certificate. Audited bound is **B=3** (no
  Sha[5]/Sha[7]/Sha[11] audit exists).
- Assuming finiteness of `Sha(E5/Q)` and nondegenerate Cassels–Tate pairing:
  `#Sha(E5) in {1} U {n^2 : n>1, gcd(n,6)=1} = {1,25,49,121,169,289,...}`.
- Correction to the `(B+1)^2` shorthand: if all primes `p <= B` are audited, the minimum
  non-1 order is `q^2` with `q` the smallest prime >B: B=3 -> 25; B=7 -> 121 (not 64);
  B=11 -> 169 (not 144).
- Not unconditional: finiteness and the pairing theorem are not proved; p>=5 audits absent.
File: `evidence/e5_cassels_tate_residual_ledger_2026-12-27.md`.

## 9. Weiss–Zou / E_t sweep pilot (II-1 and II-2 partial)

No full `delta_3(T)` sweep script was found in the repository or temp directories. Full
`dim Sel_3` requires Magma's ThreeDescent or an equivalent 3-covering engine; Sage 10.9's
`three_selmer_rank` requires Magma, which is not installed. To avoid a proxy claim, the
pilot records explicit null for `dim_sel_3`/`delta_3`.

Bounded pilot for `E_t: y^2 = x^3 + t*x + 1`, `disc = -16(4t^3+27)`, `|t| <= T`:

| statistic | T=10^3 | T=10^4 |
|---|---:|---:|
| curves | 2,001 | 20,001 |
| rank bounds certified (`r_lo == r_hi`) | 2,000 | 19,940 |
| rank_lo distribution | 0:2, 1:660, 2:929, 3:358, 4:49, 5:3 | 0:2, 1:5863, 2:9219, 3:4041, 4:791, 5:83, 6:2 |
| root number -1 / +1 | 1,021 / 980 | 9,987 / 10,014 |
| `sha2_s = 0 / 2 / 4` | 1,916 / 85 / 0 | 18,713 / 1,287 / 1 |
| `dim_sel_3`, `delta_3` | not computed | not computed |

Root-number strata:
- T=10^3: w=-1 ranks 1/3/5 = 660/358/3; w=+1 ranks 0/2/4 = 2/929/49.
- T=10^4: w=-1 ranks 1/3/5 = 5,863/4,041/83; w=+1 ranks 0/2/4/6 = 2/9,219/791/2.
The rank parity matches root number in every certified row (sanity check, not a Sel_3
distribution). The family `E_t` is not the Weiss–Zou `E_{A,B}` normal form; no sweep
script for `E_{A,B}` Sel_3 was found either.
File: `evidence/weiss_zou_pilot_2026-12-27/RESULT.md` (data T=10^3/T=10^4 JSONL).

## 10. Blocked / deferred (not overclaimed)

1. **Unconditional E5 Sha[3]=0 / "first unconditional rank-2 BSD component":** not
   claimed. Exact saturation/regulator beyond numeric `ellsaturation` bounds is not
   proved; numerical matching to analytic regulator is not a proof; local/direct
   certificates are machine-bounded. M1 exact 2-saturation + Arb certificates for
   E1–E4 are recorded in `evidence/mw_saturation_exact_2saturated.json`, but this does
   not complete an exact E5 proof.
2. **Full `dim Sel_3` sweep / `delta_3`:** blocked on missing Magma/3-descent engine;
   T=10^5/T=10^6 not run.
3. **Explicit genus-1 torsor equations** for the rank-2 Sha classes: not constructed;
   explicit Selmer/cohomology classes are available.
4. **Lean 4 formalization (V-1):** deferred; needs Mathlib Galois cohomology and
   formalized descent exact sequence; E5 is the target curve.
5. **Beilinson–Bloch / diagonal cycle height (IV-2):** deferred; E5 now supplies a
   numerical target once regulators/L-values are exact.

File: `evidence/BLOCKED_AND_DEFERRED_2026-12-27.md`.

## 11. Integrity and process record

- **Sage provenance correction:** an earlier claim that Sage outputs were fabricated was
  false; Sage 10.9 is installed off PATH and timed reruns reproduced outputs exactly
  (`evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The restored folder is
  `evidence/sage_crosscheck_2026-12-27/`.
- **No fabricated evidence:** missing/unreachable sources are marked absent; every
  computational claim has a script, output, hash and caveat. Provisional model reports
  were checked and errors corrected (Q4/Q15, Miller arXiv reading, controls count,
  Cassels locator, parity chain).
- **Model orchestration tests (not used as mathematical evidence):** local dispatch
  router with Claude/OpenCode/T3 adapters, shared task queue, T-001..T-011 tasks;
  budget limits respected after token incidents; no model output accepted without local
  verification. T-011 direct-code audit passed locally.
- **No commits created in this chat; edits additive except explicitly documented paper
  limitation updates and numerical corrections.** All paths are relative to
  `research/cqrf/problems/millennium/` unless noted.

## 12. Reproducibility

```
cd research/cqrf/problems/millennium
bash tooling/reproduce_sha3_note.sh          # ~12 s on six cores; PASS A/B/C
python3.14 -m pytest -q research/cqrf/tests/test_sha3_isogeny_descent.py \
  research/cqrf/problems/millennium/tests_sha3/test_sha3_hardening.py   # 22 passed
```
- Full direct family: `sel_phi_direct.py` on `family_list.tsv` (see
  `evidence/sha3_direct_selmer_full_2026-12-27/`).
- Rank-2 controls: `evidence/sha3_rank2_controls_2026-12-27/`; direct follow-up
  `direct_selmer/`.
- Manifest: `evidence/SHA3_NOTE_MANIFEST.json` (147 entries at last refresh before this
  dossier; refreshed after dossier creation).
- External reviewer checklist/questions: `evidence/EXTERNAL_REVIEW_PACK_2026-12-27.md`.

## 13. Paper / deliverable status

- Paper note: `paper/sha3_family_note.tex` (12 pages) and rebuilt PDF
  `paper/sha3_family_note.pdf` (2026-12-27 13:52 UTC); limitation paragraph line 295
  updated to cite the full 3,827 direct Selmer check; direct numbers recorded in
  `paper/NUMBERS.md`.
- The rank-2 out-of-family calibration was intentionally **not** added to the paper note
  under spec decision 7; the note's rank-2 limitation item therefore awaits an owner
  decision about adding the calibration follow-up.
- External review is still pending. No claim in this dossier has been externally
  verified.

## UPDATE 2026-12-27 (post-dossier workstreams)

- Cassels-Tate pairing for `r2_11_630` was computed in `sha3_cassels_tate_pairing_2026-12-27/` (vBF Section 2.3, valid for E[phi]=Z/3 rational): rank 2, nondegenerate on `<7,5>`, giving Sha(E)[3]=0, Sha(E')[3]=(Z/3)^2. Earlier statement in this dossier that the pairing is not computed is superseded.
- All 17 rank-2 positives now have explicit torsors and direct Selmer/side/class data (see `r2_rank2_part2_positives_2026-12-27/` and `TORSOR_CONSOLIDATION_2026-12-27.md`).
- vBF 2.2 mu3-nonsplit prototype `sha3_ct_mu3_prototype_2026-12-27/` reproduces Example 4.1 and computes a rank-2 E-side matrix for r2_124_239 (machine-bounded prototype).
- 17 oracle-unresolved rank-2 rows were diagnosed as single-generator/regulator artifacts; corrected values are 1/1 (15) and 4/4 (2), all true negatives.
- Forced controls: rank0 75/75 (Sha_an E'=81, excess 4), rank2 43/43 corrected-input oracle (1/9, excess2, post hoc).
- F2 p=3 basis conversion/annihilator and Arb Omega intervals done in `e5_f2_p3_open_2026-12-27/`.
- See `ACTION_PLAN_2026-12-27.md` and `INFLIGHT_SUBAGENTS_2026-12-27.md`.

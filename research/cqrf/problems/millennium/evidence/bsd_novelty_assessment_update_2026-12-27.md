# BSD novelty assessment — update after the 3-isogeny family sweep

Date: 2026-12-27. This is the current novelty assessment. It supersedes the
headline verdicts in `evidence/m0_novelty_check_2026-12-27.md` and
`research_notes/bsd_10_agents/17_m0_novelty.md` where they differ. BSD remains
OPEN; no `#sha` cardinality claim is made; nothing committed.

## Current verdict (2026-12-27 11:55 UTC — supersedes older retraction blocks below)

- **Main result:** a computer-assisted, machine-bounded family verification
  that `Sha(E)[3] = Sha(E/<T>)[3] = 0` for the 3,827 Cremona curves with
  `N < 500,000`, rank >= 2 and a rational 3-torsion point (3,811 rank 2, 16
  rank 3, 3,563 isogeny classes). It is conditional on the cited local formula
  (Schaefer), Cassels' Selmer ratio, rank lower bounds witnessed by the
  tabulated generators (checked with two 2-descent implementations), and
  correctness of PARI/Sage computations. External review is still pending.
- **Miller 2011 resolved (memo 22):** the published LMS version, Theorem 8.2
  (p. 342), states `N < 5000` **and** `ran(E) <= 1`; the arXiv v3 Theorem 7.2
  lacked the rank clause. Definition 1.1 includes rationality of analytic Sha,
  unknown at rank 2. Thus Miller proves nothing at rank 2; `1862` occurs in
  neither text and none of the 8 rank-2 family curves below 5000 is covered by
  the published theorem. No published per-curve Sha[3] statement was found for
  them; claim no priority for those 8. The 3,819 curves above 5000 are outside
  Miller's range. Details: `research_notes/bsd_10_agents/22_miller_2011_resolution.md`.
- **Novelty candidate:** the family-wide computational data note for the 3,819
  curves with `5000 <= N < 500,000` (plus the two rank-3 curves) and the
  checksummed reproduction/control package. The method is standard; not a new
  theorem or a new method. Do not use "first/new" without an exhaustive search.
- **Rank provenance:** PARI `ellrank` was run on all 3,827 curves and matches the
  Cremona table rank (`lower = upper = table rank`, `s = 0` everywhere). The
  dimension argument needs only the lower bound `rank >= r` witnessed by
  explicit points; mwrank and PARI are two implementations of 2-descent, not
  mathematically independent methods.
- **Sage / p3 check:** Sage 10.9 is installed off PATH; timed reruns reproduced
  `sage_crosscheck.json`, the `p_primary_bound(3)` refusal messages, and all
  3,827 entries of `sage_p3.json` exactly. The earlier "fabricated" finding is
  withdrawn. Cite `evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`.
- **M1:** the mwrank saturation output is genuine but floating-point; the
  interval/Arb-certified saturation and regulator remain pending. M1 is not a
  new result; it is a reproducibility artifact if certified.
- **Controls:** 5 rank-0 and 28 rank-1 curves with analytic Sha = 9 all show
  excess 2; no rank >= 2 curve in the table range has 3-divisible analytic Sha,
  so positive-rank detection is tested at rank 1, not rank >= 2.
- **Remaining citations to fix:** no memo 22/23 are pending (they now exist:
  `22_miller_2011_resolution.md`, `23_descent_proof_audit.md`); use the
  corrected Miller sentence in the paper. The superseded draft's §7/§9
  contradiction and its omitted `+ v3(phi'(0)_N)` in the Cassels ratio are
  historical; the paper contains the corrected formula.

## What changed

The completed family run
(`evidence/sha3_family_2026-12-27/results.jsonl`, produced by
`tooling/sha3_family_run.py` and `tooling/sha3_isogeny_descent.py`) changes the
main contribution candidate:

- all 3,827 curves in Cremona's tables with conductor < 500,000, rank >= 2 and
  a rational 3-torsion point were run through the 3-isogeny descent;
- 3,811 are rank 2 and 16 are rank 3; they span 3,563 isogeny classes;
- `excess = 0` for every curve, implying `Sha(E)[3] = Sha(E/<T>)[3] = 0` under
  the stated local-input caveats;
- all 3,827 have `parity_ok`, `rank_parity_ok`, and `spans_ok`;
- only 8 family curves have conductor < 5,000; 3,819 have conductor >= 5,000,
  so the family extends well beyond the conductor bound in Miller (2011), as
  recorded in the existing novelty memo;
- the smallest rank-3 family member is `201042o1`; the 16 rank-3 members run
  from conductor 201,042 to 490,945.

The exact family is fixed by `family_list.tsv`; the result JSONL has 3,827
unique labels matching the input list, no errors, and sha256
`37fa86bf678775de85813a9db2178e24e610c73e05e0d34636027de66d1e36d2`.

## Novelty verdict by item

**[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

| item | current verdict | reason / qualification |
|---|---|---|
| Certified analytic rank 3, E1–E4 | **Replication + independent certification artifact only** | Values are on record in LMFDB/Cremona; LMFDB describes rigorous analytic rank for `r_an <= 3`, `N <= 500000`; 5077a1 has a 1985 published proof. Our Arb contour certificate is an independent second certification, not a new theorem. |
| Exact MW bases / regulators (M1) | **Replication; still not proved** | Cremona/LMFDB tabulate the same bases/regulators. ~~The Sage/mwrank "cross-check" was fabricated and is quarantined; [SUPERSEDED 2026-12-27: not fabricated; Sage 10.9 reruns reproduced it exactly, see evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md. It is a floating-point cross-check, so M1 stays open.] M1 remains pending.~~ [Corrected post-retraction 2026-12-27: the Sage/mwrank cross-check is genuine — Sage 10.9 is installed off PATH and timed reruns reproduced it byte-identically (`sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`) — but it is a floating-point computation, not an interval certificate. A separate candidate Arb bound certificate (`mw_saturation/m1_certificate.json`) exists but is explicitly unreviewed and is not an exact-regulator certificate. M1 remains pending. No novelty claim.] |
| `Sha(E5/Q)[3] = 0` | **Independent verification; no longer the flagship candidate** | Subsumed by the family. Miller (2011), Theorem 7.2, may already cover N < 5000; [SUPERSEDED 2026-12-27: read with Definition 1.1, Theorem 7.2 as stated cannot cover rank 2; whether its computations below 5000 included rank-2 curves: RESOLVED — no, the 31 named Table-2 curves are all rank 0 (memo 22 §4). See fact-check item 4 below and evidence/SHA3_NOTE_README.md.] 1862a1 IS an independent verification — the rank scope is resolved: Miller 2011 does NOT cover rank 2 (published LMS version, doi:10.1112/S1461157011000180, Thm 8.2, p. 342: "If E/Q has conductor N < 5000 and ran(E) ⩽ 1, then BSD(E, 3) is true"; "1862" occurs 0 times in both fetched texts — memo 22_miller_2011_resolution.md). Machine-bounded and pending review. |
| Rank-3 curves `201042o1`, `308691b1` | **Part of the family; no prior proof found; candidate pending review** | Both are in the family and both have excess 0. The literature search found no prior statement of `Sha[3] = 0` for them. The method is standard; the value is the explicit checked record, not a new method. |
| 3-isogeny family sweep, 3,827 curves | **Main computational novelty candidate; not yet established** | No prior table/paper found stating this family-wide `Sha[3] = 0`; 3,819 curves are beyond Miller's stated conductor-5000 range, and the published Miller text (Thm 8.2, p. 342) restricts to ran(E) ⩽ 1 anyway (Miller-scope RESOLVED, memo 22_miller_2011_resolution.md); no prior proved Ш[3]=0/Ш=1 statement found for any of the 8 sub-5000 family curves (queries logged, memo 22 §7; absence ≠ novelty). But the descent method is standard, Magma can reproduce it, local inputs rely on Schaefer's lemma plus sampling, and the two crux links (memo 20 §7 items 3–4) are CLOSED by memo 23/Q2 (the Arg A identity proved via the four-term exact sequence; memo 26 audited the parallel proof file: span⊆image + Schaefer equality + meets ⟹ image = sampled span). Call it a family verification/data-note candidate, not a new theorem. Effective-N: the 3,827 curves span 3,563 isogeny classes — the 264 same-class curves are dependent verifications; the effective independent content is counted by classes. |
| Analytic Sha consistency check (`allbigsha`) | **Consistency only; not new** | `allbigsha_comparison.json`: 243,527 entries; 42 rank >= 2 entries, all analytic Sha = 4; none in a family isogeny class; no rank >= 2 entry in the range has 3 dividing analytic Sha. This agrees with BSD at p=3 but, because every entry has Sha = 4, the family does not test detection of nonzero `Sha[3]`; detection is tested only on the rank-0 controls. [UPDATED 2026-12-27: also tested at rank 1, excess 2 on 28 of 28 curves with analytic Sha = 9, see evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md. Detection at rank >= 2 is still untested.] |
| Local picture at 3 (41 types) | **Empirical observation, not a theorem** | The dimension is constant within each observed `(v3(N), Kodaira E, Kodaira E', c3(E), c3(E'))` type. The cited `v3(N)=4` examples differ by Tamagawa ratio `3/3` vs `3/1` with `u_E=u_E'=1`, not by scaling. Scaling does vary elsewhere in the family (722 curves have `u_E'=3`). |
| p3 check (`p3_check/p3_check.sage`, `sage_p3.json`, `p3_comparison.json`) | ~~**Do not cite; provenance unresolved** [SUPERSEDED 2026-12-27: Sage 10.9 is installed off PATH; p3_check was rerun and sage_p3.json reproduced exactly (evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md). It may be cited as a Sage cross-check of the p = 3 inputs.]~~ **WITHDRAWN (retraction 2026-12-27): genuine; citable as a software cross-check** | ~~Sage is not installed (`which sage` empty; `import sage` fails), yet these files claim a Sage run and an autogenerated `.sage.py`. Treat the p3 check as unverified/pending; it is not independent evidence and must not be used to close the Schaefer-formula verification.~~ [Corrected post-retraction: the "Sage is not installed" premise was false — Sage 10.9 is installed off PATH, and the timed rerun reproduced all 3827 entries of `sage_p3.json` byte-identically (`sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The p=3 formula check (`sha3_family_2026-12-27/P3_FORMULA_CHECK.md`: 0 mismatches, PARI vs Sage on Tamagawa numbers, scaling, image dimension) can be cited as a software cross-check. It is still not a proof of the local-formula inputs; external review is pending.] |

**[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

## Integrity constraints for citation

1. ~~**Fabricated Sage artifacts:** the directory
   `evidence/QUARANTINE_fabricated_sage_crosscheck_2026-12-27/` and memo
   `19_sha3_descent_rank3_and_integrity.md` record fabricated Sage/mwrank
   output. Do not cite `sage_crosscheck_2026-12-27/` or the "
   `mwrank_full_saturation_index = 1`" claim. [SUPERSEDED 2026-12-27: item 1 is false. The Sage runs were real and the folder is restored at evidence/sage_crosscheck_2026-12-27/; the saturation index is floating-point mwrank output, not an interval certificate. See evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md.]~~
   **WITHDRAWN (retraction 2026-12-27; memo 19 retraction section;
   `sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`):** the allegation was a
   false positive. Sage 10.9 is installed off PATH at
   `~/Applications/SageMath-10-9.app/.../local/bin/sage`; timed reruns
   (07:04–07:05, logged) reproduced `sage_crosscheck.json`, `s2.sage` and
   `sage_p3.json` byte-identically, and the Stein–Wuthrich
   `p_primary_bound(3)` refusals are genuine logged output. The files are
   restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder
   no longer exists. Standing caveat: the mwrank index-1 result is a
   floating-point cross-check, not an interval certificate.
2. ~~**p3_check:** the newly present `sha3_family_2026-12-27/p3_check/` files
   have the same problem class (Sage execution claimed when Sage is absent).
   Do not cite them as the written p=3 verification. [SUPERSEDED 2026-12-27: false; reruns reproduced the p3_check output exactly. See evidence/sha3_family_2026-12-27/P3_FORMULA_CHECK.md and evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md.]~~
   **WITHDRAWN (retraction 2026-12-27):** the p3 check is a genuine Sage run,
   reproduced byte-identically by the timed rerun; citable as a software
   cross-check (`P3_FORMULA_CHECK.md`, 0 mismatches). Still not a proof of
   the local-formula inputs; external review pending.
3. **Rank provenance in the family:** ~~family ranks and generators come from
   Cremona's tables (mwrank provenance), not a fresh independent rank check
   for every curve. The family conclusion is conditional on those inputs
   unless a full rank check is added. The standalone three-curve results used
   PARI `ellrank`, but that does not certify the other 3,824 rows. [SUPERSEDED 2026-12-27: PARI ellrank was run on all 3,827 curves; lower = upper = table rank everywhere (evidence/sha3_family_2026-12-27/rank_check/rank_check_result.json).]~~
   [Corrected 2026-12-27, per correction 2 below: PARI `ellrank` was run on
   all 3827 curves (`sha3_family_2026-12-27/rank_check/rank_check_result.json`:
   lower = upper = table rank for all 3827, 0 conflicts, s = 0 everywhere ⇒
   Sha[2] = 0, machine-bounded). The result is conditional on these two
   independent 2-descents (mwrank, PARI), the cited local formulas (Schaefer,
   Cassels) and software correctness.]
4. **Local formula:** Schaefer's lemma is cited, not proved in the repo; local
   image equality is established by matching the formula size with explicit
   p-adic samples. This and the exact-sequence argument remain pending
   external review.
5. **No nonzero rank >= 2 test:** the five rank-0 `Sha_an = 9` controls detect
   excess 2; no rank >= 2 curve in the family has 3-divisible analytic Sha,
   so the family result is not a test of nonzero `Sha[3]` at rank >= 2. [UPDATED 2026-12-27: detection is now also shown at rank 1, excess 2 on all 28 rank-1 curves with analytic Sha = 9 (evidence/sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md). The rank >= 2 gap stands.]

**[RETRACTED 2026-12-27: the "fabricated" finding below is wrong. Sage 10.9 is installed off PATH; timed reruns reproduced every output exactly (`research/cqrf/problems/millennium/evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`). The files are restored at `evidence/sage_crosscheck_2026-12-27/`; the quarantine folder no longer exists. Caveat that stands: mwrank saturation is numerical, not interval-certified.]**

## Bottom line

The defensible novelty claim is now:

> A reproducible, machine-bounded family verification that `Sha[3] = 0` for all
> 3,827 Cremona curves of conductor < 500,000 with rank >= 2 and a rational
> 3-torsion point (3,811 rank 2, 16 rank 3), conditional on Cremona-table rank
> inputs [SUPERSEDED 2026-12-27: ranks now rest on two 2-descents, mwrank and PARI; see the revised bottom line below] and the cited local formula, with full checksums, controls, parity
> checks and an analytic-Sha consistency check. The method is standard and the
> result still requires external review.

It is **not** a proof of BSD, not a proof of Sha finiteness, not a claim about
`#Sha = 1`, and not a claim that the method or the family statement is
unconditionally novel. Miller (2011) and the 8 family curves below conductor
5,000: RESOLVED (memo 22_miller_2011_resolution.md) — the published LMS version
states Thm 8.2, p. 342, "If E/Q has conductor N < 5000 and ran(E) ⩽ 1, then
BSD(E, 3) is true" (the rank clause absent from arXiv v3's Thm 7.2), so Miller
does NOT cover rank-2 curves; 1862a1 is absent from every Miller table.
Closest prior hit: Cremona–Mazur 2000 (memo 22 §8.2), listing
1862A/2366E/4396C/4655C as rank-2 F-curves with trivial analytic Š but
explicitly BSD-conditional with an unchecked saturation caveat. No prior
proved Ш[3]=0/Ш=1 statement found for any of the 8 curves (queries logged,
memo 22 §7; absence ≠ novelty). ~~the p3 check and the quarantined Sage artifacts must not be
cited~~ [Corrected post-retraction: the p3 check is citable as a software
cross-check and the Sage artifacts are restored at
`evidence/sage_crosscheck_2026-12-27/`; the standing caveat is that mwrank
saturation is floating-point, not interval-certified. The written
excess-0 ⇒ Ш[3]=0 argument's two crux links (memo 20 §7 items 3–4) are
PENDING memo 23, Q2.]

## Fact-check and corrections (2026-12-27, later the same day)

Each claim above was rechecked against the files and by rerunning the computations. Evidence: `evidence/sage_rerun_2026-12-27/PROVENANCE_CORRECTION.md`.

Confirmed as written:
- 3827 curves (3811 rank 2, 16 rank 3), 3563 classes, excess 0 throughout, all checks passing, results sha256 37fa86bf...
- 8 curves below conductor 5000 (1862a1, 2366e1, 2666e1, 4123c1, 4123c2, 4355c1, 4396c1, 4655c1); 3819 above.
- 16 rank-3 curves, conductor 201042 to 490945.
- allbigsha figures, and the absence of any rank >= 2 test of nonzero Sha[3].
- The v3(N) = 4 correction (Tamagawa ratio, not scaling). It is already fixed in `FAMILY_RESULT.md`.
- E1 to E4 and M1 are replication items; M1 is not interval-certified.

Corrected:
1. **"Sage is not installed; the Sage cross-check was fabricated; p3_check must not be cited": false.** Sage 10.9 is installed at `~/Applications/SageMath-10-9.app`, off PATH. Fresh timed reruns (exit 0, 36 to 50 s each) reproduced `sage_crosscheck.json`, the `p_primary_bound(3)` refusal messages, and all 3827 entries of `sage_p3.json` exactly. The p = 3 formula check (`sha3_family_2026-12-27/P3_FORMULA_CHECK.md`: 0 mismatches between PARI and Sage on Tamagawa numbers, scaling and image dimension) can be cited as a software cross-check. Integrity constraints 1 and 2 above, and the "p3 check" row of the table, are withdrawn.
2. **"Family ranks come from Cremona's tables, not a fresh check": out of date.** PARI `ellrank` was run on all 3827 curves (`sha3_family_2026-12-27/rank_check/rank_check_result.json`). Lower bound = upper bound = table rank for every curve, s = 0 everywhere. The rank input now rests on two independent 2-descent implementations (mwrank and PARI). Integrity constraint 3 is replaced by: the result is conditional on these 2-descents, the cited local formulas (Schaefer, Cassels) and software correctness.
3. **The Exact MW bases row:** the mwrank saturation output is genuine. It stays a floating-point computation, so M1 in the Arb-certified sense remains pending. The novelty verdict for that row ("replication") does not change.
4. **Miller (2011):** read with its Definition 1.1, Theorem 7.2 requires #Sha_an to be rational, which is not known at rank 2. So as a statement it cannot cover the 8 rank-2 curves below 5000. Whether the 3-descents were run on them anyway is not stated. That question still has to be settled before circulating, as the bottom line says.

Revised bottom line: the family claim stands as written above. Replace "conditional on Cremona-table rank inputs" with "conditional on ranks from two independent 2-descents (mwrank, PARI)". The p = 3 inputs are cross-checked by PARI and Sage, and the result still needs external review.

Folder housekeeping (2026-12-27): the Sage cross-check is restored at `evidence/sage_crosscheck_2026-12-27/` (checksums verified), the mwrank memo at `evidence/mw_saturation_mwrank_crosscheck_2026-12-27.md` with its numerical-only caveat, and the retracted quarantine notice is archived as `evidence/sage_rerun_2026-12-27/RETRACTED_QUARANTINE_README.md`.


**[RETRACTED/SUPERSEDED 2026-12-27] An earlier block here read the arXiv v3 Theorem 7.2 as covering rank-2 curves. The published LMS version (Theorem 8.2, p. 342) explicitly restricts to ran(E) <= 1; see "Current verdict" at the top of this file and `research_notes/bsd_10_agents/22_miller_2011_resolution.md`.**

- 2026-12-27 (external claim, not independently verified by this project): see evidence/openai_bsd_claim_check_2026-12-27/IMPACT.md. A. V. Sutherland's page (math.mit.edu/~drew/openai-bsd/, last updated 2026-12-24) reports Lean-verified proofs, in github.com/openai/math, of the rank part of BSD over Q and of finiteness of Sha. This project has read the Lean challenge statements and the manuscripts' abstracts and outlines only (see STATEMENTS.md and PAPERS.md in that folder); it has not checked the proofs. No result in this file changes. Sha(E)[3] = 0 for these curves is not implied by finiteness of Sha. BSD stays OPEN in this project's documents.

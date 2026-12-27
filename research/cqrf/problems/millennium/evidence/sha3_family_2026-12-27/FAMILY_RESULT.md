# Family run: Sha[3] = 0 for every rank >= 2 curve with a rational 3-torsion point, conductor < 500000 (2026-12-27)

Approved by the owner ("use these ideas for new non obvious iterations and run the descent").
Status: machine-bounded, internal. External review pending. BSD remains OPEN.

## Inputs
- Family: every curve in PARI's copy of Cremona's tables (elldata, conductor <= 499999) with rank >= 2 (number of tabulated generators) and 3 | #E(Q)_tors. `family_list.gp` -> `family_list.tsv`: 3827 curves (3811 of rank 2, 16 of rank 3), 3563 isogeny classes.
- Descent: `tooling/sha3_isogeny_descent.py` in family mode (rank and generators from the tables, i.e. mwrank provenance; later checked with PARI `ellrank` on all 3827 curves, see `rank_check/`). Runner `tooling/sha3_family_run.py`, 6 workers. Hashes in `INPUT_SHA256SUMS`.
- Outputs: `results.jsonl` (one record per curve), `run.log` (ends FINISHED, EXIT=0), `summary.txt` (from `tooling/sha3_family_summary.py`). Hashes in `OUTPUT_SHA256SUMS`.

## Result

| check | outcome |
|---|---|
| curves completed | 3827 / 3827, no errors |
| excess dim Sel^phi + dim Sel^phihat - (r + 1) | 0 for all 3827 |
| conclusion | Sha(E)[3] = 0 and Sha(E/<T>)[3] = 0 for every curve in the family |
| p-parity: w(E) = (-1)^(sum of v3 of local Cassels factors) | holds for all 3827. This checks the parity of the product only: a local error by 3^2, or two compensating errors, would pass. Backing for all 3827 curves (including the 1502 additive-at-3 curves): the 3-parity theorem for the 3-infinity Selmer rank (T. and V. Dokchitser, Annals of Math. 172 (2010) 567-596, Theorem 1.4) together with Cassels' product formula for the local terms (T. and V. Dokchitser, J. Reine Angew. Math. 658 (2011) 39-64, Theorem 5.2; the same paper's Theorem 5.7 and Corollary 5.8 give the p=3 local root-number formula and the p=3 parity theorem for curves with a rational p-isogeny — none has a reduction hypothesis at 3; verified by memo 31). The older Fisher-appendix/DD2008 chain is semistability-restricted at 3. Root numbers from PARI `ellrootno`. |
| sampled local span = Schaefer-formula size | every prime, every curve |

Selmer splits (dim Sel^phi, dim Sel^phihat): rank 2: (1,2) 1980, (0,3) 981, (2,1) 817, (3,0) 33; rank 3: (2,2) 12, (3,1) 4.

Effective N: the 3827 curves span 3563 isogeny classes; the 264 same-class curves are dependent (duplicate) verifications. The effective independent content of the family is counted by classes, not curves — isogenies of degree prime to 3 induce isomorphisms on the 3-primary parts of Sha, and each descent proves both sides of its 3-isogeny pair.

Because isogenies of degree prime to 3 induce isomorphisms on Sha[3^inf], the vanishing also holds for every curve linked to E or E/<T> by such isogenies (stated as a consequence; not separately computed).

## The local picture at 3 (the "correction at 3" question)

41 local types occur (full table in `summary.txt` and `P3_FORMULA_CHECK.md`). In every type, the dimension of the descent image at 3 is the same for all curves of that type. It is given by Schaefer's formula, dim = v3(c3(E)/c3(E')) + 1 - v3(phi'(0)_N), and both terms vary:
- v3(N) = 4 (the stratum of 201042o1 and 308691b1), Kodaira (IV, IV*): c3 = 3/3 gives dim 1 (100 curves), c3 = 3/1 gives dim 2 (77 curves). phi'(0)_N = 1 in both groups, so here the difference is the Tamagawa ratio. (Corrected 2026-12-27 after review: an earlier version attributed this contrast to the scaling term.)
- v3(N) = 3, c3 = 3/1 in both: (IV, II) has phi'(0)_N = 3 and dim 1 (99 curves); (IV*, II*) has phi'(0)_N = 1 and dim 2 (157 curves). Here the difference is the scaling term.
Over the family phi'(0)_N = 1 for 3105 curves and 3 for 722. The classification into 41 types is empirical (which types occur below conductor 500000), not a theorem. Every formula input at 3 was rechecked by Sage (`P3_FORMULA_CHECK.md`): 0 mismatches.

## Independent consistency check against Cremona's analytic Sha

Cremona's `allbigsha` files (all curves with analytic Sha > 1, conductor < 500000; from github.com/JohnCremona/ecdata). Reproducible: `tooling/allbigsha_check.py` writes `allbigsha_comparison.json`, which records the sha256 of each of the 50 source files (also in `allbigsha_SHA256SUMS`) and the derived lists; the raw files (about 10 MB, public) are not stored here. Result: 243527 entries; none of any rank lies in a family isogeny class; only 42 have rank >= 2, all with analytic Sha = 4; no rank >= 2 curve in the range has 3 | analytic Sha. So the result agrees with the 3-part of the BSD prediction everywhere. It also means this family contains no rank >= 2 case that could test detection of nonzero Sha[3]; detection was shown on the rank-0 controls (`../sha3_isogeny_descent_ctrl_*.json`) and on 28 rank-1 controls (`../sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md`).

## What this is and is not
- It is: a machine-bounded family computation giving Sha[3] = 0 for 3827 curves of rank 2 and 3 and their 3-isogenous curves, matching what BSD predicts at p = 3. It is conditional on the ranks (see "Rank provenance" below), on Schaefer's lemma and Cassels' formula (cited), and on the correctness of PARI and Sage. (Corrected 2026-12-27 after review: an earlier version said "unconditional".)
- It is not: a proof of finiteness of Sha, of #Sha = 1, or of BSD for any of these curves.
- Prior work: In the published version of Miller (LMS J. Comput. Math. 14, 2011), Theorem 8.2 (p. 342) states: if E/Q has conductor N < 5000 and ran(E) <= 1, then BSD(E,3) is true. The arXiv v3 Theorem 7.2 omits the rank clause, but the published version includes it and the main Theorem 1.2 is for rank <= 1; BSD(E,3) in Definition 1.1 includes rationality of #Sha_an, which is not known at rank 2. The paper counts the 589 rank-2 isogeny classes below 5000 (§7) but proves nothing at rank 2, and "1862" occurs in neither text. Thus Miller does not cover the 8 rank-2 family curves below 5000; no published per-curve statement was found for them. The remaining 3819 curves (5000 <= N < 500,000) lie outside Miller's conductor range. Details: `research_notes/bsd_10_agents/22_miller_2011_resolution.md`. The method is standard; Magma could reproduce this.
- Rank provenance (updated 2026-12-27): the descent used ranks from Cremona's tables (mwrank) as lower bounds witnessed by the tabulated generators. They were checked with PARI `ellrank` (2-descent) on all 3827 curves (`rank_check/`, six chunks, each log ending EXIT=0, comparison in `rank_check/rank_check_result.json`): lower bound = upper bound = table rank for every curve, no conflicts. So the rank input rests on two implementations (mwrank and PARI), both 2-descents; the dimension argument needs only the rank >= r witnessed by explicit points. `ellrank` also returned s = 0 for every curve; with proved rank this gives Sha[2] = 0, and with the descent Sha(E)[6] = 0 throughout, still machine-bounded.

## Update (2026-12-27): positive-rank detection test
The detection gap noted above is now partly closed. The same scripts, unchanged, were run on all 28 rank-1 curves in Cremona's table with 3-torsion and analytic Sha = 9 (`../sha3_positive_rank_controls_2026-12-27/CONTROLS_RESULT.md`): excess 2 on 28 of 28. Detection at rank >= 2 is still untested, because no such curve exists below conductor 500000. The written argument from excess 0 to Sha[3] = 0 is in `specs/SHA3_P3_PROOF_2026-12-27.md`.


**[RETRACTED 2026-12-27, Miller 2011] An earlier note here read the arXiv v3 Theorem 7.2 as covering rank-2 curves. The published version (Theorem 8.2, p. 342) explicitly restricts to ran(E) <= 1, so that reading is withdrawn.** See the Prior work bullet above and `research_notes/bsd_10_agents/22_miller_2011_resolution.md`.

## Update (2026-12-27): independent reproduction and direct Selmer check
- Clean rerun from copied scripts of 200 random family curves (seed 20261227) and the 28 rank-1 controls: identical on every field, digest included.
- Both Selmer groups were rebuilt directly over Q(zeta_3), without Cassels' formula, Schaefer's lemma or Tamagawa numbers. This matched on 3 named curves, 6 rank-0 controls, 28 rank-1 controls and 200 family curves (`../sha3_repro_2026-12-27/REPRO_RESULT.md`). For those curves the result no longer depends on Cassels' ratio. The other 3,627 family curves still rest on it.
- Out-of-sample calibration by the adversarial review: all 995 Cremona curves with conductor <= 2500, rank 0 or 1 and a rational 3-torsion point matched analytic Sha of E and E' (`specs/SHA3_ADVERSARIAL_REVIEW_2026-12-27.md`, D-T1).

## Correction from the number audit (2026-12-27, paper/NUMBER_AUDIT.md)
- The direct Sel^phi check covered 202 distinct family curves, not 200. The 200-curve sample already contains 201042o1, and 1862a1 and 308691b1 were added as named curves. A later full-family direct Selmer check covers all 3,827 curves (evidence/sha3_direct_selmer_full_2026-12-27/: 0 mismatches, 0 errors, 0 incomplete), so 0 curves rest on Cassels' formula alone.
- The rank-0 control search (torsion Z/3, analytic Sha 9, N <= 6000) returns seven curves, not five. The two that had not been run, 2709b3 and 5859e1, were run in the audit with the unchanged code. Both give excess 2 with split (3,0); 2709b3 has phi'(0)_N = 3. Outputs: paper/audit/ctrl0_extra_results.jsonl.

## Full direct Selmer check (added 2026-12-27)
- Both Selmer groups were rebuilt directly over Q(zeta_3) for all 3,827 family curves by `../sha3_repro_2026-12-27/sel_phi_direct.py` (b936ae91...), without Cassels' ratio, Schaefer's lemma, Tamagawa numbers or minimal-model scaling. The full comparison is `../sha3_direct_selmer_full_2026-12-27/comparison.json`: 3,827/3,827 records, 0 errors, 0 incomplete, 0 mismatches, excess 0 on all direct rows, `all_match: true`. The main computation still uses Cassels' formula; this is an independent direct cross-check, conditional on PARI/GP and the tabulated ranks/generators.

## Supersession note (2026-12-27, after the audit correction above)
The 3,625 figure applied while the direct Selmer check covered 202 curves. A later run covers all 3,827 curves of the family (evidence/sha3_direct_selmer_full_2026-12-27/: 0 mismatches, 0 errors, 0 incomplete; recounted from results.jsonl by the main session: 3,827 distinct labels, 0 incomplete, 0 with nonzero direct excess, label set equal to family_list.tsv). The paper's Limitations item was updated accordingly. The direct check still assumes PARI/GP and the tabulated ranks and generators.

- 2026-12-27 (external claim, not independently verified by this project): see evidence/openai_bsd_claim_check_2026-12-27/IMPACT.md. A. V. Sutherland's page (math.mit.edu/~drew/openai-bsd/, last updated 2026-12-24) reports Lean-verified proofs, in github.com/openai/math, of the rank part of BSD over Q and of finiteness of Sha. This project has read the Lean challenge statements and the manuscripts' abstracts and outlines only (see STATEMENTS.md and PAPERS.md in that folder); it has not checked the proofs. No result in this file changes. Sha(E)[3] = 0 for these curves is not implied by finiteness of Sha. BSD stays OPEN in this project's documents.

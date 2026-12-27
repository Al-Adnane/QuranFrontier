# Family run: Sha[3] = 0 for every rank >= 2 curve with a rational 3-torsion point, conductor < 500000 (2026-12-27)

Approved by the owner ("use these ideas for new non obvious iterations and run the descent").
Status: machine-bounded, internal. External review pending. BSD remains OPEN.

## Inputs
- Family: every curve in PARI's copy of Cremona's tables (elldata, conductor <= 499999) with rank >= 2 (number of tabulated generators) and 3 | #E(Q)_tors. `family_list.gp` -> `family_list.tsv`: 3827 curves (3811 of rank 2, 16 of rank 3), 3563 isogeny classes.
- Descent: `tooling/sha3_isogeny_descent.py` in family mode (rank and generators from the tables, i.e. mwrank provenance; no fresh ellrank). Runner `tooling/sha3_family_run.py`, 6 workers. Hashes in `INPUT_SHA256SUMS`.
- Outputs: `results.jsonl` (one record per curve), `run.log` (ends FINISHED, EXIT=0), `summary.txt` (from `tooling/sha3_family_summary.py`). Hashes in `OUTPUT_SHA256SUMS`.

## Result

| check | outcome |
|---|---|
| curves completed | 3827 / 3827, no errors |
| excess dim Sel^phi + dim Sel^phihat - (r + 1) | 0 for all 3827 |
| conclusion | Sha(E)[3] = 0 and Sha(E/<T>)[3] = 0 for every curve in the family |
| p-parity: w(E) = (-1)^(sum of v3 of local Cassels factors) | holds for all 3827. This checks the parity of the product only: a local error by 3^2, or two compensating errors, would pass. Backing: the 3-parity conjecture is a theorem for all E/Q (T. and V. Dokchitser, Annals of Math. 172 (2010) 567-596, arXiv math/0610290), with the Cassels-Fisher product formula for the local terms (as stated in T. and V. Dokchitser, J. Number Theory 128 (2008) 662-679, arXiv math/0604149; the Theorem 2 of that 2008 paper assumes semistability at p and is not used here). Root numbers from PARI `ellrootno`. |
| sampled local span = Schaefer-formula size | every prime, every curve |

Selmer splits (dim Sel^phi, dim Sel^phihat): rank 2: (1,2) 1980, (0,3) 981, (2,1) 817, (3,0) 33; rank 3: (2,2) 12, (3,1) 4.

Because isogenies of degree prime to 3 induce isomorphisms on Sha[3^inf], the vanishing also holds for every curve linked to E or E/<T> by such isogenies (stated as a consequence; not separately computed).

## The local picture at 3 (the "correction at 3" question)

41 local types occur (full table in `summary.txt` and `P3_FORMULA_CHECK.md`). In every type, the dimension of the descent image at 3 is the same for all curves of that type. It is given by Schaefer's formula, dim = v3(c3(E)/c3(E')) + 1 - v3(phi'(0)_N), and both terms vary:
- v3(N) = 4 (the stratum of 201042o1 and 308691b1), Kodaira (IV, IV*): c3 = 3/3 gives dim 1 (100 curves), c3 = 3/1 gives dim 2 (77 curves). phi'(0)_N = 1 in both groups, so here the difference is the Tamagawa ratio. (Corrected 2026-12-27 after review: an earlier version attributed this contrast to the scaling term.)
- v3(N) = 3, c3 = 3/1 in both: (IV, II) has phi'(0)_N = 3 and dim 1 (99 curves); (IV*, II*) has phi'(0)_N = 1 and dim 2 (157 curves). Here the difference is the scaling term.
Over the family phi'(0)_N = 1 for 3105 curves and 3 for 722. The classification into 41 types is empirical (which types occur below conductor 500000), not a theorem. Every formula input at 3 was rechecked by Sage (`P3_FORMULA_CHECK.md`): 0 mismatches.

## Independent consistency check against Cremona's analytic Sha

Cremona's `allbigsha` files (all curves with analytic Sha > 1, conductor < 500000; from github.com/JohnCremona/ecdata). Reproducible: `tooling/allbigsha_check.py` writes `allbigsha_comparison.json`, which records the sha256 of each of the 50 source files (also in `allbigsha_SHA256SUMS`) and the derived lists; the raw files (about 10 MB, public) are not stored here. Result: 243527 entries; none of any rank lies in a family isogeny class; only 42 have rank >= 2, all with analytic Sha = 4; none lies in a family isogeny class; no rank >= 2 curve in the range has 3 | analytic Sha. So the result agrees with the 3-part of the BSD prediction everywhere. It also means this family contains no rank >= 2 case that could test detection of nonzero Sha[3]; detection was shown only on the rank-0 controls (`../sha3_isogeny_descent_ctrl_*.json`).

## What this is and is not
- It is: a machine-bounded family computation giving Sha[3] = 0 for 3827 curves of rank 2 and 3 and their 3-isogenous curves, matching what BSD predicts at p = 3. It is conditional on the ranks (see "Rank provenance" below), on Schaefer's lemma and Cassels' formula (cited), and on the correctness of PARI and Sage. (Corrected 2026-12-27 after review: an earlier version said "unconditional".)
- It is not: a proof of finiteness of Sha, of #Sha = 1, or of BSD for any of these curves.
- Prior work: Miller (LMS J. Comput. Math. 14, 2011), Theorem 7.2: "If E/Q has conductor N < 5000, then BSD(E, 3) is true." By the paper's Definition 1.1, BSD(E,3) includes "#Sha_an is rational", which is not known at rank 2, and the paper's main Theorem 1.2 is stated for rank <= 1. So as a statement Theorem 7.2 cannot cover rank-2 curves. The paper does not say whether its 3-descents were also run on rank-2 curves below 5000. Our reading: the family result is not covered as stated; the part below conductor 5000 may have been computed before, which only the author can settle. Nothing found for larger conductors (`../m0_novelty_check_2026-12-27.md`). The method is standard; Magma could reproduce this.
- Rank provenance (updated 2026-12-27): the descent used ranks from Cremona's tables (mwrank). They were then rechecked independently with PARI `ellrank` (2-descent) on all 3827 curves (`rank_check/`, six chunks, each log ending EXIT=0, comparison in `rank_check/rank_check_result.json`): lower bound = upper bound = table rank for every curve, no conflicts. So the rank input rests on two implementations (mwrank and PARI), both 2-descents. `ellrank` also returned s = 0 for every curve, consistent with Sha[2] = 0; with the descent this gives Sha(E)[6] = 0 throughout, still machine-bounded.

# Stage 2 (phi side) and set C: result (2026-12-27)

Status: machine-bounded; second implementation by the same author; BSD remains OPEN. Authority: owner approval in chat ("yes, run Stage 2 now and set C"); spec addendum in `specs/SHA3_INDEPENDENT_3DESCENT_SPEC_2026-12-27.md`; sources SOURCES.md S7-S11; predictions hashed in HASHES2.txt (stage2 predictions 22:47:14 UTC; set C expected values 23:18:12 UTC, before the new engines were run on set C). Final engine hashes: work/ENGINE_V3_HASHES.txt (stage2.py's last edit is an environment override of a limit; its numeric default is the same value the reported runs used).

## What was built
`scripts/stage2.py`: dim Sel^phi(E) for Tate-form curves, with no PARI and no project script. It uses Cohen-Pazuki Theorem 4.1 on the isogenous curve (D^ = -3, a^ = 3 a1, b^ = 12 (27 a3 - a1^3)). Over K = Q(sqrt -3) (class number 1) the candidate classes are zeta3^j times products of {1, pi_p, conj pi_p} over split primes p dividing 2 b^; each class is a plane cubic over Q tested by the same certified local method as Stage 1 (Hensel witness / dying residue-disc tree / undecided). Set C: 299 distinct random curves of conductor below 500,000 with a rational 3-torsion point and certified rank (ranks 0: 126, 1: 153, 2: 21); one is excluded (36a1: first implementation errored), leaving 298.

## Results (final engines)
| set | n | Stage 2: dim Sel^phi equals expected | Stage 1: dim Sel^phihat equals expected | undecided | accepted sets closed |
|---|---|---|---|---|---|
| D2 published and lemma (24060f1; E_kp, p = 2 mod 3, k in {1,2,4}; 7 of 70 have dimension 1) | 70 | 70 | (set D, 133 of 133 earlier) | 0 | 70 |
| A 17 rank-2 controls | 17 | 17 | 17 | 0 | 17 |
| B blind family sample | 300 | 300 | 300 | 0 | 300 |
| F full family (extension) | 3,827 | 3,827 | 3,827 | 0 | 3,827 |
| C random rank 0, 1, 2 curves | 298 | 298 | 298 | 0 | 298 |
Expected values: D2 from the published sources; A, B, F from the stored first implementation; C from the first implementation run on set C before the new engines. Combined check on A, F, C: dim Sel^phi + dim Sel^phihat >= rank + 1 on every curve, and the excess (sum - rank - 1) equals the first implementation's on every curve (0 differences in 17 + 3,827 + 298).
So, for these curves, two independent codes now give both isogeny-Selmer dimensions and agree with the first implementation everywhere they were compared.

## Checks of the checking
- Planted bugs, Stage 2: skip the test at p = 3: detected (B 16, C 68 mismatches); accept without the Hensel condition: detected (D 62, B 67, C 138); drop the unit class zeta3: detected (D 7, A 14, B 197, C 86). Two mutations were NOT detected on any set, including all 3,827 curves: dropping the largest prime of the check set, and dropping the largest split candidate prime from the check set. Dropping either changes nothing, so those two primes' local tests never decided any class in these data; this is a limit of what the battery can see, and it is reported as such. (Stage 1: all four planted bugs detected, RESULT.md.)
- Candidate-set completeness (J5): the algorithm of Cohen-Pazuki restricts candidates to split primes dividing 2 b^. Widening the candidate set to all split primes of the discriminant (6 a3, b^) added NO accepted class on set D2 (70 of 70 complete), set A (16 of 17 complete), set B (294 of 300 complete). Seven curves (r2_174_1009 and six in B: 39753d2, 183638n1, 206622e2, 345163a2, 285894d2, 467334h2) stay undecided at the cheap limit because a singular residue disc at a split prime of 600 to 4,000 must be expanded; a separate time-boxed run of those seven (logs/hard_widen.jsonl) is reported at the end of this file. The completeness of the candidate set is therefore tested, not proved.
- Regressions found and fixed during the run (all before the numbers above): Stage 1's exhaustive limit raised from 20,000 to 200,000 so that two set C curves (179502a1, 493305b1; the prime is about 30,000 and the reduction is a triangle without F_p-points) get a verdict; Stage 2's singular-disc expansion limit raised from 500 to 4,000 (it only affected classes that were undecided). Stage 1 sets D, A, B, F and Stage 2 sets D2, A, B, F were rerun after each change with identical results. Earlier versions are kept in work/.

## Limits
- Same author; the agreement with the literature is the D and D2 rows (70 and 133 curves, including 24060f1 on both sides); the other rows compare two implementations by the same author, and the first implementation produced their expected values.
- For these 4,512 curve-rows both isogeny Selmer dimensions are now reproduced; the full 3-Selmer group (Stage 3) is not computed, and neither is anything about Sha beyond what the dimensions and the excess imply. Nothing here changes the status of the claims about the family, analytic Sha or BSD.
- Curve sets: rank-2 controls and the family are exactly the curves the claim is about; set C (ranks 0 to 2, conductor below 500,000) is a random sample, not a proof about all curves.
- Two mutations undetected (see above); seven widened cases undecided (see above); the first implementation is not itself independent of PARI, so set C's expected values inherit its assumptions.

## Hard widened cases
The time-boxed run of the seven curves (scripts/hard_widen.py, cap 50 minutes, started 23:25 UTC) had not produced a result for the first curve when this record was written. If it finishes, its output is in logs/hard_widen.jsonl and is NOT part of the results above; J5 for those seven curves is open.

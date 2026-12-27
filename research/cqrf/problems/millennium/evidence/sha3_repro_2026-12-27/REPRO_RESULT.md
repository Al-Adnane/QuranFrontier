# Independent reproduction of the Sha[3] 3-isogeny descent (agent E, 2026-12-27)

Status: machine-bounded check by the project, not an external review. BSD remains OPEN; nothing here proves Sha finite or #Sha = 1. No existing file was modified; nothing was committed.

## Task 1: clean rerun

- Code: `tooling/sha3_isogeny_descent.py` (sha256 6d8b48e0...) and `tooling/sha3_family_run.py` (775ba9ba...) were copied into a fresh scratch directory and run from there. Nothing was imported from the project tree. The copies are kept in `task1_code_copy/` and are byte-identical to the family-run hashes in `../sha3_family_2026-12-27/INPUT_SHA256SUMS`.
- Sample: `make_sample.py` draws 200 of the 3,827 rows of `family_list.tsv` with `random.Random(20261227).sample(range(3827), 200)`, sorted by row index. All 28 rows of `../sha3_positive_rank_controls_2026-12-27/control_list.tsv` are appended. Input: `task1_input.tsv`. Labels: `task1_labels.txt` (228 lines).
- Run: 5 workers, 20.6 s wall time, FINISHED, EXIT=0 (`task1_run.log`). Output: `task1_results.jsonl`.
- Comparison (`compare_task1.py`, output `task1_comparison.json`): every field except `seconds` was compared, `digest` included. Family labels were matched against the family `results.jsonl` and controls against the controls `results.jsonl`. 4,788 field comparisons in all.

| group | curves | all fields identical |
|---|---|---|
| family sample | 200 | 200 |
| rank-1 controls | 28 | 28 |

Mismatches: none. Error records: none. Missing labels: none.

## Task 2: Sel^phi computed directly, without Cassels' ratio

Code: `sel_phi_direct.py`, a new file. It does not derive from the existing script and does not import it.

Method (approach (a), over K = Q(w), w^2 + w + 1 = 0):
1. ker phi = <T> = Z/3. Over K, Z/3 is isomorphic to mu_3. Because [K:Q] = 2 is prime to 3, H^1(Q, Z/3) = H^1(K, Z/3)^Gal. Complex conjugation sigma inverts mu_3, so this is the **minus** part of K*/K*^3: classes a with sigma(a) = a^-1 mod cubes.
2. Kummer map of phi. On the Velu model E', ker(phihat) = mu_3 = <T'>, where T' = (x0, y0) with x0 in Q and y0 in K \ Q. x0 is the unique linear factor of `elldivpol(E',3)` whose fibre has discriminant in -3 * Q^2. The code asserts that T' lies on E' and that the tangent at T' meets E' with multiplicity 3, so T' is a flex. The map is alpha'(P) = y - y0 - lam (x - x0), with lam the tangent slope. This is the "y" of the form y^2 + b1 xy + b3 y = x^3, so its divisor is 3(T') - 3(O) and it is correctly normalised. Check: alpha'(P) * sigma(alpha'(P)) is a cube in K (via `nfroots`) for the phi-images of the Mordell-Weil generators. This held on every curve that has generators.
3. Global space: the minus part of K(S,3), with S = {3} together with the bad primes. K has class number 1. The basis is w together with pi_p / conj(pi_p) for each p = 1 mod 3 in S, so its dimension is 1 + #{p in S : p = 1 mod 3}.
4. Local conditions are tested at one prime pr above each p in S (split, inert or ramified). The local image is the span, in K_pr*/K_pr*^3, of alpha'(P) for sampled P in E'(Q_p). The Galois-invariant part of the K_pr image equals the image of E'(Q_p). The phi-images of the generators are also used, and for p = 1 mod 3 so is -T'. Local classes are computed by the code's own maps:
   - split: Q_p via w -> zeta, giving (valuation mod 3, discrete log of the residue mod 3);
   - inert: (valuation mod 3, discrete log in F_{p^2});
   - p = 3: (v_pi mod 3, coordinates in U1/U4), using U1^3 = U4 = 1 + 9 O in Q_3(zeta_3).
5. Completeness without Tamagawa numbers. The code also samples the phihat image: the class of y on E(Q_p), on its own Tate model. Under local Tate duality the two images are exact annihilators. Both sampled spans are lower bounds, so they are both exact if and only if dim W_phi + dim W_phihat = dim H^1(Q_p, Z/3), which is 2 for p = 3 or p = 1 mod 3 and 1 otherwise. Any curve failing this would have been marked INCOMPLETE; none failed.
6. Sel^phi is the kernel of the local-condition matrix over F_3. Sel^phihat is rebuilt the same way in Q(S,3). The excess dim Sel^phi + dim Sel^phihat - (r + 1) is therefore recomputed with no use of Cassels' formula.

What is shared with the original: PARI/GP 2.19.1 (`ellisogeny`, `ellordinate`, `elldivpol`), the Velu model of E', the rank r and the generators taken from the input tables, and the same Tate-model construction of E. Not shared: Cassels' ratio, Schaefer's lemma, Tamagawa numbers and the minimal-model scaling. None of these is used here. The phi side, the K-arithmetic, the class maps and the linear algebra are new code.

Inputs: `task2_input.tsv`, which is the 9 named JSONs (label, model, T, rank and generators only) followed by all 228 Task 1 curves. Stored descent outputs are read only by `compare_task2.py`, after the run. The run took 334 s of CPU in total, at most 2.0 s per curve, in 5 parallel chunks (`task2_run.log`). Output: `task2_results.jsonl`. Per-curve table: `task2_results_table.tsv`. Summary: `task2_comparison.json`.

| group | curves | dim Sel^phi match | dim Sel^phihat match | excess match | duality-complete |
|---|---|---|---|---|---|
| named: 1862a1, 201042o1, 308691b1 | 3 | 3 | 3 | 3 | 3 |
| ctrl_* rank 0 (5 with Sha_an = 9, plus 14a1) | 6 | 6 | 6 | 6 | 6 |
| rank-1 controls, splits (0,4) x17 and (1,3) x11 | 28 | 28 | 28 | 28 | 28 |
| family sample (201042o1 is also in it and was compared twice) | 200 | 200 | 200 | 200 | 200 |

Mismatches: none. Errors: none.

The test is not vacuous. In 206 of 237 runs the local conditions cut the minus part of K(S,3) down, and the observed (dim Sel^phihat, dim Sel^phi) splits are (2,1) x107, (3,0) x47, (1,2) x45, (0,4) x17, (1,3) x11, (2,2) x5, (0,3) x4 and (1,0) x1. The excess-2 controls are reproduced with their exact splits.

## Reading

For every curve tested, the directly built Sel^phi (approach (a)) agrees with the Cassels-ratio value. So does the independently rebuilt Sel^phihat, and so does the excess. This independently confirms the Cassels step and the local images on 237 curves: 200 of the 3,827 family curves, all 28 rank-1 controls and the 9 named curves. The other 3,627 family curves were not rerun by this method. The result still depends on PARI's correctness and on the tabulated ranks.

## Files

`make_sample.py`, `task1_input.tsv`, `task1_labels.txt`, `task1_code_copy/`, `task1_results.jsonl`, `task1_run.log`, `compare_task1.py`, `task1_comparison.json`, `sel_phi_direct.py`, `task2_named_input.tsv`, `task2_input.tsv`, `task2_results.jsonl`, `task2_run.log`, `compare_task2.py`, `task2_comparison.json`, `task2_results_table.tsv`, `SHA256SUMS` (written last).

## Correction from the number audit (2026-12-27, paper/NUMBER_AUDIT.md)
- The direct Sel^phi check covered 202 distinct family curves, not 200. The 200-curve sample already contains 201042o1, and 1862a1 and 308691b1 were added as named curves. The count resting on Cassels' formula alone is therefore 3,827 - 202 = 3,625, not 3,627.
- The rank-0 control search (torsion Z/3, analytic Sha 9, N <= 6000) returns seven curves, not five. The two that had not been run, 2709b3 and 5859e1, were run in the audit with the unchanged code. Both give excess 2 with split (3,0); 2709b3 has phi'(0)_N = 3. Outputs: paper/audit/ctrl0_extra_results.jsonl.

## Supersession note (2026-12-27, after the audit correction above)
The 3,625 figure applied while the direct Selmer check covered 202 curves. A later run covers all 3,827 curves of the family (evidence/sha3_direct_selmer_full_2026-12-27/: 0 mismatches, 0 errors, 0 incomplete; recounted from results.jsonl by the main session: 3,827 distinct labels, 0 incomplete, 0 with nonzero direct excess, label set equal to family_list.tsv). The paper's Limitations item was updated accordingly. The direct check still assumes PARI/GP and the tabulated ranks and generators.

# Cassels-Tate pairing on Sha(E')[phihat], Z/3-nonsplit 3-isogeny: implementation, validation, r2_11_630 (2026-12-27)

Status: machine-bounded (PARI/GP 2.19.1). BSD stays OPEN. Sha finiteness is not assumed or claimed. Analytic Sha values quoted are BSD-conditional.

## Verdict
- S1 PASSED, S2 PASSED for the case actually used (E[phi] = Z/3 rational, E[3] Z/3-nonsplit, pairing on Sel^phihat(E') with E'[phihat] = mu_3; van Beek-Fisher (vBF) Section 2.3, Example 4.2).
- S2 NOT done for vBF Example 4.1 (63531c, E[phi] = mu_3): that is the mu_p-nonsplit case (vBF Section 2.2), a different algorithm, not implemented here. Consequently the phi-side Sha (E-side pairing; r2_124_239 reversed; the 28 rank-1 controls) was NOT run.
- S3 DONE: r2_11_630, Sel^phihat(E') = <2,3,5,7>, pairing matrix computed (below). Classes 7 and 5 pair non-trivially: matrix [[0,1],[2,0]] (mod 3), rank 2. Hence Sha(E)[3] = 0 and Sha(E')[3] = Sha(E')[phihat] = (Z/3)^2 (since Sha(E)[phi] = 0 from the earlier descent). Consequence of vBF/Creutz-Miller rank formula dim Sha(E)[3] = dim Sha(E')[phihat] - rank P. This is a computation, with the validation caveats listed under "What is and is not validated".

## Method (own implementation, files in work/)
vBF Definition 1.2 with Sections 1.2, 2.3, 3 (norm equation, Theorem 2.11): <x,y> = sum_v <xi_v, y_v>_v.
Model E: y^2 + A1 xy + A3 y = x^3, S = (0,0) generates ker phi; tan_S = y; the 3-division polynomial / x is an irreducible cubic (L2 = Q(x(T)) pure cubic), M = Q(zeta3, L2), degree 6; sigma in Gal(M/Q(zeta3)) fixed by sigma(T) = T+S; tau fixes L2.
1. Lift of a in Sel^phihat(E'): solve N_{L2/Q}(xi) = a with bnfisnorm (exactly: N(xi) = a, verified), b = sigma(xi)^2 sigma^2(xi). Verified in M by exact cube tests (nfroots) that (a,b) satisfies Theorem 2.9: b^2/tau(b) in M^*3, N_{M/L1}(b) in L1^*3, sigma(b)/(ab) in M^*3 (for every lift used: all PASS).
2. Local point P_v in E(Q_v) with tan_S(P_v) = a * s^3 (p-adic root search, exact y = a s^3), tan_T(P_v) = y - y_T - m (x - x_T) (vBF normalisation; checked to be a homomorphism mod cubes on test points).
3. xi_v: class in L1_w^*/cubes (L1 = Q(zeta3)) with b / tan_T(P_v) = xi_v * cube in M_w. Found by brute force over all classes (9 classes tame, 81 at p=3) with cube tests via ideallog modulo w^k (k = 1 tame, 2 e_w + 2 at 3). Where M_w/L1_w is a proper extension the solution is non-unique (kernel); the program lists all solutions and checks they give the same pairing (0 disagreements in all runs: raw/xi_solution_multiplicity.out).
4. <xi_v, y_v> = (1/[L_w:Q_p]) Ind_zeta (xi_v, y_v)_{L1,w}; tame symbol by formula; at p=3 by vBF table (9) in the basis lambda, eta1, eta2, eta3 (class coordinates found by the same cube test). Infinite place: p odd, no contribution.
5. Sum over S = primes dividing 3*A3*disc(E) union all primes below prime ideals where v_w(b) is not 0 mod 3 (always inside S in the runs). Check primes outside S give 0 (below).
Overall sign (zeta vs zeta^2, T vs -T) is a convention (vBF Remark 1.4); not fixed; rank and kernel do not depend on it.
Input to gp: only A1, A3, the primes, the Selmer generators. The paper's matrix appears only in test scripts as comparison data.

## S1: 24060f (vBF Example 4.2), data reproduced
E: y^2 = x^3 + (x+15)^2, S = (0,15) -> Tate model A1 = 2, A3 = 30 (E': [2,0,30,-300,-6540]). Descent tool (read-only import), result: S = {2,3,5,401}, dim Sel^phihat(E') = 3, 27 classes = <2,3,5> (401 excluded: image at 401 trivial), dim Sel^phi(E) = 0 (paper: Sel^phi(E) = {1}, Sel^phihat(E') = <2,3,5>). Local images at 2,3,5,401 have dims 1,2,1,0. E[3] Z/3-nonsplit: cubic factor 3x^3+4x^2+180x+2700 (polredbest gives x^3 - 802, the cube root of 802 as in the paper), M disc -11170207411632.

## S2: 24060f pairing vs the published matrix (raw/24060f_vs_paper_local_and_global.out)
Computed global matrix on <2,3,5> (rows x, columns y): [[0,2,1],[1,0,2],[2,1,0]]; vBF (31) prints [[0,1,2],[2,0,1],[1,2,0]]. Equal up to the overall sign. Local matrices (mod 3): p=2 [[2,0,0],[0,0,0],[0,0,0]] , p=3 [[1,2,2],[1,0,2],[2,1,1]], p=5 [[0,0,2],[0,0,0],[0,0,2]], p=401 zero; each is exactly minus the corresponding matrix of the paper (their p=2 [[1,0,0],..], p=3 [[2,1,1],[2,0,1],[1,2,2]], p=5 [[0,0,1],[0,0,0],[0,0,1]]). Rank 2: consistent with the paper's conclusion Sha(E)[3] = 0, Sha(E')[3] = (Z/3)^2.

Battery (raw/24060f_battery.out): 51 PASS, 0 FAIL: Theorem 2.9 conditions for lifts; alternating (diagonal 0, antisymmetric); lift multiplied by L2 units (norm 1) and squares: same matrix; choice of local point (4 choices) and of prime of M above p (3): same matrix; bilinearity in both arguments with independently lifted composite classes 6,10,15,30,4,9,12,18,20,36,45,50 (row and column predictions exact); choice of root of the cubic (3 choices) with y_T sign: same matrix for one sign, negated for T -> -T (convention only); local terms at 10 primes outside S (7,11,...,41): all zero.

## S2 controls
a) Mutation sensitivity on r2_11_630 (raw/mutation_sensitivity.out): wrong local point class, dropping the p=3 term, rescaling tan_T by 2, using sigma' with sigma'(T) = T-S: each makes the matrix non-alternating or makes the point-class rows non-zero. The tests are sensitive to these errors.
b) Classes from points must lie in the kernel. r2_11_630 and the 7 other rank-2 curves with (dim Sel^phi, dim Sel^phihat) = (1,4): the two rows and columns of the basis classes coming from E(Q) are exactly 0 on all 8 curves (raw/rank2_controls_phihat_pairing.jsonl).
c) Trivial Sha: 7 curves of the family with excess 0 (34020n1, 26730r1, 37422bm1, 45738ct2 with rank 2, Sel^phihat dim 3; 240426e2, 201042o1, 250604a1 with rank 3, dim 2): the full matrix is 0 (raw/family_excess0_pairing.jsonl). Three more attempted (28350bg1, 117612w1, 44550do1): my norm-equation step (bnfisnorm) did not return an exact solution (error or no termination); not run, not counted, not a negative result for the pairing.
d) Prediction (BSD-conditional: Sha_an(E') = 9, Sha_an(E) = 1 on these 8): pairing on Sha(E')[phihat] = (Z/3)^2 should be non-degenerate. Result 8/8: 2x2 block on the two Sha representatives has rank 2 (r2_73_1260, r2_29_1610, r2_17_1932, r2_29_462, r2_47_1155, r2_16_546, r2_38_1638, r2_11_630). This is consistent with the oracle; it is not independent of the conditional analytic values.
e) The 28 rank-1 controls (Sha_an = 9): NOT testable with this code. 17 have Sel^phihat = 0; 11 have dim Sel^phihat = 1 (a point class, 1x1 alternating form = 0 automatically). Their Sha sits on the phi-side (needs the E-side pairing = vBF Section 2.2).

## S3: r2_11_630
E: y^2 + 11xy + 630y = x^3, N = 2*3*5*7*15679, T = (0,0), rank 2, generators P1 = (-105/4,-525/8), P2 = (-28,-224) (y-classes 3*5^2*7 and 2^2*7 in Q^*/Q^*3). L2 = Q(cuberoot 15679), M = L2(zeta3), disc(M) = -3^3 15679^4.
Matrix on Sel^phihat(E') = <2,3,5,7> (rows x, columns y, entries in Z/3, global sign convention as above):

|   | 2 | 3 | 5 | 7 |
|---|---|---|---|---|
| 2 | 0 | 1 | 1 | 0 |
| 3 | 2 | 0 | 2 | 2 |
| 5 | 2 | 1 | 0 | 2 |
| 7 | 0 | 1 | 1 | 0 |

Alternating, rank 2. Local terms (raw/r2_11_630_matrix_with_local_terms.out): p=2, 3, 5, 7 nonzero; p=15679 zero (classes 2,3,5,7 are cubes there). Left and right kernel contain the point classes 3*5^2*7 and 2^2*7 (exactly the image of E(Q)), as required. In the basis (7, 5, 525, 28): Sha block on classes 7,5 = [[0,1],[2,0]], <7,5> = 1 (or 2 with the opposite sign convention), non-zero, rank 2; remaining rows/columns 0. Battery (raw/r2_11_630_battery.out): 42 PASS, 0 FAIL (same tests as above, with the point-class kernel test).
Meaning: P restricted to Sha(E')[phihat] = <5,7> is non-degenerate, so phi(Sha(E)[3]) = radical = 0; with Sha(E)[phi] = 0 (earlier descent) Sha(E)[3] = 0, dim Sel^3(E) = 3 (not 5); Sha(E')[3] = (Z/3)^2. Rank 0 (Sha(E)[3] = (Z/3)^2) is excluded by this computation. Consistent with Sha_an(E) = 1, Sha_an(E') = 9. The earlier tame-Hilbert argument "pairing necessarily zero" is contradicted: the real local terms are non-zero at 2,3,5,7.

## What is and is not validated
Validated: reproduction of vBF Example 4.2 (global matrix and all three local matrices up to the overall sign) plus properties (alternating, bilinear, independent of lift/point/prime/T-root up to sign, zero outside S), vanishing on point classes (8 + 7 curves), sensitivity to errors (4 mutants), 8/8 agreement with the BSD-conditional prediction.
Not validated / limits: only one published matrix was reproduced (Example 4.1 and 4.3 not done). Local points are found by search (heuristic existence, each found point is exact); cube tests use the ideallog criterion (rigorous for the completions at the stated moduli); bnfinit/bnfisnorm assume GRH-level bnf but every norm solution and the Theorem 2.9 conditions are verified exactly. The E-side pairing (phi-side Sha, r2_124_239 reversed) is not computed. The result concerns Sha(E)[3], a 3-torsion statement; it does not prove Sha finite or BSD for r2_11_630.

## Files
work/ct_setup.gp (library), work/ct_battery.gp (tests), work/t*.gp, drive_controls.py, drive_family.py, t13_mut.py (scripts), raw/ (outputs), SHA256SUMS.
Reproduce: cd work; gp -q t12_24060f.gp; gp -q t12_r2.gp; python3.14 drive_controls.py r2_11_630 ...; gp -q t11_r2.gp.

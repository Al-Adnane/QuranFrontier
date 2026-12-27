# Explicit 3-coverings (torsors) for Sha(E)[phi] of r2_124_239 (2026-12-27)

Curve: E: y^2 + 124xy + 239y = x^3, N = 64,877,267 = 7*13*19*157*239, T = (0,0) of order 3, rank 2,
Delta(E) = 7^2 * 13 * 19 * 157 * 239^3 (3 is a prime of good reduction), phi: E -> E' = E/<T>.
Status: machine-bounded computation (PARI/GP, Sage 10.9, python3.14, C). BSD remains OPEN. "Sha(E)[phi] = (Z/3)^2" below means
Sel^phi / image, computed here; the analytic Sha = 9 is BSD-conditional and is not used. Nothing here proves Sha finite or BSD.

## 1. Verdict on the existing OUTBOX certificate: WRONG

`research/ops/outbox/torsor_certificate_r2_124_239.md` gives  -5/7 X^3 + 3/7 Y^3 + 7 Z^3 - 124 XYZ = 0  (x7: -5X^3+3Y^3+49Z^3-868XYZ).
Checked in `code/step12_outbox_check.py` (output `out/step12_outbox_check.out`):
- Its Jacobian is NOT E: the j-invariant differs (c4,c6 = 567509920096, -427938976987117624; j(E) = 13095878666312447840124928/25940980578149 is not matched).
- The "points mod p" in the table are not zeros: F(0,0,1) = 49, which is nonzero mod 2, 3 and 5; F(0,1,1) = 52 is nonzero mod 7.
- It is not locally soluble at 7 (exhaustive p-adic tree empty); so it is not even a Selmer element.
- Cause: the K-class (-5/7 + 3/7 w) was pasted in as coefficients of a Hesse form. A class of the minus part of K*/K*^3 must be
  descended to Q (Galois descent along the eigen-decomposition of translation by T), which this was not. The "local solubility by construction"
  claim and the p = 13,19,157,239 "heuristic" rows are void. (The sister file for r2_11_630 uses the same construction and should be considered unverified/suspect; I did not examine it.)

## 2. Correct construction

Sel^phi(E) lies in H^1(Q, E[phi]) = H^1(Q, Z/3) = minus part of K*/K*^3, K = Q(zeta_3). A class gives a torsor C under E (Jacobian E) with C -> E' of degree 3;
the fibre over O' is a rational degree-3 divisor, so C has a plane-cubic model over Q.
1. Embed E by L(O + T + 2T) = <1, y/x, (y+a1 x+a3)/x>, i.e. coordinates (X,Y,Z) = (1, y/x, (y+124x+239)/x):
   E: 239 X^3 + 124 XYZ + Y^2 Z - Y Z^2 = 0 (`out/step1_embedding.out`; on-curve and M^3 = I checked on 48 points). Its c4,c6 equal those of E exactly (`out/step3_invariants.out`).
2. Translation by T acts by M = [[1,0,0],[-124,-1,1],[0,-1,0]] (v(P+T) = M v(P), verified exactly on 48 points). Diagonalising over K gives the Hesse form
   a X^3 + b (W^3 + V^3) + d XWV with a = -1900171/27, b = -1906624/27 = -124^3/27, d = 1906624/9 (`out/step2_hesse.out`; 1900171 = 124^3 - 27*239).
3. Twisting (W, V) -> (lambda w, conj(lambda) w-bar) with lambda^3 = u, N(u) = n^3 gives the Q-cubic in (X, s, t), w = s + t*zeta:
   `a X^3 + b Tr_{K/Q}(u w^3) + d n X N(w)`, N(w) = s^2 - st + t^2. After X -> 124X and removing the content:
   G_u = -(124^3-27*239) X^3 - Tr(u w^3) + 372 n X N(w) (then divided by its content); see `build_cubic_min` in `code/torsor_build.sage`. The integer coefficients are listed below.

### The two generators (K-values from phi_side_classes.jsonl)
Class vectors are in the basis (zeta, pi7/pi7bar, pi13/pi13bar, pi19/pi19bar, pi157/pi157bar) with pi7 = 1+3 zeta, pi13 = 1+4 zeta, pi19 = 2+5 zeta, pi157 = 1+13 zeta.
The K-value -5/7+(3/7)w is cube-equivalent to (0,2,0,0,0) and -8/13-(15/13)w to (1,0,2,0,0) (`out/step4_classes.out`, exact cube test in K). The exponent vectors stored in the JSON
([1,1,0,0,0], [2,0,1,0,0]) refer to the generating code's own choice of prime elements and are not used; the K-values are.

Monomials in the order X^3, X^2s, X^2t, Xs^2, Xst, Xt^2, s^3, s^2t, st^2, t^3 (coordinates (X : s : t)):

- **C1 (class [-5/7 + (3/7)w], representative u' = 7 + 21 zeta, n = 7):**
  `-271453 X^3 + 372 X (s^2 - st + t^2) + s^3 + 12 s^2 t - 15 s t^2 + t^3 = 0`
- **C2 (class [-8/13 - (15/13)w], representative u' = -52 - 39 zeta, n = 13):**
  `-146167 X^3 + 372 X (s^2 - st + t^2) + 5 s^3 - 21 s^2 t + 6 s t^2 + 5 t^3 = 0`

(The invariants are integral and the discriminant of each is 3^24 * 7^2 * 13 * 19 * 157 * 239^3. The model is non-minimal at 3 only, by the factor 9^12 = 3^24.)

## 3. Jacobian = E (verified exactly)
Aronhold invariants S, T implemented with Fractions in `code/cubic_invariants.py` (formulas of Sturmfels, ported by hand), c4 = -1296 S, c6 = 5832 T.
Tests (`code/test_invariants.py`, `out/test_invariants.out`): Hesse values S = m - m^4, T = 1 - 20m^3 - 8m^6; exact covariance S -> det^4 S, T -> det^6 T on 25 random cubics with random rational matrices;
c4,c6 equal the Weierstrass c4,c6 on 5 cubics with a rational flex, including E itself.
Result: for C1, C2 (and all 243 minus-part S-classes, `out/step10_jacobian_all.out`) c4 = 9^4 c4(E), c6 = 9^6 c6(E), Delta = 9^12 Delta(E): a Q-isomorphism with scaling 9, so Jac(C) ~ E over Q.
`code/test_disc_smooth.sage`: Delta(F) is an integer and p | Delta(F) iff F mod p is singular, tested on 1200 (random cubic, p in {2,3,5,7}) pairs, 0 mismatches (449 singular cases).

## 4. Local solubility at every place (C1 and C2)
- Real place: a real ternary cubic always has a real zero (cubic in one variable); explicit: C1 (0:1:14.1467...), C2 (0:1:-2.81698...).
- Bad primes of the model are exactly p in {3, 7, 13, 19, 157, 239} (primes dividing Delta of any of the 243 coverings: `out/step10_jacobian_all.out`). I also tested p = 2.
- p not dividing Delta(G): G is smooth mod p, a smooth genus-one curve over F_p has a point since #C(F_p) >= (sqrt(p) - 1)^2 > 0, and Hensel lifts it. (The equivalence p | Delta <=> singular mod p was tested as above; this uses the Hasse-Weil bound.)
- p = 2, 3, 7, 13, 19, 157, 239: explicit p-adic points in `out/step8_certificates.out` / `.json` (integer representatives P with exact valuations v(F(P)) and v(grad), chart, Hensel criterion v(F) > 2 v(grad) checked, and for smooth reductions a Newton-lifted point with v(F(P)) >= 40).
  Results: every place is soluble, for both C1 and C2. Example: p = 3: C1 (1:2:2) with v3(F) = 5 > 2*2 = 2 v3(grad); C2 (1:1:7), v3(F) = 6 > 4. All other primes: a smooth point mod p lifted.
The solubility routine (`code/localsol.py`, `code/test_localsol.py`) is an exhaustive residue-tree search with the multivariable Hensel criterion; an empty frontier proves insolubility (used as a negative control: x^3+7y^3+49z^3 insoluble at 3 and 7, etc.).

## 5. Dictionary check: the cubic really encodes the class (independent computations)
- Selmer group recomputed from the coverings: all 3^5 = 243 minus-part classes supported on S were built and tested at p in {2,3,7,13,19,157,239} (`code/step5b_selmer_parallel.py`, `out/step5b.out`, 0 undetermined):
  **exactly 81 = 3^4 are locally soluble everywhere**, a subgroup; this reproduces dim Sel^phi = 4 of the direct Selmer record (`direct_selmer/results.jsonl`) the 162 other classes all fail at exactly p = 3 and p = 239 (insoluble there), at no other place.
- Kummer image of E'(Q): E'(Q) has rank 2 (ellrank), saturated generators H1 = (-363, 29530), H2 = (1835, 21837) (PARI ellsaturation at 3; regulator ratio with phi(E(Q)) = 81, index 9).
  The class of Q' is u(Q') = (sum_i zeta^i y(P_i)/x(P_i))^3 for the fibre phi^{-1}(Q') = {P_i} (300-digit arithmetic, `code/step6_kummer_phi.gp`). Checks: phi(E(Q)) maps to the trivial class (cube); H1, H2 give independent classes (1,2,1,0,1), (1,1,0,1,1); the image I has 9 elements and I is contained in the soluble set.
- The group generated by I, C1's and C2's classes has 81 elements and **equals** the set of 81 locally soluble classes (`out/step11_compare.out`). Hence Sel^phi/I = 9 cosets: **Sha(E)[phi] has order 9 = (Z/3)^2** (the stored "dim Sha(E)[phi] = 2" is reproduced from the coverings). C1 and C2 are not in I and are independent mod I.
- Positive control for the twist formula: all 9 torsors of the image I have small rational points (height <= 2, e.g. (1:-1:0) on the class (1,1,0,1,1)), and the trivial class has (0:1:-1); none of the other 234 classes has a point of height <= 3000 (`out/step9_points_H3000.out`).
- Not in the image of E(Q): the E(Q) Kummer map (y in Q*/Q*^3, stored G0_y = 57121 = 239^2) lives on the phihat side and cannot meet the minus part of K*/K*^3; the relevant image for Sel^phi is that of E'(Q), shown above to miss C1, C2 (and all 72 classes of Sel^phi \ I).

## 6. Global non-solubility evidence (evidence only, not a proof)
Search over primitive integer triples with |X|, |s|, |t| <= 20000 (`code/ptsearch.c`, exact __int128 verification; for each (X,s) the cubic in t is solved in long double and integers near the roots are tested exactly):
C1: 0 points; C2: 0 points (`out/ptsearch_rep1_H20000.out`, `out/ptsearch_rep2_H20000.out`). All 72 classes of Sel^phi \ I: 0 points with height <= 3000.
The bound is 2*10^4, not 10^5 (the machine was at load > 30). Absence of small points is consistent with, but does not prove, that C1, C2 have no rational points; the nontriviality of the class rests on
(i) the class not lying in the Kummer image I of E'(Q) (rigorous modulo the correctness of the dictionary), which is equivalent to C having no rational point.

## 7. What is verified and what is not
Verified (computationally, exact arithmetic unless stated): the equations; Jacobian isomorphic to E over Q; local solubility at R, 2, 3, 7, 13, 19, 157, 239 with explicit points and Hensel valuations, and at all other primes by smooth reduction; Sel^phi (81 classes) recomputed from the coverings and matched with I + <C1, C2>; |Sha(E)[phi]| = 9 as Sel^phi/I.
Not proved: (a) a written proof that the construction sends the Selmer class u to the covering C_u of that exact class (the derivation is standard Galois descent and is cross-validated by the trivial class, the 9 image classes (which carry rational points) and the Selmer group match, but the cube-class/inverse convention u vs u^-1 was not pinned down; since the groups are closed under inversion this does not affect the conclusions);
(b) saturation of E'(Q) beyond 3 and the rank of E'(Q) rely on PARI ellrank/ellsaturation (index prime to 3 irrelevant here); (c) the Hasse-Weil / smooth-reduction argument for good primes is a standard argument, not machine-proved; (d) no rigorous proof that C1, C2 have no rational point (only the Kummer-image argument above and the bounded search); (e) analytic Sha = 9 and Sha finiteness are BSD-conditional and untouched. BSD remains OPEN.

## Files
code/ (cubic_invariants.py, test_invariants.py, test_disc_smooth.sage, localsol.py, test_localsol.py, torsor_build.sage, step1..step12, ptsearch.c); out/ (all raw outputs; `step5_selmer.*` and the empty `ptsearch_*_H30000.out` are superseded runs that I killed (machine load), kept for the record); DOWNLOADS.md (nothing downloaded).

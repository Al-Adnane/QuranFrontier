# Explicit everywhere-locally-soluble 3-coverings (torsors) for Sha(E)[phi] of r2_155_1331 (2026-12-27)

Curve: `y^2 + 155*x*y + 1331*y = x^3`, a-invariants [155, 0, 1331, 0, 0], T = (0,0) of order 3, phi: E -> E' = E/<T>.
c4(E) = 572249305, c6(E) = -13689194478301, Delta(E) = 8695964891651158 = 2 * 11^9 * 19 * 37 * 43 * 61.
Status: machine-bounded computation (Python 3 with exact `fractions.Fraction` arithmetic; Sage 10.9 only for the cube tests in K; PARI/local routines reused from the existing 124_239 artifact). BSD remains OPEN. "Sha(E)[phi] = (Z/3)^2" below means Sel^phi / image, computed from the explicit coverings; the analytic Sha is not used. Nothing here proves Sha finite or BSD.

## 0. Summary of requirements

| requirement | status |
|---|---|
| 2 stored minus-part K(S,3) class representatives obtained and exact-classified in K | PASS |
| 2 explicit plane cubics constructed | PASS |
| Jacobian is E over Q (exact c4,c6 ratios = mu^4,mu^6) | PASS (mu = 9) |
| Local solubility at all bad primes and the real place | PASS |
| Selmer dictionary (all classes scanned; no undetermined) | PASS (81 of 243 locally soluble) |
| Representatives outside Kummer image and independent mod image | PASS |
| **overall** | **PASS** |

## 1. Minus-part K(S,3) class representatives

K = Q(zeta_3), zeta^2 = -1 - zeta. Basis of the minus part (source `sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl`): `['w', 'pi19/conj', 'pi37/conj', 'pi43/conj', 'pi61/conj']`. In this convention a class vector `(e0, e7, ...)` has representative
`u' = zeta^e0 * prod_p pi_p^e * conj(pi_p)^(3-e)` with `N(u') = prod_p p^3` over nonzero `e` (cube-equivalent to `zeta^e0 * prod_p (pi_p/conj(pi_p))^e`); `n = prod p`.

- **rep 1**: K-value `-5/19 + (-21/19)*zeta`; exact class vector `[1, 2, 0, 0, 0]`; stored source exponents `[2, 1, 0, 0, 0]` (DO NOT match the K-value class).
- **rep 2**: K-value `40/37 + (33/37)*zeta`; exact class vector `[2, 0, 2, 0, 0]`; stored source exponents `[0, 0, 1, 0, 0]` (DO NOT match the K-value class).

The K-value is authoritative (the same convention note is in `../sha3_torsor_r2_124_239_2026-12-27/RESULT.md`): the stored exponent vectors in the source file use the generating code's own prime elements, so for some representatives they differ from the class vector in the basis above. All cube tests were done exactly in K with Sage (`code/classify_K.sage`, output `out/classify.json`).

Note: the earlier part-1 manifest marked r2_155_1331/r2_174_1009 blocked because the minus-part K-values were not present in the part-1 files. The part-2 direct-Selmer artifacts (`sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl`) supply both K-values; they are used here.

## 2. Cubics

For `E: y^2 + a1*x*y + a3*y = x^3`, `T=(0,0)`, embedding by L(O+T+2T) = <1, y/x, (y+a1*x+a3)/x>, diagonalising translation by T over K and twisting gives (coordinates (X:s:t), w = s + t*zeta, N(w)=s^2-st+t^2):

```
G_u(X,s,t) = -(a1^3 - 27*a3) X^3 - Tr_{K/Q}(u w^3) + 3*a1*n*X*N(w)
```

Monomial order `(X^3, X^2s, X^2t, Xs^2, Xst, Xt^2, s^3, s^2t, st^2, t^3)`:

### C1 (class [1, 2, 0, 0, 0], u = ['-95', '-57'], n = 19)

`-194102*X^3 +465*X*s^2 -465*X*s*t +465*X*t^2 +7*s^3 -24*s^2*t +3*s*t^2 +7*t^3 = 0`

Coefficients: `[-194102, 0, 0, 465, -465, 465, 7, -24, 3, 7]`

c4 = 3754527690105, c6 = -7274999202742761741, mu = 9, c4/c4(E) = 6561 = mu^4, c6/c6(E) = 531441 = mu^6.
Delta(C) = 2455997333604085940686894998 = 2 * 3^24 * 11^9 * 19 * 37 * 43 * 61; Delta(C)/Delta(E) = mu^12. **Jac(C) is isomorphic to E over Q: True.**

### C2 (class [2, 0, 2, 0, 0], u = ['148', '-111'], n = 37)

`-99674*X^3 +465*X*s^2 -465*X*s*t +465*X*t^2 -11*s^3 +3*s^2*t +30*s*t^2 -11*t^3 = 0`

Coefficients: `[-99674, 0, 0, 465, -465, 465, -11, 3, 30, -11]`

c4 = 3754527690105, c6 = -7274999202742761741, mu = 9, c4/c4(E) = 6561 = mu^4, c6/c6(E) = 531441 = mu^6.
Delta(C) = 2455997333604085940686894998 = 2 * 3^24 * 11^9 * 19 * 37 * 43 * 61; Delta(C)/Delta(E) = mu^12. **Jac(C) is isomorphic to E over Q: True.**

The generalized builder was regression-tested against the two previously verified r2_124_239 cubics (`code/test_builder_regression.py`, `out/regression_124_239.out`: exact coefficient match, mu=9, Jacobian OK).

## 3. Local solubility at every place

The bad primes of each model are exactly the primes dividing its discriminant: `[2, 3, 11, 19, 37, 43, 61]` (same set for both cubics). For every other prime p the reduction is smooth; a smooth genus-one curve over F_p has a point since #C(F_p) >= (sqrt(p)-1)^2 > 0 by Hasse-Weil, and Hensel lifts it. Explicit computations at every prime in the union (all bad primes; p=2 is included as an extra check when it is good) and at the real place:

### C1

| place | status | method | explicit point / Hensel data |
|---|---|---|---|
| 2 | soluble | smooth mod 2, Newton lift | residue (1 : 0 : 1) smooth mod 2; lifted point has v_2(F) = 42, v_2(grad) = 0, Hensel ok: True |
| 3 | soluble | Hensel valuation criterion v(F)>2v(grad) | P = [1, 3, 2]; v_3(F) = 6, v_3(grad) = 2, v_F > 2*v_grad: True |
| 11 | soluble | smooth mod 11, Newton lift | residue (1 : 0 : 3) smooth mod 11; lifted point has v_11(F) = 41, v_11(grad) = 0, Hensel ok: True |
| 19 | soluble | smooth mod 19, Newton lift | residue (1 : 0 : 5) smooth mod 19; lifted point has v_19(F) = 40, v_19(grad) = 0, Hensel ok: True |
| 37 | soluble | smooth mod 37, Newton lift | residue (1 : 0 : 34) smooth mod 37; lifted point has v_37(F) = 40, v_37(grad) = 0, Hensel ok: True |
| 43 | soluble | smooth mod 43, Newton lift | residue (1 : 0 : 38) smooth mod 43; lifted point has v_43(F) = 40, v_43(grad) = 0, Hensel ok: True |
| 61 | soluble | smooth mod 61, Newton lift | residue (1 : 0 : 12) smooth mod 61; lifted point has v_61(F) = 40, v_61(grad) = 0, Hensel ok: True |
| R | soluble | F(0:1:t) has a real root | t = -2.19664048254 (point (0:1:-2.19664048254)); all real roots: [-2.196640482538, 1.455240631295, 0.312828422671] |

Full p-adic points (integer representatives) are in `out/verification.json` under `torsors[i].places`.

### C2

| place | status | method | explicit point / Hensel data |
|---|---|---|---|
| 2 | soluble | smooth mod 2, Newton lift | residue (1 : 0 : 1) smooth mod 2; lifted point has v_2(F) = 40, v_2(grad) = 0, Hensel ok: True |
| 3 | soluble | Hensel valuation criterion v(F)>2v(grad) | P = [1, 0, 5]; v_3(F) = 5, v_3(grad) = 2, v_F > 2*v_grad: True |
| 11 | soluble | smooth mod 11, Newton lift | residue (1 : 0 : 1) smooth mod 11; lifted point has v_11(F) = 40, v_11(grad) = 0, Hensel ok: True |
| 19 | soluble | smooth mod 19, Newton lift | residue (1 : 0 : 6) smooth mod 19; lifted point has v_19(F) = 40, v_19(grad) = 0, Hensel ok: True |
| 37 | soluble | smooth mod 37, Newton lift | residue (1 : 0 : 2) smooth mod 37; lifted point has v_37(F) = 40, v_37(grad) = 0, Hensel ok: True |
| 43 | soluble | smooth mod 43, Newton lift | residue (1 : 0 : 11) smooth mod 43; lifted point has v_43(F) = 40, v_43(grad) = 0, Hensel ok: True |
| 61 | soluble | smooth mod 61, Newton lift | residue (1 : 0 : 9) smooth mod 61; lifted point has v_61(F) = 40, v_61(grad) = 0, Hensel ok: True |
| R | soluble | F(0:1:t) has a real root | t = 2.69049450174 (point (0:1:2.69049450174)); all real roots: [2.690494501743, -0.591542888172, 0.628321113702] |

Full p-adic points (integer representatives) are in `out/verification.json` under `torsors[i].places`.

The local solubility search in `code/localsol.py` is the same exhaustive residue-tree search with the multivariable Hensel criterion reused from the 124_239 artifact. An empty frontier proves insolubility; here every tested place is explicitly soluble. For p=3 the reduction is singular in all three curves, but the valuation Hensel criterion succeeds at explicit small points (table above) - the reduction being singular is not an obstruction.

## 4. Selmer dictionary and independence

- All `3^5 = 243` minus-part class vectors in the chosen basis were built and tested at the primes `[11, 19, 37, 43, 61, 3, 2]` (which contain all primes dividing the discriminant of any class; union of disc primes `[2, 3, 11, 19, 37, 43, 61]`).
- Exactly **81 = 3^4** classes are locally soluble everywhere; the set is a subgroup: **True**; classes undetermined: **0**.
- Kummer image I of E'(Q) from the stored classes `Gp_alpha_classes` (independently cube-classified in K by `code/classify_K.sage`) has **9 = 3^2** elements; its generators in class-vector coordinates are `[[1, 0, 1, 0, 2], [2, 0, 2, 0, 1], [2, 1, 2, 2, 0]]`.
- Representatives' classes `[[1, 2, 0, 0, 0], [2, 0, 2, 0, 0]]`: in Selmer: [True, True]; in image: [False, False]; rep2 independent of rep1 modulo image: **True**.
- The subgroup generated by I and the two representatives has **81** elements and equals the locally soluble set: **True**.
- Therefore Sel^phi / I has order **9 = (Z/3)^2**, i.e. dim Sha(E)[phi] = 2 as a computed quotient from the explicit coverings. (The stored direct-Selmer record gives dim Sel^phi = 4, dim image E'/phiE = 2, dim Sha(E)[phi] = 2, rank = 2, torsion orders [3, 3]; matching.)

The dictionary check is the same as in the 124_239 artifact: the trivial class, the image classes and the Selmer set match, and the covering construction is the standard Galois descent along the eigen-decomposition of translation by T. The cube-class identification was recomputed independently in Sage for this curve.

## 5. What is verified and what is not

Verified (exact arithmetic unless stated): the two cubic equations; Jac(C) is isomorphic to E over Q via exact c4 = 9^4*c4(E), c6 = 9^6*c6(E) (mu=9); discriminant factorization; local solubility at R and every prime dividing any discriminant (plus 2), with explicit points and Hensel valuations; the full 3^d minus-part Selmer set and its match with image I + <C1,C2>; independence of the two representatives modulo I.

Not proved: (a) the written proof that the descent construction sends a class u to the covering C_u of that exact class is standard Galois descent but is cross-validated computationally rather than proved line-by-line here (as in 124_239); (b) rank/saturation of E'(Q) and the stored Kummer classes come from the existing direct-Selmer/sha_side pipeline, not re-proved in this folder; (c) the Hasse-Weil/smooth-reduction argument for good primes is standard, not machine-proved; (d) no rational point search was run and no rigorous proof that the torsors have no rational point is claimed beyond "class not in the Kummer image of E'(Q)" (rigorous modulo the dictionary); (e) analytic Sha, Sha finiteness and BSD are open.

## 6. Files and commands

Code: `code/torsor_build.py` (general class_rep + cubic builder, pure Python), `code/cubic_invariants.py`, `code/localsol.py` (copied from the 124_239 artifact), `code/local_cert.py` (cube-line insolubility certificate), `code/classify_K.sage` (exact cube classes/image in K), `code/prepare_inputs.py`, `code/run_verify.py`, `code/test_builder_regression.py`, `code/write_result.py`.

Outputs: `out/input_classes.json` (source representatives/alphas), `out/classify.json` (K-classification), `out/verification.json` (machine-readable classes, equations, local points/status, Jacobian checks, Selmer scan, caveats, commands), `out/regression_124_239.out`, this `RESULT.md`.

Commands:
```
cd sha3_torsor_r2_155_1331_2026-12-27
python3 code/prepare_inputs.py
/Users/mac/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage code/classify_K.sage
python3 code/run_verify.py
python3 code/test_builder_regression.py > out/regression_124_239.out
python3 code/write_result.py
```

Verification JSON digest: `d310a9c7e22442f17ea652730dfea4987d7c954e100305a934c0bf47676f2550`


# Explicit everywhere-locally-soluble 3-coverings (torsors) for Sha(E)[phi] of r2_174_1009 (2026-12-27)

Curve: `y^2 + 174*x*y + 1009*y = x^3`, a-invariants [174, 0, 1009, 0, 0], T = (0,0) of order 3, phi: E -> E' = E/<T>.
c4(E) = 912422592, c6(E) = -27560941066296, Delta(E) = 5383559417312349 = 3^6 * 7 * 13 * 79 * 1009^3.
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

K = Q(zeta_3), zeta^2 = -1 - zeta. Basis of the minus part (source `sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl`): `['w', 'pi7/conj', 'pi13/conj', 'pi79/conj', 'pi1009/conj']`. In this convention a class vector `(e0, e7, ...)` has representative
`u' = zeta^e0 * prod_p pi_p^e * conj(pi_p)^(3-e)` with `N(u') = prod_p p^3` over nonzero `e` (cube-equivalent to `zeta^e0 * prod_p (pi_p/conj(pi_p))^e`); `n = prod p`.

- **rep 1**: K-value `0 + (1)*zeta`; exact class vector `[1, 0, 0, 0, 0]`; stored source exponents `[1, 0, 0, 0, 0]` (match the K-value class).
- **rep 2**: K-value `15/13 + (7/13)*zeta`; exact class vector `[2, 0, 2, 0, 0]`; stored source exponents `[0, 0, 1, 0, 0]` (DO NOT match the K-value class).

The K-value is authoritative (the same convention note is in `../sha3_torsor_r2_124_239_2026-12-27/RESULT.md`): the stored exponent vectors in the source file use the generating code's own prime elements, so for some representatives they differ from the class vector in the basis above. All cube tests were done exactly in K with Sage (`code/classify_K.sage`, output `out/classify.json`).

Note: the earlier part-1 manifest marked r2_155_1331/r2_174_1009 blocked because the minus-part K-values were not present in the part-1 files. The part-2 direct-Selmer artifacts (`sha3_rank2_part2_direct_2026-12-27/direct_selmer/phi_side_classes.jsonl`) supply both K-values; they are used here.

At p = 1009 (split, p | a3), every minus-part class with a nonzero `pi1009/conj` exponent has reduction `c*X^3`; a successive cube-line reduction forces three independent linear forms `X, s-r*t, t` modulo 1009 to vanish, so all projective coordinates would be divisible by 1009 (infinite descent). These 162 classes are therefore locally insoluble at 1009 (`code/local_cert.py`, certificate count in JSON). The 81 classes with exponent 0 at `pi1009/conj` are the Selmer set.

## 2. Cubics

For `E: y^2 + a1*x*y + a3*y = x^3`, `T=(0,0)`, embedding by L(O+T+2T) = <1, y/x, (y+a1*x+a3)/x>, diagonalising translation by T over K and twisting gives (coordinates (X:s:t), w = s + t*zeta, N(w)=s^2-st+t^2):

```
G_u(X,s,t) = -(a1^3 - 27*a3) X^3 - Tr_{K/Q}(u w^3) + 3*a1*n*X*N(w)
```

Monomial order `(X^3, X^2s, X^2t, Xs^2, Xst, Xt^2, s^3, s^2t, st^2, t^3)`:

### C1 (class [1, 0, 0, 0, 0], u = ['0', '1'], n = 1)

`-5240781*X^3 +522*X*s^2 -522*X*s*t +522*X*t^2 +1*s^3 +3*s^2*t -6*s*t^2 +1*t^3 = 0`

Coefficients: `[-5240781, 0, 0, 522, -522, 522, 1, 3, -6, 1]`

c4 = 5986404626112, c6 = -14647014081213412536, mu = 9, c4/c4(E) = 6561 = mu^4, c6/c6(E) = 531441 = mu^6.
Delta(C) = 1520476190849449174867303869 = 3^30 * 7 * 13 * 79 * 1009^3; Delta(C)/Delta(E) = mu^12. **Jac(C) is isomorphic to E over Q: True.**

### C2 (class [2, 0, 2, 0, 0], u = ['39', '-13'], n = 13)

`-403137*X^3 +522*X*s^2 -522*X*s*t +522*X*t^2 -7*s^3 +6*s^2*t +15*s*t^2 -7*t^3 = 0`

Coefficients: `[-403137, 0, 0, 522, -522, 522, -7, 6, 15, -7]`

c4 = 5986404626112, c6 = -14647014081213412536, mu = 9, c4/c4(E) = 6561 = mu^4, c6/c6(E) = 531441 = mu^6.
Delta(C) = 1520476190849449174867303869 = 3^30 * 7 * 13 * 79 * 1009^3; Delta(C)/Delta(E) = mu^12. **Jac(C) is isomorphic to E over Q: True.**

The generalized builder was regression-tested against the two previously verified r2_124_239 cubics (`code/test_builder_regression.py`, `out/regression_124_239.out`: exact coefficient match, mu=9, Jacobian OK).

## 3. Local solubility at every place

The bad primes of each model are exactly the primes dividing its discriminant: `[3, 7, 13, 79, 1009]` (same set for both cubics). For every other prime p the reduction is smooth; a smooth genus-one curve over F_p has a point since #C(F_p) >= (sqrt(p)-1)^2 > 0 by Hasse-Weil, and Hensel lifts it. Explicit computations at every prime in the union (all bad primes; p=2 is included as an extra check when it is good) and at the real place:

### C1

| place | status | method | explicit point / Hensel data |
|---|---|---|---|
| 2 | soluble | smooth mod 2, Newton lift | residue (1 : 0 : 1) smooth mod 2; lifted point has v_2(F) = 40, v_2(grad) = 0, Hensel ok: True |
| 3 | soluble | Hensel valuation criterion v(F)>2v(grad) | P = [1, 30, 33]; v_3(F) = 9, v_3(grad) = 4, v_F > 2*v_grad: True |
| 7 | soluble | smooth mod 7, Newton lift | residue (1 : 0 : 3) smooth mod 7; lifted point has v_7(F) = 41, v_7(grad) = 0, Hensel ok: True |
| 13 | soluble | smooth mod 13, Newton lift | residue (1 : 0 : 11) smooth mod 13; lifted point has v_13(F) = 40, v_13(grad) = 0, Hensel ok: True |
| 79 | soluble | smooth mod 79, Newton lift | residue (1 : 0 : 31) smooth mod 79; lifted point has v_79(F) = 40, v_79(grad) = 0, Hensel ok: True |
| 1009 | soluble | smooth mod 1009, Newton lift | residue (1 : 0 : 203) smooth mod 1009; lifted point has v_1009(F) = 40, v_1009(grad) = 0, Hensel ok: True |
| R | soluble | F(0:1:t) has a real root | t = 5.41147412781 (point (0:1:5.41147412781)); all real roots: [5.41147412781, 0.815207469096, -0.226681596906] |

Full p-adic points (integer representatives) are in `out/verification.json` under `torsors[i].places`.

### C2

| place | status | method | explicit point / Hensel data |
|---|---|---|---|
| 2 | soluble | smooth mod 2, Newton lift | residue (1 : 0 : 1) smooth mod 2; lifted point has v_2(F) = 44, v_2(grad) = 0, Hensel ok: True |
| 3 | soluble | Hensel valuation criterion v(F)>2v(grad) | P = [1, 51, 57]; v_3(F) = 9, v_3(grad) = 4, v_F > 2*v_grad: True |
| 7 | soluble | smooth mod 7, Newton lift | residue (1 : 1 : 2) smooth mod 7; lifted point has v_7(F) = 40, v_7(grad) = 0, Hensel ok: True |
| 13 | soluble | smooth mod 13, Newton lift | residue (1 : 0 : 5) smooth mod 13; lifted point has v_13(F) = 40, v_13(grad) = 0, Hensel ok: True |
| 79 | soluble | smooth mod 79, Newton lift | residue (1 : 0 : 52) smooth mod 79; lifted point has v_79(F) = 40, v_79(grad) = 0, Hensel ok: True |
| 1009 | soluble | smooth mod 1009, Newton lift | residue (1 : 0 : 296) smooth mod 1009; lifted point has v_1009(F) = 40, v_1009(grad) = 0, Hensel ok: True |
| R | soluble | F(0:1:t) has a real root | t = 2.32652904118 (point (0:1:2.32652904118)); all real roots: [2.326529041175, -0.753847046661, 0.570175148343] |

Full p-adic points (integer representatives) are in `out/verification.json` under `torsors[i].places`.

The local solubility search in `code/localsol.py` is the same exhaustive residue-tree search with the multivariable Hensel criterion reused from the 124_239 artifact. An empty frontier proves insolubility; here every tested place is explicitly soluble. For p=3 the reduction is singular in all three curves, but the valuation Hensel criterion succeeds at explicit small points (table above) - the reduction being singular is not an obstruction.

## 4. Selmer dictionary and independence

- All `3^5 = 243` minus-part class vectors in the chosen basis were built and tested at the primes `[7, 13, 79, 1009, 3, 2]` (which contain all primes dividing the discriminant of any class; union of disc primes `[2, 3, 7, 13, 79, 1009]`).
- Exactly **81 = 3^4** classes are locally soluble everywhere; the set is a subgroup: **True**; classes undetermined: **0**.
- 162 classes are proven locally insoluble by the p=1009 three-form descent certificate (`code/local_cert.py`); example: class (0,0,0,0,1) forces linear forms ['X', 's - 375*t', 't'] to vanish modulo 1009 (det = 1).
- Kummer image I of E'(Q) from the stored classes `Gp_alpha_classes` (independently cube-classified in K by `code/classify_K.sage`) has **9 = 3^2** elements; its generators in class-vector coordinates are `[[2, 0, 2, 2, 0], [1, 2, 2, 2, 0]]`.
- Representatives' classes `[[1, 0, 0, 0, 0], [2, 0, 2, 0, 0]]`: in Selmer: [True, True]; in image: [False, False]; rep2 independent of rep1 modulo image: **True**.
- The subgroup generated by I and the two representatives has **81** elements and equals the locally soluble set: **True**.
- Therefore Sel^phi / I has order **9 = (Z/3)^2**, i.e. dim Sha(E)[phi] = 2 as a computed quotient from the explicit coverings. (The stored direct-Selmer record gives dim Sel^phi = 4, dim image E'/phiE = 2, dim Sha(E)[phi] = 2, rank = 2, torsion orders [3, 1]; matching.)

The dictionary check is the same as in the 124_239 artifact: the trivial class, the image classes and the Selmer set match, and the covering construction is the standard Galois descent along the eigen-decomposition of translation by T. The cube-class identification was recomputed independently in Sage for this curve.

## 5. What is verified and what is not

Verified (exact arithmetic unless stated): the two cubic equations; Jac(C) is isomorphic to E over Q via exact c4 = 9^4*c4(E), c6 = 9^6*c6(E) (mu=9); discriminant factorization; local solubility at R and every prime dividing any discriminant (plus 2), with explicit points and Hensel valuations; the full 3^d minus-part Selmer set and its match with image I + <C1,C2>; independence of the two representatives modulo I.

Not proved: (a) the written proof that the descent construction sends a class u to the covering C_u of that exact class is standard Galois descent but is cross-validated computationally rather than proved line-by-line here (as in 124_239); (b) rank/saturation of E'(Q) and the stored Kummer classes come from the existing direct-Selmer/sha_side pipeline, not re-proved in this folder; (c) the Hasse-Weil/smooth-reduction argument for good primes is standard, not machine-proved; (d) no rational point search was run and no rigorous proof that the torsors have no rational point is claimed beyond "class not in the Kummer image of E'(Q)" (rigorous modulo the dictionary); (e) analytic Sha, Sha finiteness and BSD are open.

## 6. Files and commands

Code: `code/torsor_build.py` (general class_rep + cubic builder, pure Python), `code/cubic_invariants.py`, `code/localsol.py` (copied from the 124_239 artifact), `code/local_cert.py` (cube-line insolubility certificate), `code/classify_K.sage` (exact cube classes/image in K), `code/prepare_inputs.py`, `code/run_verify.py`, `code/test_builder_regression.py`, `code/write_result.py`.

Outputs: `out/input_classes.json` (source representatives/alphas), `out/classify.json` (K-classification), `out/verification.json` (machine-readable classes, equations, local points/status, Jacobian checks, Selmer scan, caveats, commands), `out/regression_124_239.out`, this `RESULT.md`.

Commands:
```
cd sha3_torsor_r2_174_1009_2026-12-27
python3 code/prepare_inputs.py
/Users/mac/Applications/SageMath-10-9.app/Contents/Frameworks/Sage.framework/Versions/10.9/local/bin/sage code/classify_K.sage
python3 code/run_verify.py
python3 code/test_builder_regression.py > out/regression_124_239.out
python3 code/write_result.py
```

Verification JSON digest: `f294ea439259f9f926cf4d6602c0104a1b41600cb49abe8664c4be5ff5f034de`


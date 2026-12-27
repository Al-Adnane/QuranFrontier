# Explicit genus-one coverings for Sha(E')[phihat] of r2_11_630 (2026-12-27)

Curve E: y^2+11xy+630y = x^3, N = 2*3*5*7*15679, T=(0,0), E' = E/<T> (minimal model [1,0,0,-31490,-3203730], c4=1511521, c6=2765755439).
Status: machine-bounded computation (PARI/GP, Sage 10.9, python3.14, C). BSD stays OPEN. Analytic Sha is BSD-conditional and is not used. Sha finiteness is not assumed or claimed.
Run: `code/` (scripts), `out/` (raw outputs), `SHA256SUMS`.

## Summary
- The diagonal cubic  d X^3 + Y^3 + (630/d) Z^3 = 11 XYZ  (integral models in `out/family_models.json`) is a torsor under E' (NOT E) representing the class [d] in Q*/Q*^3 modulo the Kummer image of E(Q). Derivation and exact checks below.
- Class 7: **7X^3 + Y^3 + 90Z^3 - 11XYZ = 0**.  Class 5: **5X^3 + Y^3 + 126Z^3 - 11XYZ = 0**.  (Other models, all 9 elements of <7,5>, in `out/step5_local_nine.out`.)
- Both are locally soluble at every place, are not in the Kummer image, and have no rational point with height <= 20000 (evidence only).
- The earlier OUTBOX equation for class 7 is **correct as an equation**; its verification was incomplete (see 5).

## 1. Derivation and Jacobian
Over Q(zeta_3) the group G = {(zeta^i,zeta^j,zeta^k): i+j+k=0}/diag ~ mu_3 acts on C_d: aX^3+bY^3+cZ^3 = 11XYZ, abc=630, and (X:Y:Z) -> (aX^3:bY^3:cZ^3) maps C_d -> Q: UVW = 630 P^3, U+V+W = 11P, with P=XYZ. Q has the rational point (0:1:-1) and is isomorphic to E (Sage: same j as E, `out/step3_dict.out`). So C_d is a mu_3-covering of E, i.e. a torsor under E' = E/E'[phihat]... (Jac = E'). Fibre over a point with P != 0: X^3=U/a, Y^3=V/b, Z^3=W/c, XYZ=P; its class in H^1(Q,mu_3) is [aV/(bU)].
Dictionary verified numerically (`step3_dict.sage`): with an explicit isomorphism psi: E -> Q (Sage), V/U (psi(P)) = lambda * y(P) mod cubes for 10 points (g1, g2, g1+g2, g1-g2, 2g1, 2g1+g2, g1+T, g2+T, 3g1+2g2, g1+2g2), with the SAME lambda each time, [lambda] = [630]^-1 = y(T). Hence C_(a,b,c) has a rational point iff [a/b] lies in the Kummer image I of E(Q) (as 630 lies in I). Inverse/sign convention is immaterial (I is closed under inversion).
Aronhold invariants (`code/cubic_invariants.py`; `test_invariants.py` re-run, all tests pass, `out/test_invariants.out`): for (1,1,630), (7,1,90), (5,1,126), (1,7,90), (35,1,18), ... c4=1511521, c6=2765755439 EXACTLY = c4,c6 of E' (scaling u=1, Delta(F) = Delta(E') = -2*3^2*5*7*15679^3). It does not match E (c4(F)/c4(E) = -137411/13789). `out/step2_jac.out`. For all 243 integral models (rescaled so as to minimise content) c4=lam^4 c4(E'), c6=lam^6 c6(E') with lam a product of 5,7 (`out/step4_family.out`): Jacobian = E' over Q.

## 2. Local solubility (every place)
Real: odd-degree cubic. Primes dividing Delta(F): exactly {2,3,5,7,15679} for all 243 models (asserted in code). Other primes: F smooth mod p (tested: for 81 models x all primes < 80, F_p-rational singular point <=> p | Delta, 1782 pairs, 0 mismatches, `out/step8_smooth.out`), a smooth genus-1 curve over F_p has #C(F_p) >= (sqrt p -1)^2 > 0 (Hasse-Weil), Hensel lifts. Standard argument, not machine-proved.
At p in {2,3,5,7,15679}: explicit p-adic points = smooth point mod p, Newton-lifted to v(F)>=40 with v(grad)=0, re-checked from scratch (`out/step5_local_nine.json`, `step5_local_81.json`). Example class 7: p=2 (1:10999583337:0), p=3 (1:571807770170200231:1), p=5, p=7 likewise; p=15679 reduction point (1:0:272) (class 5: (1:0:67)) lifted. **All 9 classes of <7,5> and all 81 classes of <2,3,5,7> are soluble at every bad prime.** No failure.
Solver negative control: `test_localsol.py` (x^3+7y^3+49z^3 insoluble at 3 and 7; exhaustive tree).

## 3. Not in the Kummer image; Selmer / Sha dimensions
- E(Q) = <g1=(-28,-98), g2=(-105/4,-525/8)> + <T>; ellsaturation to 100 gives the same lattice (index 1); regulator 5.4015...; (`out/step6_image.out`).
- y-classes (exps at 2,3,5,7,15679 mod 3): y(g1)=[1,0,0,2,0] (=-98), y(g2)=[0,1,2,1,0], y(T)=y(g1+T)/y(g1)=[2,1,2,2,0]=630^-1=y(g2)/y(g1). Homomorphism property checked on 4 sums. **Image I has dim 2 (9 elements).**
- 81 coverings of classes in <2,3,5,7> are all locally soluble => dim Sel^phihat >= 4. Classes ramified at 15679 are excluded because the local image there is trivial: |E(Q_p)/phihat E'(Q_p)| = #mu_3(Q_p)*c(E)/c(E') = 3*1/3 = 1 (`out/step10_tamagawa.out`); this upper bound uses the Tamagawa formula and the dictionary, I did NOT run a tree search at 15679 for ramified classes (not feasible with the p^2 array method). => dim Sel^phihat = 4, image dim 2 reproduced.
- F_3 linear algebra (`out/step7_selmer_linalg.out`): rank(I,7)=3, rank(I,5)=3, rank(I,7,5)=4: **7 and 5 independent mod I; all 8 nonzero elements of <7,5> lie outside I, so Sha(E')[phihat] = Sel/I = (Z/3)^2** (computed Selmer quotient; unconditional modulo the cited computations).

## 4. Rational points
- Positive control (H<=3000, `out/step9_points_H3000.out`): all 9 classes of I have rational points (min heights 1..70); trivial class (1,1,630): (1:-1:0) etc.
- All 72 classes of Sel \ I (including 7 and 5 and all products): 0 points with |coords| <= 3000.
- Classes 7 and 5 alone: 0 primitive points with |X|,|Y|,|Z| <= 20000 (`out/ptsearch_class7_H20000.out`, `..class5..`). Evidence only, not a proof of insolubility. The non-triviality of the classes rests on 3 (not in I).

## 5. Previous OUTBOX file torsor_certificate_r2_11_630.md (`out/step12_outbox_check.out`)
- Equation 7X^3+Y^3+90Z^3-11XYZ=0: **right** (Jacobian = E' exactly, c4,c6 match; it is the class-7 member above). The "same wrong recipe" suspicion does not apply: that recipe error concerned the phi-side (K-classes); here the class lies in Q*/Q*^3 and the diagonal form is correct. Still, the file calls it a "Hesse cubic" and cites "Cassels-Fisher" without derivation.
- Listed points: [0:0:1] mod 2,3,5 ARE zeros mod p (F=90) but are SINGULAR points mod p (gradient 0 mod p), so they prove nothing about Q_p. [0:1:1] mod 7 (F=91) is a smooth zero: valid. "Soluble by construction" was an assertion; p=15679 unchecked. Now all done here with smooth lifted points.

## 6. Not proved
(a) Written proof of the dictionary: only verified on 10 points plus the 9 positive controls (and 72 empty ones); (b) 15679-ramified classes excluded via Tamagawa formula, no direct tree search; (c) Hasse-Weil for good primes standard, not machine-proved; (d) no rigorous proof that C_7, C_5 have no rational point (class non-triviality via I); (e) Sha(E)[3], Cassels-Tate pairing, finiteness of Sha, analytic Sha: untouched. BSD OPEN.

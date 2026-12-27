# r2_11_630: Source A vs Source B on Sha, Cassels-Tate pairing (2026-12-27)

Status: machine-bounded evidence (PARI 2.19.1, Sage 10.9). BSD OPEN. Analytic Sha values are BSD-conditional.
Sha finiteness is NOT assumed or claimed. No Cassels-Tate value was computed (see vi).

Curve E: y^2+11xy+630y=x^3, T=(0,0), N=2*3*5*7*15679, all five primes split multiplicative for E and E'.
phi: E->E' kernel <T>=Z/3; phihat: E'->E kernel mu_3. Conventions (checked against stored data):
- phihat-Kummer map E(Q)/phihat E'(Q) -> H^1(Q,mu_3)=Q*/Q*^3 is P=(x,y) -> y, T -> 1/630. Hom check passes (t3_global.out: y(P+Q)=y(P)y(Q), y(P+T)=y(P)y(T), y(3P) cube).
- phi-Kummer map E'(Q)/phi E(Q) -> H^1(Q,Z/3)=cyclic cubic characters.
- Sel^phihat(E') in Q*/Q*^3 (Source A and stored data "Sel^phihat" agree).

## (i) Selmer data recomputed (t0, t1, t2, t3, t6)
Tamagawa (E / E') at 2,3,5,7,15679: 3/1, 6/2, 3/1, 3/1, 1/3 (t0.out).
Local images (phihat side, y-map, sampled E(Q_p) points, t1_local.out): whole Q_p*/cubes at 2 (dim1), 3 (dim2), 5 (dim1), 7 (dim2); trivial at 15679 (1968 points, all cubes).
Local images (phi side): phi is surjective on sampled E'(Q_p) points at 2,3,5,7 (t2: 187,797,451,251 of same; trivial image); at 15679 only 413/3017 (0.137, expected 1/9): image = all of H^1(Q_p,Z/3) (dim 2). Sizes agree with the Tamagawa formula |E'/phiE|=3c'/c = 1,1,1,9 and |E/phihatE'|=#mu3(Qp)c/c' = 3,3,9,1 at p=2,5,7,15679. Local duality dim L+dim L^perp = dim H^1 holds at every place.
Global: dim Sel^phihat(E')=4 (classes 2,3,5,7; 15679 excluded because 2,3,5,7 are cubes mod 15679). Image of E(Q) (saturated gens, ellsaturation to 100): dim 2. Classes 7 and 5 independent modulo the image (rank 4 with both). So dim Sha(E')[phihat]=2.
dim Sel^phi(E)=1 (t6), equal to dim E'(Q)/phiE(Q)=1 (t4: Q1+2Q2 and 2Q1+Q2 split in the fibre, the other six points have fibre field = Q(zeta_15679)^+). So Sha(E)[phi]=0.
Greenberg-Wiles: dim Sel^phi - dim Sel^phihat = 1 + sum(dim L_v - 1) = -3 = 1-4. Consistent. excess = a+b = 0+2 = 2.
Confirmed table: (dim Sha(E)[phi], dim Sha(E')[phihat]) = (0,2). Since Sha(E)[phi]=0, Sha(E')[3]=Sha(E')[phihat] (dim 2). Unconditional modulo the cited computations.

## Claims of Source A
1. CONFIRMED. Local images, dim 4, point image dim 2, Sha(E')[phihat]=<7,5>. Detail: y(T)=y(g1)-y(g2) holds with y(T)=630 (A's sign), my convention uses 1/630 (T vs -T); no content change.
2. NOT PROVEN / argument invalid (verdict UNDECIDED on the value, REFUTED as a proof). See (iii).
3. Mixed. "Sha(E')[3]=Sha(E')[phihat] doubtful": REFUTED (it holds, since Sha(E)[phi]=0). "E side must contribute if pairing zero": correct but it means Sha(E)[3]!=0 (not Sha(E)[phi]); and "a 2-dim group with zero pairing cannot be all of Sha[3]" is wrong as stated (a (Z/9)^2 has isotropic 3-torsion), but then #Sha(E')>=81 and Sha(E)[3]!=0.
4. REFUTED (miscount). H^1(Q,Z/3) classes unramified outside 15679 form a 1-dim F_3 line (cyclic (Z/15679)*). Sel^phi requires local triviality at 2,3,5,7 (phi-side image trivial there; this also follows from A's own item 1 via duality), so characters ramified at 3 or 7 are excluded. dim Sel^phi(E)=1, matches stored value and Poitou-Tate/GW count. The field Q(zeta_15679)^+ gives that one line (x and x^2). Sha(E)[phi]=0, not >=2.
5. CONFIRMED as a mathematical fact: 3-division polynomial = x*(3x^3+121x^2+20790x+1190700), cubic irreducible over Q, disc(F)=-3*15679^2, Galois group S3, E(Q)[3]=Z/3 (t6). (The wording of the earlier Q4 step 2 was not in the files given to me beyond the PENDING/consistency notes.)

## Source B
CONFIRMED as a conditional implication: if Sha(E') is finite of order exactly 9 (BSD-conditional, Sha_an(E')=9, Sha_an(E)=1, PARI t5_bsd.out and Sage t5_sage.out, ellbsd includes torsion factor; Reg(E)=Reg(E')=5.4015...), then Sha(E')=(Z/3)^2 and CT is nondegenerate alternating, so nonzero on 7,5. It is a prediction. Also CONFIRMED: test_c_cassels_audit.md line "dim Sha(E)[phi]=dim Sha(E')[phihat]" is false here (0 vs 2); correct relation excess = a+b.

## (iii) Which pairing, and the Weil-pairing argument
Adjointness (Cassels; Poonen-Stoll; from memory, not re-verified online): CT_{E'}(phi a, b)=CT_E(a, phihat b). Hence Sha(E')[phihat] is orthogonal to phi(Sha(E)). Under finiteness, Sha(E')[phihat] = (phi Sha(E))^perp.
Derivation (Poitou-Tate, mine, not checked against Fisher/Creutz-Miller): every x in Sel^phihat(E') lifts to xi in H^1(Q,E[3]) (obstruction in H^2(Q,Z/3), injects into local, local obstructions vanish). x lies in the image of Sel^3(E) iff exists theta in H^1(Q,Z/3) with xi_v - delta_3(P_v) + iota(theta_v) locally in the image; by global duality iff sum_v <gamma_v(x), y_v> = 0 for all y in Sel^phihat(E'). This defines a form P on Sel^phihat(E') (radical contains the point image), descending to Pbar on Sha(E')[phihat]=(Z/3)^2. Rank formula: dim Sel^3(E)=3+(2-rank Pbar), i.e. dim Sha(E)[3] = 2 - rank Pbar. If Pbar is alternating (it equals CT_{E'} restricted, standard), rank is 0 or 2, so UNCONDITIONALLY: Pbar nonzero <=> Sha(E)[3]=0; Pbar=0 <=> Sha(E)[3]=(Z/3)^2.
Why Source A's Weil argument fails: local terms pair gamma_v in H^1(Q_v,Z/3) (a correction built from a lift to H^1(E[3]), not from H^1(E'[phihat])) with y_v in H^1(Q_v,mu_3). Triviality of the Weil pairing on E'[phihat] x E'[phihat] only says the subgroup is isotropic; it does not kill gamma_v. The argument is a heuristic, not a proof. Note the same "necessarily zero" claim is already in evidence/r2_11_630_consistency_2026-12-27.md and PENDING_ELEMENTS_UPDATE_2026-12-27.md; it should be marked unproven. That file's remark that zero pairing does not force a Sha(E)[phi] contribution is true but incomplete: it forces Sha(E)[3]!=0 (phihat of an order-9 element of Sha(E') is a nonzero element of Sha(E)[3]).
Also note A's remark that (7,5)_7 is not a CT term is right, but the real local terms are <gamma_v,y_v> with gamma_v nonzero in general; they were not computed.

## (iv) Finiteness consistency
If the Weil argument were right, Pbar=0 so Sha(E)[3]=(Z/3)^2, contradicting Sha_an(E)=1 (BSD-conditional), and the same would hold for the 7 other controls. Nothing computed here supports that; Sha_an(E')=9, Sha_an(E)=1 reproduced in PARI and Sage. This supports (not proves) Pbar != 0.

## (vi) Not computed
No CT value. Needed: explicit lift xi over K(cuberoot m) (S3-field above), local cocycles of delta_3(P_v) at 2,3,5,7 (wild at 3), local reciprocity, and a control curve with known nonzero value (none available offline). Equivalent decisive computation: dim Sel^3(E) (3 vs 5); needs a 3-descent engine (Magma ThreeSelmerGroup unavailable).
Literature: arXiv:2609.31330 (Weiss-Zou) verified to be about 3-isogeny Selmer statistics and does not treat CT pairing/Sha. Poonen-Stoll, Cassels, Fisher, Creutz-Miller cited from memory, not fetched.

## Open
Value of Pbar (Sha(E)[3]=0 or (Z/3)^2); finiteness of Sha; BSD.

Files: t0.gp t1_local.gp t2_phi_local.gp t3_global.gp t4_fibre.gp t5_bsd.gp t5_sage.sage t6_phi_selmer_and_q4.gp and .out files.

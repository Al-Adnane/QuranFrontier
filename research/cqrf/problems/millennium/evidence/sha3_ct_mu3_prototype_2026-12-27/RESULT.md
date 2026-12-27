# vBF Section 2.2 (mu3-nonsplit / E-side) Cassels-Tate prototype, r2_124_239 and Example 4.1 (2026-12-27)

Status: bounded local research prototype (PARI/GP 2.19.1). All arithmetic is in a NEW folder; no existing files were edited. No external sources used. BSD and Sha finiteness are NOT addressed. The r2_124_239 matrix below is a machine-bounded pairing computation, not a peer-reviewed theorem; exact checks and caveats are listed.

## Verdict (short)

1. **r2_124_239 dual base curve / fields / basis: DONE.** For E: y^2+124xy+239y=x^3 and B=E'=E/<(0,0)>:
   - E[3] field is M_E = Q(zeta3, cuberoot(1900171)), disc = -3^3 7^4 13^4 19^4 157^4.
   - B[3] field is M = Q(zeta3, theta), theta^3=239, disc = -3^7 239^4.
   - These degree-6 fields are NOT isomorphic (nfisisom=0). Explicit mu3-kernel basis S,T and sigma,tau actions are in Section 1 and `data/r2_124_239_fields_basis_pairing.json`.
2. **Implementation plan/skeleton: DONE** (`work/section22_skeleton.gp` and Section 2 below): `rnfisnorm` lift of a to (a,b) in H, p=3 wild table (vBF (9)), local pairing formula (vBF (29)).
3. **vBF Example 4.1 (63531c): REPRODUCED.** With exact p-adic local points (verified curve equations) and either vBF's small b_i or our own `rnfisnorm` lifts, the global matrix is [[0,1],[2,0]] = vBF (30). Our b1 is vBF b1 times a cube; our b2 is 9*vBF b2 times a cube; the extra p=3 and p=13 terms cancel (explicit check).
4. **r2_124_239 E-side pairing prototype: COMPUTED.** On a 4-dimensional basis of Sel^phi(E) (minus part of L1^*/cubes) the 4x4 global matrix is alternating, rank 2 over F3, its 2-dimensional radical is exactly the image of E'(Q); the two Sha representatives pair non-trivially (<rep1,rep2>=1). This is consistent with and numerically confirms the expected non-degenerate pairing on Sel^phi(E)/image(E'(Q)) = Sha(E)[phi] (dimension 2). Caveats in Section 4.

## 1. r2_124_239: fields, explicit S,T and Galois action

Curves (`work/r2_fields_basis.gp`, log `raw/r2_fields_basis.out`):

- E: y^2 + 124xy + 239y = x^3. Torsion E(Q)[3] = <(0,0)>. disc(E) = 7^2 * 13 * 19 * 157 * 239^3.
- B = E' := E/<(0,0)> = [124,0,239,-148180,-456082983]: y^2+124xy+239y = x^3 - 148180x - 456082983. disc(B) = 7^6 13^3 19^3 157^3 239.
- E[3] (for comparison): psi3(E)/x = 3x^3+15376x^2+88908x+171363; polredabs = x^3-1900171. L2_E = Q(cuberoot(1900171)), M_E = Q(zeta3, cuberoot(1900171)), polynomial z^6+4z^4-2533556z^2+133728897483, disc = -146602827619220194245387 = -3^3 * 7^4 * 13^4 * 19^4 * 157^4.
- B[3]: psi3(B) = (3x+15376) * (x^3 - 266724x - 457225403); the linear root is x_S = -15376/3; the cubic has polredabs x^3-239, with root x_T = 3*theta^2+124*theta (theta^3=239; `polredabs(f,1)` gives old root = 3*theta^2+124*theta). L2 = Q(theta), L1 = Q(zeta3), M = L1(theta) = Q(zeta3,theta), polynomial z^6-3z^5+6z^4+471z^3-711z^2-720z+57600, disc = -7135762497867 = -3^7 * 239^4.
- nfisisom(ME, MB) = 0: the two degree-6 fields are different.

Explicit mu3-kernel basis in B[3] (M = Q(zeta3,theta)):

  S = ( -15376/3, (1908775 - 1900171*zeta3)/9 )
  T = ( 3*theta^2 + 124*theta, 956 )

Both are exact 3-torsion points on B (verified 3S=3T=O, both on B). 1900171 = 124^3 - 27*239. `S` here is -S_orig (S_orig is the point with y=(3808946+1900171*zeta3)/9), chosen so that sigma(T)=T+S (rather than T-S).

Automorphisms (in M, verified with nfgaloisapply and elliptic addition):
- sigma in Gal(M/L1): sigma(zeta3)=zeta3, sigma(theta)=zeta3*theta, sigma(S)=S, sigma(T)=T+S.
- tau in Gal(M/L2): tau(zeta3)=zeta3^2, tau(theta)=theta, tau(S)=-S, tau(T)=T.
- tau*sigma = sigma^2*tau (checked on T and S). Thus B[3] is of mu3-nonsplit type (vBF Section 2.2), with L1=L2... = Q(zeta3), L2=Q(theta), M=Q(zeta3,theta).

Note: for vBF Section 2.2 we apply the algorithm with base curve B=E' (whose 3-isogeny has kernel <S> = mu3 and dual B'=E); the target Selmer group is Sel^{phi}(E), which is the minus part of L1^*/L1^*3 (vBF's Sel^{phihat}(B'/Q)).

## 2. Implementation plan/skeleton for Section 2.2

Concrete file: `work/section22_skeleton.gp`; working implementation: `work/mu3_localtools.gp`, `work/ex41_pairing_proto.gp`, `work/r2_pairing_proto.gp`.

### 2.1 Global lift a -> (a,b) in H (Theorem 2.8)
Given a in (L1^*/L1^*3)(1):
1. L1 = nfinit(w^2+w+1); M = L1(theta), theta^3=n (n=181 for Example 4.1; n=239 for B=E' of r2_124_239). M/L1 is cyclic cubic (zeta3 in L1).
2. Trel = rnfisnorminit(w^2+w+1, y^3-n, 1); r = rnfisnorm(Trel, a). Returns [xi,q] with q=1 (guaranteed because M/L1 is Galois); verify `rnfeltnorm(rnf, r[1]) == a` exactly.
3. Convert xi from Mod(..., w^2+w+1)[y]/(y^3-n) to M: `xi_M = subst(subst(lift(lift(r[1])), w, zM), y, theta)`.
4. b = N_{M/L2}( sigma(xi) * sigma^2(xi)^2 ) = x0 * tau(x0), x0 = sigma(xi)*sigma^2(xi)^2 (since [M:L2]=2 and tau generates Gal(M/L2)).
5. Exact checks of Theorem 2.3: tau(a)/a^2 cube in L1; N_{L2/Q}(b) in Q^{*3}; sigma(b)/(a b) cube in M (exact `nfroots(M, x^3 - ratio)` cube tests). Verified for all classes used (see data/JSON). In all r2_124_239 and Example 4.1 lifts Norm_M/Q(b)=1 (or 13^18 for Example 4.1 b2), so b is a unit up to rational cubes; no extra primes outside the stated S occur.

### 2.2 Local term (vBF Definition 1.2, Lemma 1.3, formula (29))
<x,y>_CT = sum_v (1/[L1_w:Q_v]) Ind_zeta3( w_phi(x_v), w_phihat(y_v) )_w.
For a row lift (a,b) and column y=a' in Sel^{phi}(E):
1. Pick a prime W of M above p and the prime pr1 of L1 below W; `ct_localdatag(p, i1)` gives a basis of L1_w^*/cubes and the local Hilbert matrix H.
   - p != 3: basis [uniformizer, noncube unit]; H via tame symbol (Prop. 1.5(iv)).
   - p = 3: basis lambda=1-zeta3, eta1=1-lambda, eta2=1-lambda^2, eta3=1-lambda^3; wild table (9) as H = [0,0,0,2; 0,0,1,0; 0,2,0,0; 1,0,0,0] (entry = exponent of zeta3).
2. Target class of a: unique vector ct_coordsg(a, LD) in F3^2 (tame) or F3^4 (p=3).
3. Find a local point P in B(Q_p) with tan_S(P) = a mod cubes in L1_w; or, if the target vector is 0, take P=O and the trivial lift pair (tan_S,tan_T)=(1,1).
   Implemented search (`findpoint`): search x mod p^K, solve y^2+(a1x+a3)y-(x^3+a2x^2+a4x+a6)=0 via p-adic sqrt; tan_S(P)=y+C_S-m_S x; check class by `ct_classL1qp`. Each returned point is exact to precision N and the curve equation is checked (F(P) valuation >= N-3).
4. tan_T(P) = yP + C_T - m_T*xP (element of L2). Find xi_p in Q_p^*/cubes by testing, for the 9 (or 3) representatives r of Q_p^*/cubes, whether tan_T(P)*r/b is a cube in M_W; cube test via idealstar modulo W^(2e+2) at p=3 (e=6, so W^14) and modulo W at p!=3 (`ct_cubelocM`). Multiple passing r give identical rows (recorded; they differ by the kernel of Q_p^*/cubes -> M_W^*/cubes).
5. xi class in L1_w: ct_classL1qp(r,0,p,LD,N); entry = inv_deg * (xiVec^T H a'Vec) mod 3, inv_deg = 1/[L1_w:Q_p] mod 3 in {1,2}.
6. Sum over p in S = {3} U bad primes U primes where a or b valuations are not 0 mod 3. Outside S: p!=3 good reduction, b is a unit and a' unramified, so zero contribution by vBF's criterion; infinite place no contribution (p odd). For Example 4.1, S={2,3,13,181}; for r2_124_239, S={3,7,13,19,157,239}.

## 3. Prototype results

### 3.1 vBF Example 4.1 (63531c1 / 63531c2): reproduced
Script `work/ex41_pairing_proto.gp`, log `raw/ex41_pairing_proto.out`, data `data/ex41_63531c_reproduction.json`.
- B: y^2 = x^3 - 48x^2 - 1248x - 8112. M = Q(zeta3,theta), theta^3=181, polynomial z^6+4z^4-236z^2+1323, disc -3^3 181^4. S=(0,52(1+2*zeta3)), T=(156/(theta-4),156*theta/(theta-4)); sigma(S)=S, sigma(T)=T+S, tau(S)=-S, tau(T)=T.
- Selmer classes a1=zeta3, a2=39*zeta3+52 (as in vBF Example 4.1; in L1^*/cubes where zeta3 = eta1 and a2=eta3^2 at p=3, checked).
- Lifts: our b1 = vBF b1 * cube in M; our b2 = 9 * vBF b2 * cube in M (b2 differs by rational 9, allowed by (15)). NormM(b1)=1, NormM(b2)=13^18 (a rational cube).
- Local points (exact p-adic square roots, curves checked to O(p^N), N=30):
  p=2: row1,row2 x=4, y=+sqrt(R(4)) = 2^2+2^6+...;
  p=3: row1 x=4, y=-sqrt(R(4)); row2 x=1/9, y=+sqrt(R(1/9));
  p=13: row1 x=6, y=-sqrt(R(6)); row2 x=13, y=+sqrt(R(13));
  p=181: a1,a2 trivial mod cubes (both primes), contribution zero.
- Local matrices with vBF small b_i: p=2 [[0,0],[0,0]], p=3 [[0,1],[2,1]], p=13 [[0,0],[0,2]], p=181 zero; global [[0,1],[2,0]] = vBF (30) exactly.
- Local matrices with our rnfisnorm lifts: p=2 zero, p=3 [[0,1],[2,0]], p=13 [[0,0],[0,0]], p=181 zero; global [[0,1],[2,0]] again. The row-2 difference at p=3 (+? 2) and p=13 (1) cancels mod 3, an explicit check of independence of the lift (rational factor 9).

### 3.2 r2_124_239 E-side pairing: prototype matrix
Script `work/r2_pairing_proto.gp`, log `raw/r2_pairing_proto.out`, data `data/r2_124_239_fields_basis_pairing.json`.
- Selmer basis of Sel^phi(E) = Sel^{phihat}(B'/Q) ⊂ (L1^*/L1^*3)(1), ambient basis (w, pi7/conj, pi13/conj, pi19/conj, pi157/conj), pi7=1+3w, pi13=1+4w, pi19=2+5w, pi157=1+13w. Chosen basis vectors in ambient coordinates:
  e1=(1,0,0,0,2), e2=(0,1,0,0,0), e3=(0,0,1,0,2), e4=(0,0,0,1,2).
  Simplified representatives a+b*w: e1=-27599/24649 -19824/24649 w; e2=-8/7-3/7 w; e3=104167/320437-255393/320437 w; e4=-25280/468331-480459/468331 w. (All 81 Selmer classes from the torsor/descent record are in their span; rep1=-5/7+3/7 w = 2e2, rep2=-8/13-15/13 w = e1+2e3, matching step4_classes.out.)
- Lifts b1..b4 by `rnfisnorm` all solve exact norm equations and pass the three exact H conditions; Norm_M/Q(b_i)=1 for all i, so b_i are units and no extra primes occur outside S={3,7,13,19,157,239}.
- Local matrices (basis order e1,e2,e3,e4), p=3,7,13,19,157; p=239 all column local classes are 0 so zero:
  p=3:   [[1,2,0,2],[1,2,0,2],[1,2,0,2],[1,2,0,2]]
  p=7:   [[0,1,0,0],[0,1,0,0],[0,0,0,0],[0,0,0,0]]
  p=13:  [[0,0,0,0],[0,0,2,0],[1,0,1,2],[0,0,1,0]]
  p=19:  [[0,0,0,2],[0,0,0,0],[0,0,0,0],[0,0,0,2]]
  p=157: [[2,2,2,0],[0,0,0,0],[2,2,2,0],[1,2,1,2]]
  p=239: 0.
- Global matrix (rows x, columns y, entries in Z/3; sign depends on zeta3 / S convention):
  [[0,2,2,1],
   [1,0,2,2],
   [1,1,0,1],
   [2,1,2,0]]
- Checks: alternating (M^T = -M mod 3); rank over F3 = 2; kernel basis columns [[1,1],[2,1],[1,0],[0,1]] (dim 2). All 8 nonzero classes of the image of E'(Q) (dim 2) lie in the kernel, hence kernel = image(E'(Q)). On Sha representatives rep1=(0,2,0,0), rep2=(1,0,2,0) in this basis: <rep1,rep2>=1, <rep1,rep1>=<rep2,rep2>=0. Thus the induced pairing on Sel^phi(E)/image(E'(Q)) = Sha(E)[phi] is non-degenerate of rank 2, consistent with the prior descent/torsor computation dim Sel^phi=4, image dim=2, Sha(E)[phi]=(Z/3)^2.
- Robustness: p=13 local matrix is identical for both primes of L1 above 13 and for all three primes W of M over a fixed pr1 (logs raw/r2_inv_p13.out, raw/r2_w_inv_p13.out); multiple passing xi reps at p=3 give identical rows; local point curve checks passed (F(P) valuation >= N-3). p=239 skipped because all column local classes are zero (verified in raw/r2_local_targets.out).

## 4. What is verified, what is not

Verified by exact arithmetic in PARI unless stated: curve equations, field polynomials/discriminants, non-isomorphism of the two degree-6 fields, S,T 3-torsion and Galois actions; exact rnfisnorm norm equations and all Theorem 2.3 H-conditions for every lift used; exact cube/Hilbert-symbol computations via idealstar/ideallog at the stated moduli (tame formula; p=3 wild table (9)); exact p-adic local points via square roots with curve equations checked; Example 4.1 full matrix reproduction (global and local with vBF small b); r2_124_239 global matrix alternating, rank 2, radical=image(E'(Q)), Sha quotient non-degenerate; p=13 prime/W invariance.

Caveats / not claimed:
- `rnfisnorm`/bnfinit class-group computations rely on PARI's (GRH-level) class group algorithms, but every returned norm solution and every H-condition is checked exactly; the norm equation for each lifted class succeeds, so no unverified lift is used.
- Local points in r2_124_239 are found by a heuristic p-adic search; each point returned is verified to satisfy the curve (to precision) and exact local cube class; the search is not a proof of existence independent of the Selmer input.
- Local class tests use idealstar moduli W^1 (p!=3) or W^(2e+2) with e=6 at p=3; these are exact for cube classes of the completions at those moduli, as in the read-only Z/3 implementation. At p=3, M_W/Q3 has e=6,f=1 and the idealstar has cyclic factors [54,27,9,9,3,3,3]; W^14 modulus used.
- Primes outside S were not enumerated in r2_124_239; omitted by the vBF criterion (p!=3 good reduction, b a unit, a' unramified) as in the paper/previous implementation. b_i being units follows from Norm_M/Q(b_i)=1 (hence Norm_{L2/Q}(b_i)=+-1, trivial fractional ideal norm).
- The r2_124_239 matrix is a prototype computation in a new folder; it has not been cross-checked against an independent Magma implementation or a published matrix. The sign convention (zeta3 vs zeta3^2, S vs -S, row/column order) is not pinned; changing it negates the matrix or permutes basis vectors, but alternation/rank/radical are invariant. It is consistent with, not independent of, the existing Selmer dimension/Sha computation. It does not prove Sha finiteness or BSD.
- No external sources used; all files are new in this folder.

## Files
- `RESULT.md` (this file), `data/r2_124_239_fields_basis_pairing.json`, `data/ex41_63531c_reproduction.json`
- `work/mu3_localtools.gp` (L1 local class tools, tame/wild table)
- `work/r2_fields_only.gp` (setup shared by r2_pairing_proto.gp)
- `work/section22_skeleton.gp` (plan/skeleton)
- `work/r2_fields_basis.gp` (fields/basis), `work/r2_pairing_proto.gp` (r2 prototype)
- `work/ex41_pairing_proto.gp` (Example 4.1 reproduction)
- `work/README_work.txt`; `work/scratch/` (exploratory/debug scripts kept for the record)
- `raw/*.out` (logs)
Reproduce:
  cd work && gp -q r2_fields_basis.gp
  cd work && gp -q ex41_pairing_proto.gp
  cd work && gp -q r2_pairing_proto.gp

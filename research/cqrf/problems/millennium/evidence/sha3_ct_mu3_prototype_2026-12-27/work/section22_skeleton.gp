\\ Skeleton / implementation map for vBF Section 2.2 (mu3-nonsplit), p=3.
\\ Working implementations: mu3_localtools.gp, ex41_pairing_proto.gp, r2_pairing_proto.gp.
\\ Notation: base curve B: y^2+a1xy+a3y = x^3+a2x^2+a4x+a6, theta^3=n, L1=Q(zeta3), L2=Q(theta), M=L1(theta).
\\ S=(xS,yS) in B(L1), T=(xT,yT) in B(L2), mu3-kernel <S>.  sigma in Gal(M/L1): S->S,T->T+S.
\\ tau in Gal(M/L2): S->-S,T->T.  tau*sigma = sigma^2*tau.

\\ 1. GLOBAL LIFT a in (L1^*/cubes)(1) to (a,b) in H (Theorem 2.8)
\\    - L1 = nfinit(w^2+w+1); rnf = rnfinit(L1, y^3-n); Trel = rnfisnorminit(w^2+w+1, y^3-n, 1);
\\    - r = rnfisnorm(Trel, a); r=[xi,q]; require q==1 (Galois cyclic cubic => guaranteed);
\\    - verify rnfeltnorm(rnf, r[1]) == a exactly;
\\    - map xi from Mod(..., w^2+w+1)[y]/(y^3-n) into M=Q(zeta3,theta):
\\        xi_M = subst(subst(lift(lift(r[1])), w, zM), y, theta);
\\    - b = N_{M/L2}( sigma(xi) * sigma^2(xi)^2 ) = x0 * tau(x0), x0=sigma(xi)*sigma^2(xi)^2;
\\    - sanity checks (Theorem 2.3): tau(a)/a^2 cube in L1; N_{L2/Q}(b) rational cube; sigma(b)/(a*b) cube in M.
\\      (Exact cube tests with nfroots(M, x^3 - ratio).) In examples Norm_M/Q(b)=1, so b is a unit everywhere.

\\ 2. LOCAL TERM AT p: <x,y>_v = sum_v (1/[L1_w:Q_p]) Ind_zeta3( w_phi(x), w_phihat(y) )_w
\\    For a row lift (a,b), col y=a' in Sel^{phihat}(B'/Q):
\\    (a) pick a prime W of M over p and the prime pr1 of L1 below W; LD=ct_localdatag(p, i1) gives basis
\\        of L1_w^*/cubes and local H matrix: p!=3: [uniformizer, noncube unit], tame symbol;
\\        p=3: basis lambda=1-zeta3, eta1=1-lambda, eta2=1-lambda^2, eta3=1-lambda^3 and wild table (vBF (9))
\\          H_wild = [0,0,0,2; 0,0,1,0; 0,2,0,0; 1,0,0,0]  (exponent of zeta3).
\\    (b) target class of a at LD: ct_coordsg(a, LD)  (unique vector in F3^d, d=2 (tame) or 4 (p=3)).
\\    (c) find local point P in B(Q_p) (or use P=O if a is a cube in L1_w) with tan_S(P) == a mod cubes.
\\        Implementation: search x mod p^K; solve y^2+(a1x+a3)y-(x^3+a2x^2+a4x+a6)=0 via p-adic sqrt;
\\        tan_S(P)=y+C_S-m_S*x in L1_w; test class by ct_classL1qp(u,v,p,LD,N).
\\    (d) form tan_T(P) as global element of L2 (approx): tan_T(P)=yP+C_T-m_T*xP in M.
\\    (e) solve for xi_p in Q_p^*/cubes: for reps r of qp_reps(p), test cube in M_W of tan_T(P)*r/b
\\        via ct_cubelocM(., W, uniM, bidM, p) (idealstar modulus W^(2e+2) at p=3, W at p!=3).
\\        Multiple passing r should give the same row (checked; kernel of Q_p^*/cubes -> M_W^*/cubes).
\\    (f) xi class in L1_w: ct_classL1qp(r,0,p,LD,N); row entry for column j:
\\        T[i,j] = inv_deg * xiVec^T * H * a'_jVec mod 3, inv_deg = 1/[L1_w:Q_p] mod 3 in {1,2}.
\\    (g) sum over p in S={3} U bad primes U primes where valuations of a,b not 0 mod 3; outside S zero
\\        (p!=3 good reduction, b unit; vBF criterion). Infinite place: p odd, no contribution.

\\ 3. VALIDATION CHECKS BUILT IN
\\    - alternating global matrix; rank; radical contains image E'(Q); Sha reps pair non-trivially;
\\    - Example 4.1: local matrices with vBF small b match (30) at p=3: [[0,1],[2,1]], p=13: [[0,0],[0,2]],
\\      or our rnfisnorm lifts differ by rational 9 and local differences cancel; global [[0,1],[2,0]].
\\    - r2_124_239: global 4x4 matrix alternating, rank 2 over F3, kernel=image E'(Q) (dim 2),
\\      Sha(E)[phi] quotient non-degenerate.

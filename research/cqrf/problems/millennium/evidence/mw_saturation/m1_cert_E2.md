# M1 certificate — E2:  y² = x³ + (-13)x + (4)   (N = 66848; 66848 = 2^5 · 2089)

**Status: PROVED by this certificate.  Index [E(Q):G] = 1; G₁,G₂,G₃ is a basis.
BSD remains OPEN.  No #Ш claim is made (unconditional or conditional).**

Date 2026-12-27.  Method: the CPS/David explicit height-bound route — Müller–Stumpe
archimedean constant (arXiv:1807.04153, Thm 4.2) + exact p-adic M_p + Tate machine +
Minkowski index bound — rigorized with Arb ball arithmetic (python-flint 0.9.0, 300-bit)
and exact integer arithmetic.  Every number below is from the logged runs
`m1_arb_cert.log` (engine `m1_arb_cert.py`), `m1_run_certify_38dp.log`, `m1_reg150.log`,
`m1_two_exact.log`.  gp float values appear only as consistency cross-checks.

## 1. Data (machine-bounded inputs, cited — not re-proved here)

- Model y² = x³ + (-13)x + (4); conductor N = 66848 (`ellglobalred`, matches the task data).
- `ellrank` = [3,3] ⇒ rank = 3 exactly; `elltors` = [1,[],[]] ⇒ torsion = 1.
- Generators: G₁ = (-3,4), G₂ = (-1,4), G₃ = (0,2).

## 2. The height-difference constant C (rigorous)

Write θ(P) = h(P) − ĥ(P) = Σ_v Ψ_v(P) (Müller–Stumpe §3).  Then for all P ∈ E(Q):

    −log(K∞)/3  ≤  θ(P)  ≤  C := c_∞ + Σ_p M_p·log(p)/3,

where the /3 is the geometric series Σ_{n≥0} 4^{−n−1} = 1/3.

- **c_∞** (Ψ_∞ ≤ c_∞ by Müller–Stumpe Thm 4.2 with N = 10; rigorous Arb enclosure of the
  φ-iteration):  c_∞ ∈ [0.13734456007211780885549555 , 0.13734456007211780885549555]  (width ~1e-88).
  The gp 38-digit float c_∞ lies inside (logged check "gp cinf … lies in the Arb enclosure: OK").
- **M_p** (exact integers):  M_2 = 2,  M_2089 = 1.
  p = 2 by brute force over t mod 2^(v₂(Res)+1) with "values ≥ K impossible" (gcd | Res);
  odd p by the verified double-root structure of f mod p (v_p(f(r)) = 1, N(r) ≡ 0 mod p),
  whose written proof is in the memo §3.  The binres resultant and its factorization match gp.
- **C ∈ [3.14758960096426994389210723 , 3.14758960096426994389210723]**  (gp float C lies inside: OK).
- K∞ = max(1+|b₄|+2|b₆|+|b₈|, 4+|b₂|+2|b₄|+|b₆|) bounds Φ_∞ by the triangle inequality,
  giving the lower side θ ≥ −log(K∞)/3.

## 3. Box completeness and exact enumeration

Lemma A (from θ ≤ C):  ĥ(P) ≤ C/2 ⇒ h(x(P)) ≤ ĥ(P) + C ≤ 3C/2 ⇒ P = (a/d², c/d³) has
|a| ≤ e^(3C/2) ≤ e^(2C) and d ≤ e^(3C/4) ≤ e^C, so P lies in the box
|a| ≤ floor(exp(2C)), d ≤ floor(exp(C)).  With the rigorous C: **Amax = 541, Dmax = 23**
(matches the gp box).  Exact integer enumeration of the box yields **npts = 56** affine points
(all non-torsion, torsion = 1), reproducing the gp count exactly.  Rigorous minimum canonical
height on the box (Tate machine ĥ = 4^{−n}h(x(2^nP)) − 4^{−n}θ, depth 8, θ ∈ [−log K∞/3, C]):

    cmin ∈ [1.0889617153629698657334 , 1.0890373588486461721431]   (gp cmin lies inside; attained at a generator).

## 4. Lower bound c, rigorous regulator, and the index bound

c := min(C/2, cmin) is a rigorous lower bound for ĥ on E(Q)∖{0}:  **c ≥ 1.0889617153629698657334**.
Minkowski's convex-body theorem on the height lattice (open ellipsoid {Q < λ₁} of volume
(4π/3)λ₁^(3/2)/√Reg_E must have volume < 8) gives Reg(E(Q)) ≥ (π²/36)·λ₁³ with λ₁ ≥ c;
since Reg(Γ) = n²·Reg(E(Q)),

    n = [E(Q):G]  ≤  (6/π)·√Reg(Γ) / c^(3/2)  =:  B.

Rigorous regulator (polarization ⟨Gᵢ,Gⱼ⟩ = ½(ĥ(Gᵢ+Gⱼ) − ĥ(Gᵢ) − ĥ(Gⱼ)) + interval determinant
over covering balls, Tate depth 9, Arb 300-bit; parallelogram-law cross-check passed):

    **Reg(Γ) ∈ [1.3605999814312531412229 , 1.3607787095199660284793]**   (width ≈ 1.8e-04).

The independent 150-digit gp value of det(ellheightmatrix) lies inside this interval
(logged check "gp Reg(150dp) … lies in the rigorous enclosure: OK").  Hence

    **B_rig = (6/π)·√Reg_hi / c^(3/2) ≤ 1.9605422835334316980995316032**.   **B_rig < 2** (margin 2 − B_rig = 0.039458, i.e. 1.97%).

## 5. Exact 2-saturation (n odd)

For each of the 7 nonzero mod-2 combinations R of G₁,G₂,G₃ the division quartic
q(x) = x⁴ − 2Ax² − 8Bx + A² − 4R_x·(x³+Ax+B) was tested for rational roots by the exact
rational-root theorem on the cleared integer quartic (independent gp check `two_exact.gp`,
log `m1_two_exact.log`, both agreeing).  **All 7 combinations are NOT in 2E(Q)** ⇒
G ∩ 2E(Q) = 2G ⇒ E(Q) = G + 2E(Q) ⇒ H := E(Q)/G satisfies H = 2H ⇒ H[2] = 0 ⇒ **n is odd**.

## 6. Conclusion

B_rig = 1.9605422835334316980995… < 2 and n ≤ B_rig with n a positive integer, so **n = 1 directly** (the parity argument of §5 is not even needed here).

**n = [E(Q):G] = 1.**  G₁, G₂, G₃ is a basis of E(Q) ≅ Z³.  The exact regulator of E(Q)
is Reg(Γ) = det of the height Gram matrix on this basis (no index ambiguity, n = 1),
enclosed in [1.3605999814312531412229 , 1.3607787095199660284793].

**BSD remains OPEN.**  This certificate proves the Mordell–Weil basis and the exact
regulator only.  It makes **no** statement about #Ш (no unconditional bound, no conditional
#Ш_pred value); those are S2 territory and are deliberately not asserted here.

## 7. Reproduction

    cd research/cqrf/problems/millennium/evidence/mw_saturation
    python3.14 m1_arb_cert.py            # rigorous engine; regenerates m1_certificate.json + this data
    python3.14 m1_make_certs.py          # regenerates the four m1_cert_E*.md
    # gp cross-checks (from tooling/mw_saturation):
    /opt/homebrew/bin/gp -q -f run_certify.gp    # float certify() for all four curves
    /opt/homebrew/bin/gp -q -f two_exact.gp      # exact 2-saturation

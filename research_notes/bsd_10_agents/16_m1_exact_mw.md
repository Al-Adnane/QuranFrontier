# M1 — Exact Mordell–Weil bases and exact regulators for E1–E4 (index [E(Q):G] = 1)

Date: 2026-12-27.  Agent: M1 (BSD sprint).  Route: **CPS/David explicit height-bound**
(Cremona–Prickett–Siksek-style height-difference bound + explicit canonical-height lower
bound), rigorized with **Arb** ball arithmetic (python-flint 0.9.0, 300-bit) and **exact
integer arithmetic**.

**Bottom line.** For each of the four rank-3 curves the three `ellrank` generators are a
**basis** of E(Q): the index n = [E(Q):G] is proved = 1, so the exact regulator is the
determinant of the certified height Gram matrix on that basis (no index ambiguity).
**BSD remains OPEN.  No #Ш claim is made** (unconditional or conditional).

Curves (A,B,N): E1 (−16,1,65428), E2 (−13,4,66848), E3 (14,1,88024), E4 (19,16,274784).
Generators G (from `ellrank`, rank [3,3]; `elltors` = [1,[],[]]):
E1 (−4,1),(−2,5),(0,1); E2 (−3,4),(−1,4),(0,2); E3 (0,1),(1,4),(4,11); E4 (1,6),(3,10),(28,150).

## 0. Results

| curve | C (rigorous, lo) | c_lb (rig. lo) | Reg(Γ) rigorous enclosure | B_rig | B< | n |
|---|---|---|---|---|---|---|
| E1 | [3.82387176012835025192, …3.823871] | 0.9310257283… | [0.9308668053…, …0.9310366278…] (w≈2e-04) | 2.0513616736… | <3 | **1** |
| E2 | [3.14758960096426994389, …3.147589] | 1.0889617153… | [1.3605999814…, …1.3607787095…] (w≈2e-04) | 1.9605422835… | <2 | **1** |
| E3 | [3.69220348758335298798, …3.692203] | 0.9818715620… | [1.9815329062…, …1.9817047573…] (w≈2e-04) | 2.7633686806… | <3 | **1** |
| E4 | [3.63180698182334663888, …3.631806] | 1.3218641238… | [4.5662376526…, …4.5667901014…] (w≈6e-04) | 2.6855094170… | <3 | **1** |

**E2 margin outcome:** **E2 closes.**  The rigorous bound is B_rig(E2) = 1.9605422835334316980995316032… , which is **below 2** by 0.039458 (1.97%).  Arb rigorization moved B only from the gp float 1.960343219785638 to 1.96054228353343169809… — an absolute widening of 1.99e-04 (relative 1.0e-04), i.e. only about 1/198 of the margin to 2.  The feared widening past 2 did **not** occur; E2 is proved with n ≤ B_rig < 2 ⇒ n = 1 directly (no parity argument needed).  E1/E3/E4 have B_rig in (2,3) and use B_rig < 3 plus the exact 2-saturation (n odd) to conclude n = 1.

## 1. What is proved, and the machine-bounded inputs

Proved (this work), per curve: n = [E(Q):G] = 1, hence G is a basis of E(Q) ≅ Z³ and the
exact regulator of E(Q) is Reg(Γ) = det(height Gram matrix on G), enclosed in §3.

Machine-bounded inputs (cited, not re-proved here; as the obligation grid labels them):
rank = 3 (`ellrank` = [3,3], a 2-Selmer bound), torsion = 1 (`elltors` = [1,[],[]]).
Given data (task): Ш[2^∞] = 0, w = −1, certified L'''(1) ≠ 0 (G4/H1 locked — not reopened).

## 2. Method: the height-bound lemma chain

Let ĥ be the canonical (Néron–Tate) height, h(P) = h(x(P)) the naive (Weil) height of the
x-coordinate, θ(P) := h(P) − ĥ(P), Γ = ⟨G₁,G₂,G₃⟩, n = [E(Q):Γ].

**Step 1 (local decomposition).** θ(P) = Σ_v Ψ_v(P), sum over places of Q (Müller–Stumpe
§3, following Cremona–Prickett–Siksek), where Ψ_v(P) = −Σ_{n≥0} 4^{−n−1} log Φ_v(2^nP) and
Φ_v(P) = max{|δ₁|_v, |δ₂|_v} / max{|x₁|_v,|x₂|_v}⁴ with δ = (δ₁,δ₂) the duplication forms
(κ(2P) = δ₁/δ₂).

**Step 2 (archimedean place).** Ψ_∞(P) ≤ c_∞ := c₁₀, by Müller–Stumpe **Thm 4.2**
(arXiv:1807.04153, read and verified for this work): max_{E(C)} Ψ ≤ c_N with
c_N = 4^N/(4^N−1)·log‖φ^{∘N}(1,1)‖, φ built from the 2-torsion quadratic-form constants
(paper eqs. (2.2),(2.3)).  Computed in **Arb** (rigorous roots of x³+Ax+B by sign-change
bisection / Cardano-deflation for the complex pair; rigorous φ-iteration), N = 10.
Enclosures in §3; each contains the gp 38-digit `archbound` value.

**Step 3 (p-adic places).** For each prime p, 0 ≤ Ψ_p(P) ≤ M_p·log(p)/3, where
M_p = max_{t∈Z_p} min(v_p(N(t)), v_p(D(t))), N(t) = t⁴−2At²−8Bt+A², D(t) = 4(t³+At+B).
Proof: with a normalized representative (min(v(x₁),v(x₂)) = 0), −log Φ_p(Q) equals
min(v_p(N(x)),v_p(D(x)))·log p when v_p(x(Q)) ≥ 0, and equals 0 when v_p(x(Q)) < 0
(then v_p(δ₁) = 0, v_p(δ₂) ≥ 1).  Both cases give 0 ≤ −log Φ_p(Q) ≤ M_p log p; summing
the geometric series Σ_{n≥0} 4^{−n−1} = 1/3 gives the bound.  Moreover Ψ_p(P) = 0 for
every p not dividing Res(δ₁,δ₂) (no common root of N,D mod p), so only finitely many p
contribute.  **M_p are exact integers**: p = 2 by brute force over t mod 2^(v₂(Res)+1)
(values ≥ K impossible since a common root mod p^K forces p^K | Res); odd p by the verified
double-root structure of f mod p (f ≡ (x−r)²(x−s), r ≢ s, v_p(f(r)) = 1, N(r) ≡ 0 mod p),
whence M_p = 1 — full written argument in §4.

**Step 4 (the constant C).** Combining, with K∞ := max(1+|b₄|+2|b₆|+|b₈|, 4+|b₂|+2|b₄|+|b₆|)
(the triangle-inequality bound on Φ_∞, giving Ψ_∞ ≥ −log(K∞)/3):

    −log(K∞)/3  ≤  θ(P)  ≤  C := c_∞ + Σ_{p | Res} M_p·log(p)/3      for all P ∈ E(Q).

C is computed in Arb to width ~1e-88 (§3); it contains the gp float C.

**Step 5 (box completeness — Lemma A).** If ĥ(P) ≤ C/2 then h(x(P)) ≤ ĥ(P) + C ≤ 3C/2, so
P = (a/d², c/d³) (gcd(a,d)=1) has max(|a|,d²) ≤ e^{3C/2}, hence |a| ≤ e^{2C} and d ≤ e^{C}.
So **every point of canonical height ≤ C/2 lies in the box** |a| ≤ ⌊e^{2C}⌋, d ≤ ⌊e^C⌋
(uses the rigorous C_hi for the floor; the box matches the gp box).

**Step 6 (enumeration + Tate machine).** The box is enumerated by exact integer arithmetic
(c² = a³+Aad⁴+Bd⁶, square test, gcd tests); the count reproduces the gp `npts` exactly.
For each box point and each generator combination, ĥ is enclosed by the **Tate machine**

    ĥ(P) = 4^{−n} h(x(2^nP)) − 4^{−n} θ(2^nP),   θ(2^nP) ∈ [−log(K∞)/3, C],

with x(2^nP) computed by exact rational duplication (Python Fractions).  This gives a
rigorous two-sided enclosure of ĥ(P) (depth n = 9 for the Gram points, adaptive for the box).
Hence cmin (the minimum ĥ on the box, attained at a generator) and

    c := min(C/2, cmin)  is a rigorous lower bound for ĥ on E(Q)∖{0}

(if ĥ(P) < C/2 then P is in the box by Lemma A so ĥ(P) ≥ cmin; else ĥ(P) ≥ C/2 ≥ c).

**Step 7 (Minkowski index bound).** Reg(Γ) = n²·Reg(E(Q)) (sublattice-of-index-n scaling of
the Gram determinant).  Apply Minkowski's convex-body theorem to the standard lattice Z³ ⊂ R³
with the height quadratic form Q(x) = xᵗGram_E x: the open ellipsoid {Q < λ₁}, λ₁ = min ĥ over
nonzero points ≥ c, contains no nonzero lattice point, so its volume (4π/3)λ₁^{3/2}/√Reg(E(Q))
is < 8, i.e. **Reg(E(Q)) > (π²/36)·λ₁³ ≥ (π²/36)·c³**.  Therefore

    n² = Reg(Γ)/Reg(E(Q)) < 36·Reg(Γ)/(π²c³),    i.e.    **n < (6/π)·√Reg(Γ)/c^{3/2} =: B.**

(The constant 6/π is the reciprocal of the Minkowski constant V₃/8 = (4π/3)/8 = π/6.)  Reg(Γ) is
enclosed by a rigorous **box determinant**: the Gram entries ⟨Gᵢ,Gⱼ⟩ = ½(ĥ(Gᵢ+Gⱼ)−ĥ(Gᵢ)−ĥ(Gⱼ))
are rigorous intervals; an interval matrix of covering balls has det enclosing det over the
whole box (corner determinants alone would NOT be rigorous — det is not monotone in the
off-diagonal entries).  A parallelogram-law cross-check ĥ(Gᵢ+Gⱼ)+ĥ(Gᵢ−Gⱼ) = 2ĥ(Gᵢ)+2ĥ(Gⱼ)
is verified per pair.

**Step 8 (exact 2-saturation ⇒ n odd).** For each of the 7 nonzero mod-2 combinations R of
G₁,G₂,G₃, the division quartic q(x) = x⁴−2Ax²−8Bx+A²−4R_x(x³+Ax+B) is tested for rational
roots by the **exact rational-root theorem** on the cleared integer quartic (independent gp
check `two_exact.gp`, both agreeing).  All 7 are NOT in 2E(Q) ⇒ G ∩ 2E(Q) = 2G ⇒
E(Q) = G + 2E(Q) ⇒ H := E(Q)/G satisfies H = 2H ⇒ H[2] = 0 ⇒ **n is odd**.

**Step 9 (conclusion).** n < B and n odd.  If B_rig < 3 then n ≤ 2, so n = 1.  If B_rig < 2
then n = 1 directly.  [Per-curve verdicts in §0 and the per-curve certificates.]

## 3. Rigorous constants and results

**E1** (A=-16, B=1, N=65428), generators (-4,1), (-2,5), (0,1):
- binres = Res(δ₁,δ₂) = 68493170944 = Res(N,D); prime support matches gp.
- c_∞ ∈ [0.1276365666688781731857255152 , …0.12763656] (Arb, N=10; width ~1e-88).
- M_p: M_2=2, M_11=1, M_1487=1 (exact).
- C ∈ [3.8238717601283502519274205639 , …3.82387176] (width ~1e-88).
- box |a|≤2095, d≤45; npts=94 (matches gp).
- cmin ∈ [0.9310257283735 , 0.9311130358453] at (0, 1, 1).
- c_lb ≥ 0.9310257283735…
- **Reg(Γ) ∈ [0.9308668053299 , 0.9310366278525]** (box determinant, Tate depth 9, Arb 300-bit).
- **B_rig ≤ 2.051361673675614432…**  ⇒ n < 3, n odd ⇒ n=1.

**E2** (A=-13, B=4, N=66848), generators (-3,4), (-1,4), (0,2):
- binres = Res(δ₁,δ₂) = 17874620416 = Res(N,D); prime support matches gp.
- c_∞ ∈ [0.1373445600721178088554955515 , …0.13734456] (Arb, N=10; width ~1e-88).
- M_p: M_2=2, M_2089=1 (exact).
- C ∈ [3.1475896009642699438921072336 , …3.14758960] (width ~1e-88).
- box |a|≤541, d≤23; npts=56 (matches gp).
- cmin ∈ [1.0889617153629 , 1.0890373588486] at (-1, 1, 4).
- c_lb ≥ 1.0889617153629…
- **Reg(Γ) ∈ [1.3605999814312 , 1.3607787095199]** (box determinant, Tate depth 9, Arb 300-bit).
- **B_rig ≤ 1.960542283533431698…**  ⇒ n < 2 ⇒ n=1.

**E3** (A=14, B=1, N=88024), generators (0,1), (1,4), (4,11):
- binres = Res(δ₁,δ₂) = 30992898304 = Res(N,D); prime support matches gp.
- c_∞ ∈ [0.1281309532534185568329920315 , …0.12813095] (Arb, N=10; width ~1e-88).
- M_p: M_2=2, M_11003=1 (exact).
- C ∈ [3.6922034875833529879853660381 , …3.69220348] (width ~1e-88).
- box |a|≤1610, d≤40; npts=68 (matches gp).
- cmin ∈ [0.9818715620057 , 0.9819556259752] at (0, 1, 1).
- c_lb ≥ 0.9818715620057…
- **Reg(Γ) ∈ [1.9815329062612 , 1.9817047573488]** (box determinant, Tate depth 9, Arb 300-bit).
- **B_rig ≤ 2.763368680651196138…**  ⇒ n < 3, n odd ⇒ n=1.

**E4** (A=19, B=16, N=274784), generators (1,6), (3,10), (28,150):
- binres = Res(δ₁,δ₂) = 302024986624 = Res(N,D); prime support matches gp.
- c_∞ ∈ [0.1503739578925548506736030002 , …0.15037395] (Arb, N=10; width ~1e-88).
- M_p: M_2=2, M_31=1, M_277=1 (exact).
- C ∈ [3.6318069818233466388846117059 , …3.63180698] (width ~1e-88).
- box |a|≤1427, d≤37; npts=46 (matches gp).
- cmin ∈ [1.3218641238193 , 1.3219514270686] at (1, 1, 6).
- c_lb ≥ 1.3218641238193…
- **Reg(Γ) ∈ [4.5662376526629 , 4.5667901014062]** (box determinant, Tate depth 9, Arb 300-bit).
- **B_rig ≤ 2.685509417005289143…**  ⇒ n < 3, n odd ⇒ n=1.


## 4. Written p-adic M_p argument (odd p)

For an odd prime p | Res with f := x³+Ax+B satisfying f ≡ (x−r)²(x−s) mod p, r ≢ s in F_p,
and v_p(f(r)) = 1 (all verified exactly per curve below):

- For t ∈ Z_p with t ≡ r mod p: write t = r + pu.  f(t) = f(r) + f'(r)pu + O(p²); since
  v_p(f(r)) = 1 and v_p(f'(r)pu) ≥ 1 + v_p(f'(r)) ≥ 2 (f'(r) ≡ 0 mod p), the ultrametric
  gives v_p(f(t)) = 1 exactly.  Hence v_p(D(t)) = v_p(4f(t)) = 1 (p odd) and
  min(v_p(N(t)), v_p(D(t))) ≤ 1, with equality iff v_p(N(t)) ≥ 1.
- For t ≡ s mod p: f'(s) is a unit mod p, so v_p(f(t)) = min(v_p(f(s)), 1) ≤ 1, hence
  min(v_p(N(t)), v_p(D(t))) ≤ 1.
- For t not congruent to a root of f: v_p(D(t)) = v_p(f(t)) = 0, so the min is 0.
- M_p ≥ 1 is attained because N and f share a root mod p (p | Res): at that root r (or s),
  v_p(N) ≥ 1 and v_p(D) = 1 (resp. ≤ 1), giving min = 1.

Hence M_p = 1.  The verified data per odd p (double root r, simple root s, v_p(f(r)),
v_p(N(r)), v_p(N(s))) are logged in `m1_arb_cert.log`.  For p = 2, M_2 is the exact brute
force over t mod 2^(v₂(Res)+1) with the "values ≥ K impossible" check (bad = 0 logged).

- `E1`: p=2: K = v_2(binres)+1 = 9; brute force t mod 2^K: M_2 = 2, bad = 0  [gp M_2 = 2]  OK
- `E1`: p=11: f mod p = (x-8)^2 (x-6), v_p(f(r))=1, v_p(N(r))=1, v_p(N(s))=0 => M_p = 1  [gp M_p = 1]  OK
- `E1`: p=1487: f mod p = (x-883)^2 (x-1208), v_p(f(r))=1, v_p(N(r))=1, v_p(N(s))=0 => M_p = 1  [gp M_p = 1]  OK
- `E2`: p=2: K = v_2(binres)+1 = 13; brute force t mod 2^K: M_2 = 2, bad = 0  [gp M_2 = 2]  OK
- `E2`: p=2089: f mod p = (x-1286)^2 (x-1606), v_p(f(r))=1, v_p(N(r))=1, v_p(N(s))=0 => M_p = 1  [gp M_p = 1]  OK
- `E3`: p=2: K = v_2(binres)+1 = 9; brute force t mod 2^K: M_2 = 2, bad = 0  [gp M_2 = 2]  OK
- `E3`: p=11003: f mod p = (x-9824)^2 (x-2358), v_p(f(r))=1, v_p(N(r))=1, v_p(N(s))=0 => M_p = 1  [gp M_p = 1]  OK
- `E4`: p=2: K = v_2(binres)+1 = 13; brute force t mod 2^K: M_2 = 2, bad = 0  [gp M_2 = 2]  OK
- `E4`: p=31: f mod p = (x-2)^2 (x-27), v_p(f(r))=1, v_p(N(r))=1, v_p(N(s))=0 => M_p = 1  [gp M_p = 1]  OK
- `E4`: p=277: f mod p = (x-232)^2 (x-90), v_p(f(r))=1, v_p(N(r))=1, v_p(N(s))=0 => M_p = 1  [gp M_p = 1]  OK

## 5. Verification and cross-checks

- gp float certify() values (C, cmin, B, Reg, npts, M_p, box) all lie inside the rigorous
  Arb enclosures (logged per curve); binres and Res(N,D) match gp exactly; Res(N,D) and
  binres have the same prime support.
- Box enumeration npts matches gp exactly (E1 94, E2 56, E3 68, E4 46).
- Parallelogram-law check passes for all 3 pairs per curve.
- 2-saturation: Python rational-root engine and gp `two_exact.gp` agree (all 28 combos
  not in 2E(Q)).
- The 150-digit gp `ellheightmatrix` determinants lie inside the rigorous Reg enclosures.

## 6. Reproduction

    cd research/cqrf/problems/millennium/evidence/mw_saturation
    python3.14 m1_arb_cert.py        # rigorous engine -> m1_certificate.json, m1_arb_cert.log
    python3.14 m1_make_certs.py      # -> m1_cert_E1.md ... m1_cert_E4.md
    # gp cross-checks (from tooling/mw_saturation; 300 s cap each, sequential):
    /opt/homebrew/bin/gp -q -f run_certify.gp     # float certify() (E4 reduce-2-sat step is
                                                  # superseded/broken; all height numbers print first)
    /opt/homebrew/bin/gp -q -f two_exact.gp       # exact 2-saturation
    /opt/homebrew/bin/gp -q -f ../evidence/mw_saturation/m1_reg150.gp   # 150-digit Reg record

## 7. Scope and non-claims

- **BSD remains OPEN.** This is a Mordell–Weil certificate only.
- **No #Ш claim** is made, unconditional or conditional.  The exact regulator feeds the
  conditional BSD quotient (S2) only as input; that quotient is NOT asserted here.
- rank = 3 and torsion = 1 are machine-bounded 2-descent inputs (cited), not re-proved.
- The plan's source-note arXiv identifiers (2612.40668, 2612.39903, 2612.39936) are
  **not cited** (unverified).  Cited: Müller–Stumpe, *Archimedean local height differences
  on elliptic curves*, arXiv:1807.04153 (Thm 4.2; read for this work); Cremona–Prickett–
  Siksek, *Height difference bounds for elliptic curves over number fields*, J. Number
  Theory 116 (2006) (the CPS local-height-difference method, as cited in Müller–Stumpe [3]);
  Minkowski's convex-body theorem (standard; proof sketched in Step 7).
- Nothing here touches the Quran stack, the lens/governance layer, or claims outside these
  four curves.  No existing tooling/evidence was edited; new files only.

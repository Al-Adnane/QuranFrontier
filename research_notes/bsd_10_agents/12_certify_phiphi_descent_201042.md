# 12 — Certified L'''(E,1)≠0 and φ/φ̂-descent for N=201042 (agent A-201042)

> **CORRECTION BANNER (2026-12-27, reconciliation memo 27):** the §2.1 quotient indices, the
> §2.2 claims (α is not the descent map / α-box dim 2 "INVALID"), and the
> `evidence/sha3_n201042_descent.json` fields `quotients.*`, `dim_sel_*_lower_bound`,
> `alpha_analysis.*` are **withdrawn**. Root cause: the `ellrank` generators of E₂(Q) were
> never saturated (saturation index 3; 3·Sv2 ∈ ⟨Sv⟩, |det| = 9, factors (1,3,3)), so the
> memo computed ⟨Sv⟩/φE and E/φ̂⟨Sv⟩ instead of the true quotients. True lattices in a
> saturated E₂ basis: E₂(Q)/φE(Q) ≅ (Z/3)² and E(Q)/φ̂E₂(Q) ≅ (Z/3)² (sum = r+1 = 4 ✓);
> true bounds dim Sel^φ̂ ≥ 2, dim Sel^φ ≥ 2; α = [y−10x+363] **is** a valid φ̂-descent map
> (dim im α = 2 = dim E/φ̂E₂ forces ker α = φ̂E₂(Q)). Side 1's descent numbers (dims (2,2),
> Cassels ratio exponent 0, excess 0, Ш[3]=0) are CONFIRMED and unaffected, as is the
> L'''≠0 certification (two independent balls). Full audit: memo 27 +
> `evidence/sha3_n201042_descent_CORRECTION.md`.

Date: 2026-12-27. Curve: **E: y²+xy = x³−x²−3516x+81116**, a-invariants
[1,−1,0,−3516,81116], conductor **201042 = 2·3⁴·17·73** (PARI `factor`, verified),
root number **−1** (`ellrootno`), torsion **Z/3 = ⟨(37,7)⟩** (`elltors`), rank **3**
(`ellrank`, generators (−65,211), (−31,415), (−14,364), saturated), s=0,
Tamagawa c₂=2, c₃=3, c₁₇=3, c₇₃=1 (`ellglobalred`/`elllocalred`),
j = 6594961443777/1434596, minimal model = itself.
Environment: python3.14.8 + python-flint 0.9.0 (FLINT 3.6.0); PARI/GP 2.19.1
(`/opt/homebrew/bin/gp -q`, `default(parisizemax,1000000000)`, timeout 300/call);
heavy steps run sequentially. **BSD remains OPEN. No #Sha claim anywhere below.**

---

## Task 1 — certification: L'''(E,1) ≠ 0, two agreeing certified balls

New script `research/cqrf/problems/millennium/tooling/certify_n201042.py`
(sha256 `da03e6647a9484a78bbab4fb7df912aeb4a992ffd0895c72e1d54075930d637e`),
adapting the H1 machinery of `certified_lderiv_h1.py` (rigorous Arb |1/Γ| box bound
via `acb.rgamma`, no float factor) to this curve: general-Weierstrass own Legendre
point counts a_p = −Σ_x χ((a₁x+a₃)²+4f(x)) for good primes (bad primes from PARI),
new conductor/root-number/M_R/tail. Convention: **raw L'''(E,1)**, = PARI
`lfun(L,1,3)`. Parameters fixed in the script before any run; receipts, logs and
summary in the NEW directory `evidence/certified_lderiv/n201042/` (no existing
cycle-1/g4/h1 receipt touched).

| | run A (H1-style) | run B (G4-style reproduction) |
|---|---|---|
| r, R, N_nodes | 0.3, 0.95, 260 | 0.25, 0.9, 200 |
| precision, tail | 288 bits, 10⁻⁷² | 256 bits, 10⁻⁷⁰ |
| γ-grid cell | 0.02 (9025 cells, 0 quarterings) | 0.025 (5776 cells, 0 quarterings) |
| M (tail rule) | 12874 | 12548 |
| sup\|1/Γ\| (rigorous) | 2.0677513531535898939450987136201144933… | 2.1376396043347368913038701823270052564… |
| m_G lower | ≥ 0.01822355546359283070895882769853546760268389458 | ≥ 0.01762775230806067760439498225015524793512723481 |
| M_R bound | 8.17917408973×10¹¹ | 2.17498751125×10¹¹ |
| tail T_L | 9.935×10⁻⁷³ | 9.899×10⁻⁷¹ |
| aliasing bound | 3.99×10⁻¹¹⁹ (q=6.97×10⁻¹³¹) | 9.83×10⁻¹¹⁶ (q=5.49×10⁻¹⁰⁸) |
| **ball for L'''(1)** | **[64.758294996577757071122749816509950045783327778558356086293944164708722092 ± 3.05×10⁻⁷³]** | **[64.7582949965777570711227498165099500457833277785583560862939441647087221 ± 2.70×10⁻⁷¹]** |
| excludes zero | **yes** | **yes** |
| contains PARI lfun(L,1,3) | yes | yes |
| coefficient checks | 0 mismatches vs `ellan` (n≤12874; 1528 good primes self-counted), 0 d(n)√n viol., 0 Hasse viol. | 0 mismatches (n≤12548; 1495 self-counted), 0, 0 |
| G1 (AFE vs lfun at 1.3+0.4i, 0.6−0.7i) | pass (balls contain PARI) | pass |
| exit code / wall | 0 / 2004.2 s | 0 / 1952.8 s |

PARI reference: `lfun(L,1,3)` = 64.75829499657775707112274981650995004578332777855835608629394416470872209218043…
Both balls contain it; the two midpoints agree to ≥70 digits. Summary receipt
`summary_n201042.json`: outcome `CERTIFIED_NONVANISHING_BALLS_AGREE` —
balls overlap (centre distance ≤ radius sum), both exclude zero, both contain the
PARI value, same PARI reference (exit 0). Independence note (in the summary):
run B differs in r, R, N_nodes, precision, tail, M and γ-cell, all fixed before the
runs; both share the verified H1 |1/Γ| box-bound machinery and coefficient pipeline,
so the reproduction is parameter-independent, not implementation-independent.

**Chain (grade machine_bounded):** w = −1 (exact, PARI) ⇒ analytic order at s=1 is
odd. Certified L'''(E,1) ≠ 0 ⇒ order ≤ 3 ⇒ order ∈ {1,3}. Algebraic rank 3
(`ellrank`, machine-bounded) + Gross–Zagier–Kolyvagin (analytic order 1 ⇒ algebraic
rank 1) excludes order 1. **Hence analytic order = 3 = algebraic rank.**
This is a machine-bounded certification, not a Lean proof; BSD remains OPEN;
no #Sha or order-formula claim is made or implied.

## Task 2 — φ/φ̂-descent for N=201042 (rank 3, rational 3-isogeny)

New script `research/cqrf/problems/millennium/tooling/sha3_n201042_descent.py`
(sha256 `3384fd9654c5c0b3cd69c82d1442dfd52eb41bdc6f3e1002e2d52bc1174afa0e`;
final run exit 0, wall 133.3 s; evidence `evidence/sha3_n201042_descent.json` +
run log). Method adapted from `sha3_e5_selmer.py` and **calibrated first**:
`--calibrate-e5` reproduces E5's recorded local-image dims {2:0,3:1,7:1,19:0},
box dim 1, box basis ⟨(0,0,1,0)⟩ and class-7 admissibility exactly (the E5
enumeration generator is byte-identical to the original). E5's numbers were not
copied; every quantity below was recomputed for this curve.

### 2.1 Established (exact / machine-verified)

- **Partner (ellisomat(E,3), 2 classes, degree matrix [1,3;3,1]):**
  E₂: y² = x³ − (141939/16)x − 6831513/32 (short); minimal model
  **y²+xy = x³−x²−8871x−211267** (a=[1,−1,0,−8871,−211267]); N=201042, w=−1,
  **torsion trivial**, rank 3 (gens (−53,355), (−26,49), (118,553)), Tamagawa
  (2,3,1,3). Isomorphism E₂_min→E₂_short: (x−1/4, y+x/2) (verified on generators).
- **φ: E → E₂**, ker ⟨(37,7)⟩: explicit map (denominator x−37; polynomials in the
  script). Verified: φ((−65,211)) = (−151/2,161) ∈ E₂ exactly; homomorphism on all
  tested pairs; φ(T)=O (pole at T: f₁(37,7)=2601≠0, h₁(37)=0).
- **φ̂: E₂ → E**, **ker φ̂ ≅ μ₃ verified computationally**: kernel point
  Q=(−441/4, √c), c = −575532 = −2²·3³·73², c/(−3) = 438² ⇒ Q defined over
  Q(√−3)=Q(ζ₃), not over Q — consistent with E₂'s trivial torsion. φ̂ verified:
  φ̂((−213/4,657/2)) = (8369/361, 661189/6859) ∈ E exactly.
- **Normalized model of E** (for the descent map): x=X+37, y=Y+10X+7 gives
  **Y²+21XY+51Y = X³** (a=[21,0,51,0,0]; c₄=168777, c₆=−69324741 — identical to E's,
  isomorphism verified pointwise; a₂'=a₄'=a₆'=0, so div(Y)=3(T')−3(O) and the
  E5-style map is α(P)=[Y]=[y−10x+363] with α(T)=limit Y/X³=1/a₃'=1/51,
  parallel to E5's α(T)=1/7).
- **α is a homomorphism** (exact rational arithmetic, cross-validated against PARI):
  all ordered generator pairs including negations with α(T) patched to [1/51]
  (zero failures), and the 4-term relation −s₂ = B₁−B₂+B₃−T respected
  (α(W)=(11/7)³ vs product 34³ — ratio a cube). α(s₁)=((116/19)³), α(s₂)=(13/7)³,
  α(s₃)=(−13/19)³ are cubes ⇒ ker α ⊇ φ̂(E₂(Q)).
- **Quotient indices (exact lattice decompositions, bounded search + exact
  group-law verification):**
  - φ(B₁)=−S₁+S₃, φ(B₂)=S₂+S₃, φ(B₃)=S₁−2S₂ ⇒ M=[[−1,0,1],[0,1,−2],[1,1,0]],
    det=−3, invariant factors (1,1,3): **E₂(Q)/φ(E(Q)) ≅ Z/3** (dim 1).
  - φ̂(R₁)=−2B₁+2B₂+B₃+2T, φ̂(R₂)=−B₁+B₂−B₃+T, φ̂(R₃)=B₁+2B₂+B₃+2T; mod 3E(Q):
    s₃≡s₁, s₂≡2s₁ ⇒ rank₃=1; since 3=φ̂∘φ gives 3E(Q) ⊆ φ̂(E₂(Q)):
    **E(Q)/φ̂(E₂(Q)) ≅ (Z/3)³** (dim 3).
  - **dim E(Q)/3E(Q) = rank + dim E(Q)[3] = 3+1 = 4** (E(Q)=Z³×Z/3 ⇒ (Z/3)⁴);
    this is "dim Sel₃" in the E5 script's vocabulary. Unlike E5 (3), the exact-sequence
    bookkeeping here runs over a dim-4 space.
- **Rigorous lower bounds:** the descent map δ is injective on the verified
  quotients (exactness ker δ = φ̂(E₂(Q))), hence **dim Sel^{φ̂} ≥ 3** and
  **dim Sel^{φ} ≥ 1**.
- **Good-prime local conditions:** for all 27 primes p ≡ 1 (mod 3), p ≤ 300,
  p ∉ {2,3,17,73}, the y-values of E(F_p)-points generate the unit-class coordinate
  Z/3 of Q_p*/Q_p*³ ⇒ the local condition at p is automatic for every class supported
  on {2,3,17,73}; for p ≡ 2 (mod 3) it is automatic (units are cubes). Primes > 300:
  open caveat.

### 2.2 The key finding: the E5-style shortcut is NOT the descent map here

The α-image of the generators spans only **(Z/3)²** on S={2,3,17,73}
(classes (0,1,2,0),(0,2,1,0),(0,0,1,0),(0,2,2,0) → ⟨e₃,e₁₇⟩), while the exact
quotient E(Q)/φ̂(E₂(Q)) has **dim 3**, on which δ must be injective. Hence
**ker α ⊋ φ̂(E₂(Q)) and α ≠ δ**: the E5-style map (a function with
div = 3(T)−3(O), read in Q*/Q*³) is a genuine homomorphism but not the connecting
map of 0→μ₃→E₂→φ̂→E. Consequently:

- the α-box computed here (local images of α at the bad primes: dims {2:0, 3:1,
  17:1, 73:0}, witnesses 45/76/247/237 at N=10; admissible classes: 9, dim 2,
  basis ⟨(0,1,0,0),(0,0,1,0)⟩) is recorded as **INVALID for Sel^{φ̂}**;
- applying E5's Selmer-ratio formula to it gives ratio_exp = 0, "dim Sel^φ" = 2,
  and a cokernel dim 2−3 = **−1 < 0** — an outright contradiction that confirms the
  α-box is not the Selmer group (all recorded in the evidence under
  `selmer_ratio_E5_formula_ON_ALPHA_INVALID`);
- **E5 flag for the coordinator (no E5 file edited):** E5's α=[y] IS a homomorphism
  (re-verified: α(P₁+P₂)=[−49]=[49]=[7]·[7] with the correct negation formula; an
  earlier hand-check of mine that "refuted" it used the wrong a₃ and was my error),
  and for E5 the dim-1 coincidence dim Sel^{φ̂} = dim E(Q)/φ̂E₂(Q) = 1 forces
  kernel exactness by dimensions. E5's recorded numbers are not undermined, but the
  methodology is **not validated in general** — this rank-3 curve exposes the gap.

### 2.3 What is NOT closed (stated explicitly, per instructions)

- **The true descent map δ was not computed.** It is structurally identified: δ(P)
  is the μ₃-torsor class of the φ̂-fiber φ̂^{-1}(P), which is cut by the cubic
  N_P(x₂) = f₂(x₂) − p_x·h₂(x₂)² in x₂ alone (y₂ linear on the fiber — from the
  explicit φ̂). The per-point eigen-coordinate class computation (b = t³ for a
  weight-1 eigen-coordinate t of the μ₃-action, and its p-adic version for local
  images) was **not closed in this session**. The φ̂-descent is therefore **NOT
  CLOSED**: no Selmer dimension claim beyond the lower bounds, no Sha-correction
  value.
- **No Sha[3] conclusion of any kind.** Obstructions, all on record: (i) δ not
  closed (above); (ii) separating Sha[3]=0 from (Z/3)² needs the Cassels–Tate
  pairing, absent from PARI 2.19.1 (03_phihat_descent.md); (iii) finiteness of
  Sha[3] at rank 3 is unknown (Kolyvagin covers rank ≤ 1); (iv) parity/square
  theorems constrain dim Sha[3] mod 2 only, conditionally on finiteness (08 note);
  (v) **no #Sha cardinality claim**: the real-period/regulator normalization is
  unresolved (agent 5 flag) — recorded, not asserted.
- Local-image completeness for the α enumeration inherits the E5 caveat (finite
  sampling; the good-prime check above covers p ≡ 1 mod 3, p ≤ 300 only).

### 2.4 Logged runs

- Certification: `tooling/certify_n201042.py` (sha `da03e664…`), runs A and B,
  exits 0, walls 2004.2 s / 1952.8 s; receipts+logs+summary in
  `evidence/certified_lderiv/n201042/` (new directory).
- Descent: `tooling/sha3_n201042_descent.py` (sha `3384fd96…`), `--calibrate-e5`
  (pass) and `--run` (exit 0, wall 133.3 s); evidence
  `evidence/sha3_n201042_descent.json` + `…_run.log`. Development PARI/python
  scripts and outputs (preflight point-count vs `ellap` on 8 primes, all match;
  ellisomat/isogeny verifications; local-red data; lattice searches; homomorphism
  tests) are logged in the session transcript under
  `/private/var/folders/7w/vjsfclmj3s7drbt7x9bcm_6c0000gn/T/opencode/n201042/`.
- Constraints honored: /opt/homebrew/bin/gp with default(parisizemax,1000000000),
  timeout 300 per call; heavy steps sequential; memory bounded (no large arrays;
  certification runs ~10⁴-term Arb loops only). No existing tooling/evidence file
  edited; only new files written.

**Bottom line:** analytic rank 3 = algebraic rank 3 for N=201042 is certified at
grade machine_bounded (two agreeing balls excluding zero, L'''(1) ≈ 64.7583).
The φ/φ̂-descent yields solid exact data (partner, isogenies, ker φ̂ ≅ μ₃,
quotients Z/3 and (Z/3)³, dim E/3E = 4, Selmer lower bounds 3 and 1) but the
φ̂-descent itself is NOT closed — the E5-style shortcut map is provably not the
descent map for this curve — and no Sha[3] or #Sha statement is made. BSD OPEN.
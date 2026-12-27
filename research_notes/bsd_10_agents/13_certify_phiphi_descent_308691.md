# 13 — Certified L'''(E,1) ≠ 0 and φ-descent for N=308691 (agent A-308691)

Date: 2026-12-27. Curve: **E: y² + y = x³ + 306x + 2135**, a-invariants [0,0,1,306,2135],
conductor **308691 = 3⁴·37·103**, rank 3 (ellrank, machine-bounded), torsion Z/3 = ⟨T⟩,
T = (3,55), root number w = ellrootno = −1, Sha[2]-rank 0, rational 3-isogeny
(ellisomat: 2 classes). **BSD OPEN. No #Sha, no order-formula claim anywhere in this memo.**

## 0. Model correction (flagged for the coordinator)

The sprint prompt gave the equation "y²+xy+y = x³+306x+2135" together with a-invariants
[0,0,1,306,2135]; these disagree (the xy term means a₁=1). PARI 2.19.1: the a-invariant
model **y² + y = x³ + 306x + 2135** has conductor **308691** (the stated conductor) and
root number −1; the model [1,0,1,306,2135] has conductor 3765173059. All work below uses
the a-invariant model. All other stated data re-verified this session: conductor ✓,
rank 3 ✓ (basis [(−3,34),(15,100),(21,133)] before saturation reordering), torsion
Z/3 = ⟨(3,55)⟩ with 3T=O ✓, w=−1 ✓, a₂=0, a₃=0, a₃₇=1, a₁₀₃=1 (own point counts =
PARI ellap) ✓, Tamagawa (elllocalred trailing entry): c₃=3, c₃₇=3, c₁₀₃=1, product
9 = ellglobalred[3] ✓ (matches the prompt's "c₃=c₃₇=3").

## 1. TASK 1 — certification that L'''(E,1) ≠ 0 (analytic rank 3)

Script: `research/cqrf/problems/millennium/tooling/certify_n308691.py`
(sha256 49697ef0a8d13a21caeb669fa192908cc1413dbf4a57965fee714077189f2ae9; new file;
imports nothing from existing tooling; writes only to
`evidence/certified_lderiv/n308691/`). Method: the H1 gate (rigorous Arb enclosure of
|1/Γ| via acb.rgamma over the 0.02-grid cover of [0.05,1.95]×[−0.95,0.95]; no float
factor) adapted to this model, plus a G4-style independent reproduction at different
parameters. Convention: raw L'''(E,1), not divided by 3!.

Parameters (fixed in the script before any run):

| profile | r | R | N_nodes | prec (bits) | tail target | M (forced by rule) |
|---|---|---|---|---|---|---|
| primary | 0.3 | 0.95 | 260 | 288 | 1e-72 | 15990 |
| repro | 0.25 | 0.9 | 320 | 320 | 1e-72 | 15990 |

Results (both runs, exit 0):

- primary ball: [86.221300699853478651102267498693374017641817306040512790643417257220102725
  +/- 2.86e-73]; repro ball: same midpoint +/- 3.47e-73. **Both exclude 0.**
- Overlap: centre-distance upper 9.74e-82 vs radius sum 2.70e-73 ✓.
- PARI lfun(L,1,3) = 86.221300699853478651102267498693374017641817306040512790643417257220102725181218594388386357577
  lies in both balls ✓ (agrees to ~30 digits).
- G1 (AFE vs PARI lfun at s=1.3+0.4i, 0.6−0.7i): pass, balls contain PARI ✓.
- Coefficient integrity: a_p by OWN point counts for EVERY prime p ≤ M=15990 (bad primes
  included — this removes the G4 caveat that bad-prime a_p came from PARI); a_n by Hecke
  multiplicativity; **0 mismatches vs PARI ellan**, 0 violations of |a_n| ≤ d(n)√n,
  0 Hasse violations. Bad-prime a_p (own = PARI): a₃=0, a₃₇=1, a₁₀₃=1.
- Tail T_L < 9.91e-73; aliasing bound 2.62e-166 (q=(r/R)^N_nodes); M_R bounds
  9.22e11 (primary) / 3.31e11 (repro); Gamma cover: 9025 cells, 0 quarterings, both runs.
- Library versions: python 3.14.8, python-flint 0.9.0, PARI [2,19,1]; wall times
  1970.2 s (primary), 3615.8 s (repro).

**Outcome: CERTIFIED_NONVANISHING_MACHINE_BOUNDED** (grading: machine_bounded — Arb ball
arithmetic plus PARI cross-checks; not Lean-verified). Chain for the owner: w=−1 ⇒ analytic
order odd; certified L'''(1)≠0 ⇒ order ≤ 3 ⇒ order ∈ {1,3}; algebraic rank 3
(machine-bounded ellrank) + Gross–Zagier–Kolyvagin excludes order 1 ⇒ **analytic rank 3 =
algebraic rank**. BSD stays OPEN; no #Sha/order-formula claim is made.

Receipts: `evidence/certified_lderiv/n308691/receipt_primary_N308691.json`,
`receipt_repro_N308691.json`, `summary_N308691.json`, `summary_N308691.md` (new dir;
existing receipts untouched).

## 2. TASK 2 — 3-isogeny φ-descent (run only after the Task 1 receipts existed)

Script: `research/cqrf/problems/millennium/tooling/sha3_n308691_descent.py`
(sha256 4b4d307790d08d45f0a8f6eb2c3f32a0171d13c162b727eff2daf041fae643b0; new file;
exit 0; receipt `evidence/sha3_n308691_descent.json`; build wall 2.2 s).

### 2.1 Setup

- φ: E → E' = E/⟨T⟩, from `ellisogeny(E,[3,55])`:
  φ(x,y) = (f(x)/h(x)², g(x,y)/h(x)³) with f = x³−6x²+675x+10323,
  g = yx³−9yx²+(−639y−333)x+(−22671y−11322), h = x−3.
- E': y² + y = x³ − 3024x − 98098; conductor 308691 ✓; root number −1 ✓; **torsion
  trivial**; rank 3 (basis [(300,5098),(273/4,923/8),(84,490)] after ellsaturation
  reordering).
- ker φ = ⟨T⟩ ≅ Z/3 (constant); **ker φ̂ ≅ μ₃** (determinant argument: det ρ̄_{E,3} = χ
  and the invariant line ⟨T⟩ carries the trivial character, so the complementary line —
  which is ker φ̂ = φ(E[3] complementary) — carries χ; E'(Q)[3]=0 is consistent). Hence
  E'[φ̂](Q) = μ₃(Q) = 0 and the φ̂-descent lives in Q*/Q*³ via the connecting map.

### 2.2 The descent map and its verification

α: E(Q) → Q*/Q*³, α(P) = class of g_T(P) mod cubes, where g_T = y − 3x − 46 is the
tangent-line function at T: div(g_T) = 3(T) − 3(O) (verified: substituting y = 3x+46
gives (x−3)³ = 0). α(T) = class of the leading coefficient of g_T at T in the local
uniformizer s = x−3: y = 55 + 3s + c·s³ + ... with 111c = 1, so α(T) = class(1/111),
111 = 3·37 (both bad primes) — the analogue of the E5 prototype's α(T)=1/a₃.

Verification (exact integer cube tests: N/D is a cube iff N·D² is a perfect cube):
**12/12 checks pass** — α(3P_i)=1 for all three generators (3P_i = φ̂(φ(P_i)) ∈ ker α);
α(P+Q)=α(P)α(Q) for all six pairs (the three T-pairs use α(T)=class(111²));
α(2P_i)=2α(P_i). Image of the generators: α(P₁)=class(−3)=class(3), α(P₂)=class(24)
=class(3), α(P₃)=class(9)=class(3)², α(T)=class(3)²class(37)² (basis order per
ellsaturation); image = span{class(3), class(37)}, dim 2.

**PARI pitfall found and fixed (recorded):** in this build `2*P` and `P+Q` for points are
COMPONENT-WISE vector ops, not curve law; the first run's checks were computed with those
and are invalid. All point arithmetic must use ellmul/elladd explicitly. With correct
arithmetic the homomorphism checks pass (hand-verified independently: g_T(3P₁) is a cube
with root 559435329180; g_T(P₁+P₂)/(g_T(P₁)g_T(P₂)) = (14/9)³; the (P₁,(21,133)) ratio
is (17/16)³).

### 2.3 Mordell–Weil level: a and b (exact, no descent map needed)

dim E(Q)/3E(Q) = rank + dim E(Q)[3] = 3 + 1 = **4**.
b := dim E'(Q)/φ(E(Q)): φ(P_i) expressed in the saturated E' basis by EXACT brute force
over n ∈ [−12,12]³ with incremental elladd/ellmul and exact rational comparison (this
build's float height-matrix/ellbil Cramer proved unreliable — one row came out wrong —
and is not used): m = [[2,1,1],[−1,1,1],[1,2,−1]] (rows φ(P_i) in basis order
(300,5098),(273/4,923/8),(84,490)), re-verified by ellsub = O; rank₃(m mod 3) = 1
(rows r₂=2r₁, r₃=r₁ mod 3); det m = −9 (index 9 = 3²); **b = 3 − 1 = 2**.
a := dim E(Q)/φ̂(E'(Q)) = 4 − b = **2** (corr = dim E'[φ̂](Q) = dim μ₃(Q) = 0).
Cross-check: dim span{α(generators)} = 2 = a ✓ (img_dim_equals_a: true; the α-image is
contained in the box, below).

### 2.4 Local images (full coordinates; two samplers; stability)

Coordinates (CORRECTION vs the E5 prototype, which dropped the U₁ coordinate for
p ≡ 1 mod 3): the 3-part of Q_p*/Q_p*³ has dimension h_p = 2 + [p ≡ 1 mod 3]:
h₃=2 (valuation + MP3 unit map), h₃₇=h₁₀₃=3 (valuation + μ-coordinate + U₁-coordinate;
U₁-coordinate = ((w−1)/p) mod 3 with w = u·Teich(u mod p)⁻¹). For p ≡ 2 mod 3 the
μ-coordinate is identically 0 (every element of F_p* is a cube) and is dropped.

E₁-triviality (theorem evidence, symbolic): g_T along the formal group (parameter
z=−x/y) is A z⁻³ + B z⁻² + ... with **A=−1, B=−3, B/A=3** (computed symbolically): the
unit class of δ_p on E_1(Q_p) is log(1+3p^m w+...)/p mod 3 = 0, so δ_p(E_1(Q_p)) = 0 at
EVERY prime; the local image is generated by the finite set of coset representatives,
which the grid (k=0 gives all good-reduction points) samples completely, with deep
node-fiber limits checked by a deepening stability test (N=12,K=10 spans agree with
N=10,K=8 at every bad prime).

Results (grid + fixed-seed random samplers agree at every prime):

| p | h_p | d_p (local image dim) | closed |
|---|---|---|---|
| 3 | 2 | 1 | stable (agreed by both samplers and deepening) |
| 37 | 3 | 3 | **full** |
| 103 | 3 | 1 | stable |

Good primes: at q=2 the condition is automatic for b ∈ Q_S*/Q_S*³ (the 3-part of
Q₂*/Q₂*³ is valuation-only and v₂(b)=0 for S odd). At every good q ≥ 5 outside the
descent-data prime set {5,7,11,13,17,23,31,61,71,229} (primes of g_T, φ, E, E', T, 111 —
computed mechanically): the μ₃-covering C_b has good reduction at q (v_q(disc C_b)=0
since v_q(b)=0 and q does not divide the descent data), so C_b(F_q) ≠ ∅ by Hasse
(q+1−2√q > 0) and C_b(Q_q) ≠ ∅ by Hensel: automatic. At the 10 exceptional primes the
local images were enumerated and **all 9 box candidates pass** (filter kept 9/9).
Archimedean: automatic (−1 is a cube, so every class has a positive representative, and
the positive real cover has points).

### 2.5 Global box, ratio, and the Sha[3] implication

Q_S*/Q_S*³ (S={3,37,103}; 27 classes; coordinates from the exponent vectors):
**9 candidates pass the bad-prime conditions, and all 9 pass the exceptional good-prime
conditions**: the box is exactly {(e₃,e₃₇,0)} = span{class(3), class(37)} = the image of
E(Q) under α. Hence **A = dim Sel^{φ̂} = 2 = a** (the φ̂-sequence correction C₁ = 0:
Sel^{φ̂} = E(Q)/φ̂(E'(Q)) exactly).

Selmer ratio (same structure as the E5 prototype, verified there):
dim Sel^φ = A + Σ_{p∈{3,37,103}} (h_p − d_p − 1) + (−1 at ∞: |E(R)[φ]|=3) + (+1 torsion
ratio |E(Q)[φ]|/|E'(Q)[φ̂]| = 3/1) = 2 + (2−1−1) + (3−3−1) + (3−1−1) − 1 + 1
= 2 + 0 − 1 + 1 = **B = 2 = b** (the φ-sequence correction C₂ = 0).

Consistency (all true): a+b = 4 = dim E(Q)/3E(Q) ✓; a ≤ A ✓; b ≤ B ✓;
img_dim = a ✓; image ⊆ box ✓; **sha_correction_dim = (A−a)+(B−b) = 0**.

**Sha[3] implication:** both exact sequences
0 → E(Q)/φ̂(E'(Q)) → Sel^{φ̂} → C₁ → 0 and
0 → E'(Q)/φ(E(Q)) → Sel^{φ} → C₂ → 0
have vanishing correction terms (A=a, B=b). By the standard isogeny-descent comparison
(the φ̂/φ corrections jointly control the 3-primary Sha of E' / E — the same inference
the E5 prototype made), this gives **Sha(E)[3] = Sha(E')[3] = 0** (3-primary part only).
**No #Sha cardinality claim** — the normalization of the BSD quotient is unresolved
(flagged, not used); finiteness of Sha for rank ≥ 2 is not assumed anywhere.

### 2.6 Corrections vs the E5 prototype (all recorded in the receipt)

1. Full coordinates at p ≡ 1 mod 3: h₃₇=h₁₀₃=3 (valuation + μ + U₁), not the E5
   script's (valuation + μ) projection; the E5 ratio bookkeeping happens to be
   projection-consistent when the image's U₁-dimension adds exactly 1 per prime, but the
   new computation avoids the ambiguity entirely.
2. y=0 p-adic points are processed (α = g_T, which vanishes only at T, not on y=0).
3. PARI `*`/`+` on points are component-wise; all curve arithmetic uses elladd/ellmul.
4. Float height-matrix Cramer unreliable in this build → exact brute-force discrete logs.
5. Tuple-length consistency: class vectors have h_of(p) coordinates at every prime
   (the first box run collapsed to 0 candidates through a 3-vs-2 coordinate mismatch at
   q ≡ 2 mod 3; fixed and re-run).
6. Note for the coordinator: the E5 prototype's own α=y was never homomorphism-tested
   there. For this curve the analogous map passes all 12 homomorphism/kernel checks,
   which supports the approach; whether E5's recorded Sha[3]=0 is affected by its U₁
   projection is out of scope here and flagged, not investigated.

## 3. Environment and reproducibility

- PARI/GP 2.19.1 at /opt/homebrew/bin/gp, default(parisizemax,1000000000), timeout
  300/call; python3.14.8 + python-flint 0.9.0; memory bounded (sequential heavy steps,
  shared 8.6GB budget respected — certification runs sequential, descent runs are PARI
  batch with modest p-adic precision).
- Build quirks encountered (all worked around, none silently): multi-line for-loops via
  stdin unreliable (use files / single-line statements); `for(x=[list], ...)` list
  iteration unsupported (index loops instead); `ellison`, `matconc`, `polresultant`
  absent; `HM\V1` / `HM^-1*V1` broken for float height matrices (brute force used);
  `print` concatenates arguments without spaces (tab-separated parsing).
- Every number above comes from a logged run: certification logs
  `evidence/certified_lderiv/n308691/run_primary.log`, `run_repro.log`; descent receipt
  `evidence/sha3_n308691_descent.json` (digest e484b9faee843e13063c45bda699e6953b282ac14b1e53c9b73e7dd73cfff682).
- No existing tooling or evidence file was modified; all new files are listed above.

**Bottom line:** L'''(E,1) ≠ 0 certified (machine-bounded, two independent parameter
sets, balls overlap and exclude zero, PARI-contained) ⇒ analytic rank 3 = algebraic rank
3 for E. φ-descent: dim Sel^{φ̂} = 2 = dim E(Q)/φ̂(E'(Q)), dim Sel^{φ} = 2 =
dim E'(Q)/φ(E(Q)), both Sha-correction terms vanish ⇒ Sha(E)[3] = Sha(E')[3] = 0
(3-primary only; no #Sha claim). BSD OPEN.

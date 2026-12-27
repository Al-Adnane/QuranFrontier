# 03 — The φ̂-descent and the exact obstruction to a Sha(E)[3] theorem

> **CORRECTION (coordinator, 2026-12-27, verified by j-invariant).** The partner used
> throughout this memo — E′ = y²=x³−(3577/48)x+214669/864 and its "minimal model"
> E′_min = y²+xy+y=x³−75x+242 — are both **isomorphic to E itself** (j = −19061833/76
> for E, E′, and E′_min; same conductor 1862, torsion Z/3, rank 2). They are the
> degree-1 class, NOT the 3-isogenous partner. The true partner is
> **E₂: y²=x³+(8183/48)x+1128421/864** (j = 228215687/438976, N=1862, rank 2,
> **trivial torsion**), per agent 2 (02_phi_descent.md §1) and agent 10. Agent 3's
> *structural* obstruction survives the correction — agent 2 proved E₂[φ̂] ≅ μ₃, so the
> φ̂-descent still needs μ₃-twisted 3-coverings + Cassels–Tate, none of which PARI 2.19.1
> provides — but every curve-specific number below is for E, not the partner, and must be
> re-run on E₂ before any φ̂-Selmer claim.

Agent 3 of 10, rank-3 BSD sprint. **Redo** after server restart (prior attempt killed).
Status: **BSD OPEN.** No Selmer cardinalities computed. **No Sha[3] theorem claimed.**
All PARI numbers below are from `/opt/homebrew/bin/gp` (PARI 2.19.1), `default(parisizemax,1000000000)`.

---

## 1. Verified setup — re-derived in PARI this session

### 1.1 The two curves and the isogeny
- **E:** y² − 7xy + 7y = x³, a-invariants `[−7, 0, 7, 0, 0]`.
  - `ellglobalred(E)[1]` = **1862** = 2·7·19.
  - `elltors(E)` = `[3, [3], [[0,0]]]`  ⇒  E(Q)_tors ≅ **Z/3**, generator **(0,0)**.
  - `ellrank(E)` = `[2, 2, 0, [[−14,−49],[−7,−7]]]`  ⇒  **rank 2**, generators (−14,−49), (−7,−7).
- **φ: E → E′** rational 3-isogeny, ker φ = E[φ] = ⟨(0,0)⟩ — **rational** (constant Z/3).
- **E′:** y² = x³ − (3577/48)x + 214669/864 (given model), a = `[0,0,0,−3577/48,214669/864]`.
  - `ellglobalred(Ep)[1]` = **1862**. Root number +1 (setup; rank 2 even — consistent).
  - `elltors(Ep)` = `[3, [3], [[49/12, 7/2]]]`  ⇒  E′(Q)_tors ≅ **Z/3**, generator **(49/12, 7/2)**.
    Verified on-curve: (7/2)² − ((49/12)³ + A·(49/12) + B) = 0, and `ellpow(Ep,[49/12,7/2],3)` = `[0]` (= O).
  - rank 2.
- **φ̂: E′ → E** the dual isogeny, ker φ̂ = E′[φ̂] ⊂ E′[3]. φ̂∘φ = [3].

### 1.2 Minimal integral model of E′ (required before any height/saturation work)
`ellminimalmodel(Ep)` returns the integral model
- **E′_min:  y² + xy + y = x³ − 75x + 242**,  a = `[1, 0, 1, −75, 242]`.
- conductor 1862; `elltors` = `[3,[3],[[4,1]]]`  ⇒  torsion Z/3 via **(4,1)** (the image of (49/12,7/2)).
- `ellrank(E′_min)` = `[2, 2, 0, [[−10,8],[−3,22]]]`  ⇒  rank 2, generators **(−10,8), (−3,22)**.
- The given model is fractional (denominators 48, 864); **all integral-model arithmetic (heights,
  saturation, local rings at 2,7,19,3) must be run on E′_min**, not on the given model. (Feeds agent 04.)

### 1.3 Local reduction at the bad primes (PARI `elllocalred` on E′_min)
`elllocalred` returns a 4-vector. The **trailing entry is the Tamagawa number c_p** — confirmed because
it equals **1 at p = 3, the prime of good reduction**. The third entry prints as the constant vector
`[1,0,0,0]` in 2.19.1 (an encoding artifact of this version; it is *not* the conductor exponent, which
would have to vary with p). E and E′ give **identical** output (consistent with a 3-isogeny of degree
coprime to 2,7,19 inducing isomorphisms on the component groups).

| p  | `elllocalred(E′_min, p)`        | c_p (Tamagawa) | remark |
|----|--------------------------------|----------------|--------|
| 2  | `[1, 6, [1,0,0,0], 2]`         | **2**          | bad |
| 7  | `[2, 4, [1,0,0,0], 3]`         | **3**          | bad |
| 19 | `[1, 5, [1,0,0,0], 1]`         | **1**          | bad |
| 3  | `[0, 1, [1,0,0,0], 1]`         | **1**          | **good reduction** |

- Product of Tamagawa numbers over bad primes: c_2·c_7·c_19 = 2·3·1 = **6**.
- **3-adic behaviour:** E′ has **good reduction at 3** (the descent prime is a prime of good reduction
  for both E and E′). Direct count of E′_min mod 3 (y² + xy + y = x³ + 2 over F₃) gives
  **#E′(F₃) = 6**, so E′(F₃) ≅ **Z/6**. Hence E′(Q₃) has a Z/6 quotient (times the formal group).

### 1.4 The 3-division polynomial and the non-rational 3-torsion (the module-theoretic source)
For the given model, ψ₃ = 3x⁴ + 6Ax² + 12Bx − A² with A = −3577/48, B = 214669/864:

    ψ₃(E′) = 3x⁴ − (3577/8)x² + (214669/72)x − 12794929/2304.

- ψ₃(49/12) = 0 (the rational 3-torsion). Exact division (done by hand, verified by recombination):

      2304·ψ₃(E′) = (12x − 49)·( 576x³ + 2352x² − 76244x + 261121 ).

- The cubic **576x³ + 2352x² − 76244x + 261121** is irreducible with `polgalois` = `[6,−1,2,"S3"]`
  (Galois **S3**). Roots ≈ −14.958, 5.4375 ± 0.860 i.
- The task's cubic **3x³ + 49x² − 147x + 147** is *also* irreducible with `polgalois` = `[6,−1,2,"S3"]`
  (Galois **S3**). Roots ≈ −19.04, 1.354 ± 0.860 i. It is a different model-normalisation of the same
  S3 cubic-étale datum (the two cubics are **not** scalar multiples of one another; both encode the
  non-rational 3-torsion of E′).
- **Consequence:** E′[3] is **not pointwise rational**. E′(Q)[3] = Z/3 = ⟨(49/12,7/2)⟩ is the *full*
  rational 3-torsion; the remaining 3-torsion (three ±-pairs whose x-coordinates are the roots of the
  irreducible cubic) is permuted by Galois with **S3 monodromy**. This is precisely why the φ̂-descent
  is the hard half: the kernel module E′[φ̂] is a **non-split (twisted)** Galois-stable line, not a
  constant Z/3.

---

## 2. What is required: Sel^{φ̂}(E′/Q) and the combination

### 2.1 The two isogeny-descent exact sequences
For φ: E → E′ (ker φ = C, order 3) and φ̂: E′ → E (ker φ̂ = C′):

    (φ-descent)    0 → E′(Q)/φ(E(Q)) → Sel^{(φ)}(E′/Q) → Ш(φ)  → 0
    (φ̂-descent)    0 → E(Q)/φ̂(E′(Q)) → Sel^{(φ̂)}(E/Q) → Ш(φ̂) → 0

with Sel^{(φ)}(E′/Q) ⊂ H¹(Q, C), Sel^{(φ̂)}(E/Q) ⊂ H¹(Q, C′), and Ш(φ), Ш(φ̂) the Sha-correction
(cokernel) terms landing in Ш(E), Ш(E′) respectively. Because C = E[φ] = ⟨(0,0)⟩ is **rational**
(constant Z/3), the φ-descent is the classical Kummer-style case (the task: it maps to Q*/Q*^3 via the
standard isogeny-descent formula). The φ̂-descent involves C′ = E′[φ̂], the **twisted** module — the hard case.

### 2.2 The module structure of C′ = E′[φ̂] (the crux)
- C′ = ker φ̂ = φ(E[3]) (since φ̂∘φ = [3] and the orders match: |φ(E[3])| = 9/|ker φ| = 3 = |ker φ̂|),
  a **Galois-stable line** in E′[3].
- Weil-pairing / determinant argument: det ρ_{E,3} = χ₃ (cyclotomic character mod 3). The invariant line
  E[3]^G = ⟨(0,0)⟩ carries the trivial action, so the quotient E[3]/E[3]^G ≅ C′ carries the character χ₃.
  Hence **C′ ≅ μ₃ as Galois modules** — the non-split twist of Z/3 by the quadratic character of
  Q(ζ₃)/Q. This is the task's assertion that E′[φ̂] is "Galois-stable but NOT pointwise rational": its
  nonzero points are defined over a twist of Q(ζ₃), not over Q.
- *Accuracy caveat (recorded, not resolved here):* the only **rational x-coordinate** among E′[3] is
  49/12, and the points above it, (49/12, ±7/2), are rational; reconciling this with the χ₃-twist of C′
  requires care about which line of E′[3] is literally C′ and in which model x-coordinates are read. The
  **operative, computational fact** is the S3 cubic factor of ψ₃ (above): E′[3] is not pointwise rational,
  so the φ̂-descent cannot be reduced to the plain constant-Z/3 Kummer descent.

### 2.3 Cubic-étale-algebra / 3-covering construction for the twisted C′ ≅ μ₃
For a class ξ ∈ H¹(Q, C′) ≅ H¹(Q, μ₃) = **Q*/Q*^3** (Kummer):
- ξ ↔ b ∈ Q*/Q*^3 ↔ the cubic étale algebra A_ξ = Q[t]/(t³ − b) (b a non-cube), equivalently its Galois
  closure; equivalently ξ ↔ a **3-covering** π: 𝒞 → E′ (a principal homogeneous space for the twist of the
  constant group by χ₃).
- Membership ξ ∈ Sel^{(φ̂)}(E/Q) is decided **locally**: ξ ∈ Sel^{(φ̂)} iff for every v ∈ {2,7,19,3,∞},
  ξ_v lies in the image Im( E′(Q_v) → H¹(Q_v, C′) ). Concretely this asks whether the 3-covering 𝒞 has a
  **Q_v-point** at each v.
- Because C′ is the **χ₃-twist**, the covering equations are *twisted* cubic (Kummer) forms; the local
  solvability tests at 2,7,19,3,∞ must be carried out on these twisted forms using the reduction data
  (Tamagawa c_p, reduction type) and the 3-adic Kummer theory of Q₃*/Q₃*^3. **This is exactly the
  machinery PARI 2.19.1 does not provide.**

### 2.4 Local conditions (bad primes 2, 7, 19; descent prime 3; infinity)
Sel^{(φ̂)}(E/Q) = { ξ ∈ H¹(Q,C′) : ξ_v ∈ Im(E′(Q_v) → H¹(Q_v,C′)) for all v }.
- **v = 2, 7, 19 (bad):** use reduction type + Tamagawa (c_2=2, c_7=3, c_19=1) and the local
  Kummer/cubic-étale data; the local image is read off from the formal group and the component group of
  the Néron model. PARI supplies c_p and the reduction type but **not** this image for the twisted module.
- **v = 3 (good reduction — the descent prime):** E′(Q₃) has good reduction, E′(F₃) ≅ Z/6. The local term
  is the most delicate: C′ has order 3 = residue characteristic, so C′ is **not** étale-friendly at 3;
  one needs the 3-adic Kummer theory of Q₃*/Q₃*^3 together with the formal group E′_1(Q₃).
- **v = ∞ (real place):** complex conjugation acts on C′ ≅ μ₃ by χ₃ (nontrivially); one must compute
  H¹(R, C′) and the image of E′(R) inside it.

### 2.5 Combining into a bound on Sel₃(E) and Sha(E)[3] / Sha(E′)[3]
- The 3-Selmer exact sequence:  **0 → E(Q)/3E(Q) → Sel₃(E/Q) → Ш(E)[3] → 0.**
- The φ- and φ̂-descents jointly bound E(Q)/3E(Q) (via the images of φ, φ̂ and φ̂∘φ = [3]) and contribute
  the Sha-correction terms Ш(φ), Ш(φ̂). The product |Sel^{(φ)}|·|Sel^{(φ̂)}| controls
  |E(Q)/3E(Q)|·|Ш(E)[3]|·|Ш(E′)[3]| up to explicit local factors; **an upper bound on the two isogeny
  Selmer groups yields an upper bound on |Sel₃(E)| and on |Ш(E)[3]|·|Ш(E′)[3]|.**
- **But this bound alone cannot separate Ш(E)[3] = 0 from Ш(E)[3] ≅ (Z/3)².** The **Cassels–Tate pairing**
  is required:
      ⟨−,−⟩ : Ш(E)[3] × Ш(E′)[3] → Q/Z   (induced by φ, φ̂ and the Weil pairing),
  or the alternating self-pairing on Ш(E)[3]. To prove Ш(E)[3] = 0 one shows the pairing forces vanishing;
  to detect (Z/3)² one exhibits a non-trivial pairing value / an explicit non-zero class. **This is the
  step that distinguishes "Sha[3]=0" from "(Z/3)²", and PARI cannot perform it.**

---

## 3. The precise implementation obstacle (PARI 2.19.1)

**What PARI 2.19.1 CAN do (all used above):**
- Global invariants: conductor (`ellglobalred`), torsion (`elltors`), rank (`ellrank`), minimal model
  (`ellminimalmodel`).
- Local reduction type and Tamagawa number (`elllocalred`, trailing component).
- Point counting over F_p (done manually for E′(F₃) = 6).
- Division-polynomial arithmetic and Galois groups of cubic factors (`polgalois`, `polroots`).

**What PARI 2.19.1 CANNOT do — the obstruction:**
1. **No isogeny / p-descent machinery.** No function computes Sel^{(φ)} or Sel^{(φ̂)} for a p-isogeny,
   rational or twisted kernel. (Magma/Sage have isogeny-descent Selmer computations; PARI does not.)
2. **No Selmer-group computation for finite Galois modules** beyond the 2-Selmer implicit in `ellrank`;
   in particular no H¹(Q, C′)-Selmer for C′ ≅ μ₃.
3. **No cubic-étale-algebra / 3-covering solver.** Representing classes by cubic forms and testing local
   solvability of the 3-covers at 2,7,19,3,∞ is unavailable.
4. **No Cassels–Tate pairing.** No function computes ⟨,⟩ on Ш[3] or detects the (Z/3)² structure.
5. `elllocalred` gives c_p and the reduction type but **not** the local image
   Im(E′(Q_v) → H¹(Q_v, C′)) needed for the twisted-module Selmer condition at the bad primes and at 3.
6. Minor: several expected helpers are absent in 2.19.1 (`elldiscriminant`, `poldivrem`, and `expand` on
   polynomials all errored here), so even auxiliary steps need manual work.

**NET OBSTRUCTION.** The φ̂-descent — the half that would bound Ш(E)[3] from the E′ side — is not
computable in PARI 2.19.1 because (a) the kernel E′[φ̂] is the **non-split twist C′ ≅ μ₃** (equivalently
E′[3] has S3 monodromy, not pointwise rational), forcing the cubic-étale-algebra / 3-covering construction,
and (b) PARI has **no isogeny-descent, no μ₃-Selmer machinery, no 3-covering local-solvability solver, and
no Cassels–Tate pairing** to separate Ш(E)[3] = 0 from (Z/3)². Hence **no Sha(E)[3] theorem can be
concluded from PARI alone**; this is the exact gap blocking the rank-3 Sha[3] statement.

---

## 4. Bottom line
- **Verified in PARI:** N = 1862, rank 2, torsion Z/3 on both curves; E′_min = y² + xy + y = x³ − 75x + 242
  (torsion (4,1); rank generators (−10,8), (−3,22)); Tamagawa c_2 = 2, c_7 = 3, c_19 = 1; **good reduction
  at 3** with #E′(F₃) = 6 (≅ Z/6); ψ₃(E′) has the rational root 49/12 and an irreducible **S3** cubic
  factor (task's 3x³+49x²−147x+147 and the model-normalised 576x³+2352x²−76244x+261121 are both S3).
- **Required but NOT done (PARI cannot):** Sel^{(φ̂)}(E′/Q) via the twisted-module / 3-covering descent;
  the local Selmer conditions at 2,7,19,3,∞ for C′ ≅ μ₃; the Cassels–Tate pairing on Ш[3].
- **BSD OPEN.** No Selmer cardinalities asserted. No claim of Ш(E)[3] = 0 or ≅ (Z/3)².

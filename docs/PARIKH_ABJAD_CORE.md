# The core math: the Parikh–Abjad map S: Σ₂₈* → ℕ²

**Research note, 2026-12-12.** This is the mathematical core of the CQRF model (`MODEL.md`),
not a summary of tooling. Every claim below is labelled: **PROVED** (proof given),
**MACHINE-CHECKED** (Lean, no axiom, no `sorry`), **DESCRIPTIVE** (numerical, no proof),
**REFUTED** (counterexample given), or **OPEN**.

## 1. The object

Let Σ₂₈ be the 28 letters in Abjad order, with weights

    A = {1,2,…,9, 10,20,…,90, 100,200,…,900, 1000}            (28 distinct values)

For w ∈ Σ₂₈*, let v(w) ∈ ℕ²⁸ be its Parikh vector. Define

    S(w) = (ℓ(w), α(w)) = ( Σᵢ vᵢ , Σᵢ aᵢ vᵢ ) ∈ ℕ²,
    H = S(Σ₂₈*) = ⟨ (1,aᵢ) : i = 1..28 ⟩  ⊂ ℕ²   (the affine semigroup).

The two functionals are the unweighted letter count ℓ and the Abjad weight α. The
question is not what S "means" (the guardrails forbid that) but **what its image and
fibers are**.

## 2. The exact image: a staircase, not a strip

Write d = α − ℓ (the *excess*), and

    E = { a − 1 : a ∈ A } = {0,1,…,8, 9,19,…,99, 199,…,899, 999},
    c(d) = min { m : d = e₁+⋯+e_m, eⱼ ∈ E \ {0} }   (c(0) = 0).

**Theorem (PROVED).** For all ℓ ≥ 1, d ≥ 0:

    (ℓ, ℓ+d) ∈ H  ⟺  ℓ ≥ c(d).

*Proof.* (⇒) If v represents (ℓ, ℓ+d), then d = Σᵢ vᵢ(aᵢ−1) over at most ℓ non-zero
vᵢ, so d is a sum of at most ℓ elements of E, hence c(d) ≤ ℓ.
(⇐) If ℓ ≥ c(d), write d as c(d) coins from E, use the corresponding letters, and pad
with ℓ−c(d) alifs (excess 0). ∎

Exhaustively verified against the exact fibers for ℓ ≤ 8 and d ≤ 400.

**Corollary 1 (PROVED).** The strip ℓ ≤ α ≤ 1000ℓ (T1 in `fibercount.py`) is
*necessary but not sufficient*. Every point of the strip is in the **saturation** of H
(the normalization): since 999 ∈ E, c(x) ≤ ⌈x/999⌉, so for d ≤ 999ℓ one has
c(kd) ≤ kℓ for k large enough. But H is **not normal**: the strip strictly contains H.

**Corollary 2 (MACHINE-CHECKED, `TopBoundary.lean`).** 1900 and 2000 are sums of two
letter weights, while 1901,…,1999 are not. Equivalently c(1898) = 2, c(1899) = 3,
c(1998) = 2. The hole is a staircase step, not an OCR artifact.

**Remark (OPEN).** There is no closed form for c(d). The coin system is not canonical:
for d = 1100 greedy takes 999 then 101 (3 coins), while 900+200 takes 2. Determining
c(d) in closed form is a well-posed problem in numerical semigroup theory.

## 3. The fibers

    f(ℓ, α) = # { v ∈ ℕ²⁸ : Σ vᵢ = ℓ, Σ aᵢ vᵢ = α }.

**Generating function (MACHINE-CHECKED, `Sigma28Letter.lean`):**

    Σ_{ℓ,α} f(ℓ,α) x^ℓ y^α = ∏ᵢ 1/(1 − x y^{aᵢ}).

**Checksum (PROVED, tested):** Σ_α f(ℓ,α) = C(ℓ+27, 27), the stars-and-bars count of
all Parikh vectors of length ℓ. This pins the whole table, not a norm.

**Non-injectivity (MACHINE-CHECKED):** S is not injective; f(ℓ,α) > 1 for many
(ℓ,α) (e.g. f(2,4) = 2: 1+3 and 2+2).

## 4. Ehrhart asymptotics (the honest statement)

For fixed t ∈ (1, 1000), f(ℓ, tℓ) is a **quasi-polynomial in ℓ of degree 26** (the vector
partition function of a 2-dimensional weight system; Ehrhart theory for the rational
polytope P_t = { u ≥ 0 : Σu = 1, Σ aᵢuᵢ = t }).

**Leading coefficient (DERIVED here; DESCRIPTIVE until formalized).** Let g be the
density of X = Σ aᵢ Uᵢ with U ~ Dirichlet(1,…,1) (uniform on the simplex). By the
coarea formula and the lattice covolume √28·|a − ā1|, the |∇| factors cancel:

    f(ℓ, tℓ) = ℓ²⁶ · g(t)/(27!·√28) + O(ℓ²⁵).

*Normalization check:* ∫ g = 1, so ∫ V dt = 1/(27!√28) and Σ_α f = C(ℓ+27,27)
~ ℓ²⁷/27! is consistent up to the ℓ-scaling factor. Numerically this **cannot be
confirmed at reachable ℓ**: exact DP is capped at ℓ = 32, where the finite-ℓ
correction is ~10⁴ (the simplex count at ℓ ≈ dimension is far from its limit).
So the formula is stated as derived, and the status stays DESCRIPTIVE, not PROVED.

## 5. C1 is refuted, not open

`fibercount.conjecture_log_concavity` asks whether α ↦ f(ℓ,α) is log-concave on its
support. **REFUTED (counterexample):**

    ℓ = 2:  f(2,2) = 1,  f(2,3) = 1,  f(2,4) = 2   ⟹   1² < 1·2.

Violations persist inside every contiguous run of the support for all ℓ ≤ 32
(e.g. 30 at ℓ = 2, 14,649 at ℓ = 32), so they are not an artifact of skipped zeros.
The function now returns `status: "REFUTED"` with each violating triple. The module's
original `CONJECTURE` label was wrong: the exact DP had already settled it.

## 6. What is actually formalized (Lean, no Mathlib, no axiom, no `sorry`)

| File | Content | Status |
|---|---|---|
| `Sigma28Letter.lean` | weight bounds, `parikh_append`, `strip_bounds`, `lower_strip_realized`, `S_letter_non_injective`, `fiber_generating_function` | MACHINE-CHECKED |
| `TopBoundary.lean` | 1900/2000 realized, 1901..1999 not | MACHINE-CHECKED |
| `GapLaw.lean` | excess table and pair witnesses | MACHINE-CHECKED |
| `BehrendLemma.lean`, `R3Small.lean` | r₃(8) = 4 | MACHINE-CHECKED |
| `DeckKernel.lean`, `Epistemic.lean`, `OpenProblems.lean` | `decide`-closed instances; the general theorems are **not** proved | PARTIAL |

The formal README says it plainly: **scaffold**; do not claim MACHINE_CHECKED without
`lake build`.

## 7. The genuinely open problems

1. **Closed form for c(d)** (the image staircase). Falsifiable: compare a candidate
   formula with the exact coin DP for all d ≤ 10⁵.
2. **Prove the Ehrhart leading coefficient** V(t) = g(t)/(27!√28), including the
   quasipolynomial period. A proof would move §4 from DESCRIPTIVE to PROVED.
3. **Asymptotic log-concavity.** Pointwise C1 is false; the right question is whether
   α ↦ f(ℓ,α) is log-concave for ℓ large inside the bulk (away from the staircase's
   lower edge). Falsifiable by exact DP at increasing ℓ.
4. **The normality defect.** Enumerate the holes H^c ∩ strip. They are the minimal
   generators missing from the Hilbert basis of H.
5. **Formalize the staircase theorem** in Lean (needs only `Nat` and the coin DP, so it
   is within the current no-Mathlib scaffold).

None of these touches meaning, *ḥukm*, or spiritual state, and none claims more than its
status label.

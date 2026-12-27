import Mathlib

/-!
# E5SocleParity: two pure-algebra lemmas (2026-12-27)

BOUNDARY. Everything here is about abelian groups and finite-dimensional vector spaces.
Nothing here is about elliptic curves, Selmer groups or Sha. The bridge "Sha(E)[3] = 0 implies
Sha(E)[3^inf] = 0" for the torsion group Sha(E) is NOT formalized; only the group-theoretic fact
it relies on (Lemma A) is. BSD stays OPEN.

Mathlib (v4.36.0) has `LinearMap.IsAlt` but no even-rank theorem for alternating forms (grep of
Mathlib found none), so Lemma B is proved here from scratch.
-/

namespace E5SocleParity

/-! ## Lemma A: socle lemma -/

/-- A1 (any abelian group, no finiteness): if `p^n • g = 0` and the p-torsion `G[p]` is trivial,
then `g = 0`. So a p-primary torsion group with `G[p] = 0` is trivial. -/
theorem pow_smul_eq_zero_of_socle_trivial {G : Type*} [AddCommGroup G] (p : ℕ)
    (hsocle : ∀ g : G, p • g = 0 → g = 0) :
    ∀ (n : ℕ) (g : G), p ^ n • g = 0 → g = 0 := by
  intro n
  induction n with
  | zero => intro g h; simpa using h
  | succ n ih =>
    intro g h
    apply ih
    apply hsocle
    rw [← mul_smul, ← pow_succ']
    exact h

/-- A2: a p-primary torsion abelian group (every element is killed by some power of `p`)
with trivial `G[p]` is trivial. -/
theorem primary_group_trivial_of_socle_trivial {G : Type*} [AddCommGroup G] (p : ℕ)
    (hprim : ∀ g : G, ∃ n : ℕ, p ^ n • g = 0)
    (hsocle : ∀ g : G, p • g = 0 → g = 0) :
    ∀ g : G, g = 0 := by
  intro g
  obtain ⟨n, hn⟩ := hprim g
  exact pow_smul_eq_zero_of_socle_trivial p hsocle n g hn

/-- A3 (finite group, Cauchy): if a finite abelian group has no element of order `p`
(`p` prime), then `p` does not divide its cardinality. -/
theorem not_dvd_card_of_no_order_p {G : Type*} [AddCommGroup G] [Finite G] (p : ℕ)
    [hp : Fact p.Prime] (hno : ∀ g : G, p • g = 0 → g = 0) :
    ¬ p ∣ Nat.card G := by
  intro hdvd
  have := Fintype.ofFinite G
  rw [Nat.card_eq_fintype_card] at hdvd
  obtain ⟨x, hx⟩ := exists_prime_addOrderOf_dvd_card p hdvd
  have h0 : p • x = 0 := by rw [← hx]; exact addOrderOf_nsmul_eq_zero x
  have := hno x h0
  rw [this, addOrderOf_zero] at hx
  exact hp.out.one_lt.ne' hx.symm

/-- A4 (finite group): with `G[p] = 0` for a finite abelian group, the p-primary part is trivial:
`p^n • g = 0 → g = 0`, and `p` is coprime to `Nat.card G`. -/
theorem finite_socle_trivial_primary_part_trivial {G : Type*} [AddCommGroup G] [Finite G]
    (p : ℕ) [hp : Fact p.Prime] (hno : ∀ g : G, p • g = 0 → g = 0) :
    Nat.Coprime p (Nat.card G) ∧ ∀ (n : ℕ) (g : G), p ^ n • g = 0 → g = 0 :=
  ⟨(Nat.Prime.coprime_iff_not_dvd hp.out).2 (not_dvd_card_of_no_order_p p hno),
   pow_smul_eq_zero_of_socle_trivial p hno⟩

/-! ## Lemma B: parity of the rank of an alternating form -/

open Module

section Parity

variable {F : Type*} [Field F]

theorem alt_anti {V : Type*} [AddCommGroup V] [Module F V] (B : V →ₗ[F] V →ₗ[F] F)
    (hB : ∀ x, B x x = 0) (x y : V) : B x y = - B y x := by
  have h := hB (x + y)
  simp only [map_add, LinearMap.add_apply, hB x, hB y] at h
  linear_combination h

universe u

/-- Core induction: for every alternating bilinear form on a finite-dimensional space of
dimension `n`, the rank (finrank of the range of `B : V → Dual V`) is even. -/
theorem alt_rank_even_aux :
    ∀ (n : ℕ) (V : Type u) [AddCommGroup V] [Module F V] [FiniteDimensional F V],
      finrank F V = n → ∀ B : V →ₗ[F] V →ₗ[F] F, (∀ x, B x x = 0) →
        Even (finrank F (LinearMap.range B)) := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
  intro V _ _ _ hn B hB
  by_cases h0 : ∀ u v, B u v = 0
  · have : B = 0 := by ext u v; exact h0 u v
    have hr : LinearMap.range B = ⊥ := by rw [LinearMap.range_eq_bot]; exact this
    rw [hr, finrank_bot]
    exact ⟨0, rfl⟩
  push Not at h0
  obtain ⟨u, v, huv⟩ := h0
  set v' : V := (B u v)⁻¹ • v with hv'
  have h1 : B u v' = 1 := by
    rw [hv', map_smul]; simp [huv]
  have h2 : B v' u = -1 := by rw [alt_anti B hB, h1]
  -- the two functionals
  let T : V →ₗ[F] F × F := (B u).prod (B v')
  have hTsurj : Function.Surjective T := by
    intro ⟨a, b⟩
    refine ⟨a • v' - b • u, ?_⟩
    simp [T, map_sub, h1, h2, hB u, hB v']
  let W : Submodule F V := LinearMap.ker T
  have hWdim : finrank F W + 2 = n := by
    have := LinearMap.finrank_range_add_finrank_ker T
    rw [LinearMap.range_eq_top.2 hTsurj] at this
    simp at this
    show finrank F (LinearMap.ker T) + 2 = n
    omega
  have hWlt : finrank F W < n := by omega
  have hmem : ∀ x, x ∈ W ↔ B u x = 0 ∧ B v' x = 0 := by
    intro x; simp [W, T, Prod.ext_iff]
  -- restricted form
  let B' : W →ₗ[F] W →ₗ[F] F := B.compl₁₂ W.subtype W.subtype
  have hB' : ∀ x, B' x x = 0 := fun x => hB x
  have hIH := ih _ hWlt W rfl B' hB'
  let K : Submodule F V := LinearMap.ker B
  have hKW : K ≤ W := by
    intro x hx
    have hx' : B x = 0 := hx
    rw [hmem, alt_anti B hB u x, alt_anti B hB v' x, hx']
    simp
  have hker : LinearMap.ker B' = K.comap W.subtype := by
    ext ⟨x, hxW⟩
    simp only [LinearMap.mem_ker, Submodule.mem_comap, Submodule.subtype_apply, K]
    constructor
    · intro hx
      obtain ⟨hxu, hxv⟩ := (hmem x).1 hxW
      ext y
      let z : V := y + (B v' y) • u - (B u y) • v'
      have hz : z ∈ W := by
        rw [hmem]
        simp [z, map_add, map_sub, h1, h2, hB u, hB v']
      have hxz : B x z = 0 := by
        have := LinearMap.congr_fun hx ⟨z, hz⟩
        simpa [B'] using this
      have hxu' : B x u = 0 := by rw [alt_anti B hB, hxu]; simp
      have hxv' : B x v' = 0 := by rw [alt_anti B hB, hxv]; simp
      have : y = z - (B v' y) • u + (B u y) • v' := by simp only [z]; abel
      rw [this]
      simp [map_add, map_sub, hxz, hxu', hxv']
    · intro hx
      ext ⟨y, hy⟩
      simp [B', hx]
  have hkdim : finrank F (LinearMap.ker B') = finrank F K := by
    rw [hker]
    exact (Submodule.comapSubtypeEquivOfLe hKW).finrank_eq
  have hKle : finrank F K ≤ finrank F W := Submodule.finrank_mono hKW
  have e1 := LinearMap.finrank_range_add_finrank_ker B
  have e2 := LinearMap.finrank_range_add_finrank_ker B'
  have hkdim' : finrank F (LinearMap.ker B') = finrank F (LinearMap.ker B) := hkdim
  obtain ⟨r, hr⟩ := hIH
  exact ⟨r + 1, by omega⟩

/-- B1: the rank of an alternating bilinear form on a finite-dimensional space is even. -/
theorem alt_rank_even {V : Type u} [AddCommGroup V] [Module F V] [FiniteDimensional F V]
    (B : V →ₗ[F] V →ₗ[F] F) (hB : ∀ x, B x x = 0) :
    Even (finrank F (LinearMap.range B)) := by
  exact alt_rank_even_aux _ V rfl B hB

/-- B2: a non-degenerate (trivial kernel) alternating form forces even dimension. -/
theorem alt_nondeg_finrank_even {V : Type u} [AddCommGroup V] [Module F V] [FiniteDimensional F V]
    (B : V →ₗ[F] V →ₗ[F] F) (hB : ∀ x, B x x = 0) (hker : LinearMap.ker B = ⊥) :
    Even (finrank F V) := by
  have h := LinearMap.finrank_range_add_finrank_ker B
  rw [hker, finrank_bot] at h
  obtain ⟨r, hr⟩ := alt_rank_even B hB
  exact ⟨r, by omega⟩

/-- B3: on a space with a 2-element basis, an alternating form vanishing on the basis pair
`(b 0, b 1)` is zero. -/
theorem alt_eq_zero_of_basis_pair {V : Type u} [AddCommGroup V] [Module F V]
    (b : Basis (Fin 2) F V) (B : V →ₗ[F] V →ₗ[F] F) (hB : ∀ x, B x x = 0)
    (h01 : B (b 0) (b 1) = 0) : B = 0 := by
  apply b.ext
  intro i
  apply b.ext
  intro j
  fin_cases i <;> fin_cases j <;>
    simp [hB, h01, alt_anti B hB (b 1) (b 0)]

/-- B4: a non-degenerate alternating form on a 2-dimensional space (given a basis) is non-zero
on the basis pair, hence on every basis pair. -/
theorem alt_nondeg_basis_pair_ne_zero {V : Type u} [AddCommGroup V] [Module F V]
    (b : Basis (Fin 2) F V) (B : V →ₗ[F] V →ₗ[F] F) (hB : ∀ x, B x x = 0)
    (hker : LinearMap.ker B = ⊥) : B (b 0) (b 1) ≠ 0 := by
  intro h
  have hz := alt_eq_zero_of_basis_pair b B hB h
  have hmem : b 0 ∈ LinearMap.ker B := LinearMap.mem_ker.2 (by rw [hz]; rfl)
  rw [hker, Submodule.mem_bot] at hmem
  exact b.ne_zero 0 hmem

end Parity

section ZMod

universe v

/-- B5: over `ZMod p` (`p` prime), a non-degenerate alternating form on a finite vector space
forces even `finrank`. -/
theorem zmod_alt_nondeg_finrank_even (p : ℕ) [Fact p.Prime] {V : Type v} [AddCommGroup V]
    [Module (ZMod p) V] [Finite V] (B : V →ₗ[ZMod p] V →ₗ[ZMod p] ZMod p)
    (hB : ∀ x, B x x = 0) (hker : LinearMap.ker B = ⊥) :
    Even (finrank (ZMod p) V) := by
  have : FiniteDimensional (ZMod p) V := Module.Finite.of_finite
  exact alt_nondeg_finrank_even B hB hker

/-- B6: on `(ZMod 3)^2` a non-degenerate alternating form is non-zero on the standard basis pair
(equivalently: if it vanishes on the two standard basis vectors it is zero, hence degenerate). -/
theorem zmod3_sq_alt_nondeg_ne_zero
    (B : (Fin 2 → ZMod 3) →ₗ[ZMod 3] (Fin 2 → ZMod 3) →ₗ[ZMod 3] ZMod 3)
    (hB : ∀ x, B x x = 0) (hker : LinearMap.ker B = ⊥) :
    B (Pi.single 0 1) (Pi.single 1 1) ≠ 0 := by
  have := alt_nondeg_basis_pair_ne_zero (Pi.basisFun (ZMod 3) (Fin 2)) B hB hker
  simpa using this

end ZMod

end E5SocleParity

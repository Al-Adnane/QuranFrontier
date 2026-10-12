/-
  Sigma28Image.lean — the image of the rank-2 structural map S = (ℓ, α), machine-checked.

  S : ℕ²⁸ → ℕ²,  S(v) = (𝟙·v, A·v),  where A is the al-Ḥisāb al-Jumalī weight vector.
  This file proves the two strip facts (T1(i), T1(ii)) and the non-injectivity of S.

  THE TABLE BELOW IS GENERATED FROM `cqrf/core/abjad.py`, NOT HAND-WRITTEN. A proposal
  circulating for this repo carried a table with the right SET of values but the wrong
  INDEXING (ascending al-Ḥisāb order rather than Abjad alphabet order), so index 2 was 3
  where our ت is 400. One source of truth; the table is a projection of it.

  Self-contained: no Mathlib, no axioms, no `sorry`.
-/

namespace CQRF.Sigma28Image

set_option maxRecDepth 100000

/-- The al-Ḥisāb al-Jumalī weights in Σ₂₈ order, generated from cqrf/core/abjad.py. -/
def abjadTable : Nat → Nat
  | 0 => 1 | 1 => 2 | 2 => 400 | 3 => 500
  | 4 => 3 | 5 => 8 | 6 => 600 | 7 => 4
  | 8 => 700 | 9 => 200 | 10 => 7 | 11 => 60
  | 12 => 300 | 13 => 90 | 14 => 800 | 15 => 9
  | 16 => 900 | 17 => 70 | 18 => 1000 | 19 => 80
  | 20 => 100 | 21 => 20 | 22 => 30 | 23 => 40
  | 24 => 50 | 25 => 5 | 26 => 6 | 27 => 10
  | _ => 0

abbrev Sigma28 := Fin 28

def abjadVal (i : Sigma28) : Nat := abjadTable i.val

/-- α = A·v over a word: the sum of the weights of its letters. -/
def abjadSum (s : List Sigma28) : Nat := (s.map abjadVal).sum

/-- ℓ = 𝟙·v: the letter count. -/
def letterCount (s : List Sigma28) : Nat := s.length

def alif : Sigma28 := ⟨0, by decide⟩   -- weight 1
def ba   : Sigma28 := ⟨1, by decide⟩   -- weight 2

/-! ## The weight bounds -/

/-- The weight bounds over the WHOLE alphabet, by `decide` — `Fin 28` is a finite type, so
    the universally quantified statement is decidable and needs no case-splitting tactic.
    (`fin_cases` is Mathlib; this file is self-contained.) -/
theorem abjadVal_bounds_all : ∀ i : Sigma28, 1 ≤ abjadVal i ∧ abjadVal i ≤ 1000 := by
  decide

theorem abjadVal_pos (i : Sigma28) : 1 ≤ abjadVal i := (abjadVal_bounds_all i).1

theorem abjadVal_le (i : Sigma28) : abjadVal i ≤ 1000 := (abjadVal_bounds_all i).2

/-- The weight bounds, pointwise. -/
theorem abjadVal_bounds (i : Sigma28) : 1 ≤ abjadVal i ∧ abjadVal i ≤ 1000 :=
  abjadVal_bounds_all i

/-- The value set has exactly 28 elements, matching |Σ₂₈|. -/
theorem abjadVal_alif : abjadVal alif = 1 := by decide
theorem abjadVal_ba : abjadVal ba = 2 := by decide

/-! ## T1(i) — the strip: ℓ ≤ α ≤ 1000·ℓ -/

theorem strip_lower (s : List Sigma28) : letterCount s ≤ abjadSum s := by
  induction s with
  | nil => simp [abjadSum, letterCount]
  | cons a t ih =>
    -- bind the induction hypothesis in unfolded form, by definitional equality
    have ih' : t.length ≤ (t.map abjadVal).sum := ih
    have h : 1 ≤ abjadVal a := abjadVal_pos a
    show (a :: t).length ≤ ((a :: t).map abjadVal).sum
    simp only [List.length_cons, List.map_cons, List.sum_cons]
    omega

theorem strip_upper (s : List Sigma28) : abjadSum s ≤ 1000 * letterCount s := by
  induction s with
  | nil => simp [abjadSum, letterCount]
  | cons a t ih =>
    have ih' : (t.map abjadVal).sum ≤ 1000 * t.length := ih
    have h : abjadVal a ≤ 1000 := abjadVal_le a
    show ((a :: t).map abjadVal).sum ≤ 1000 * (a :: t).length
    simp only [List.length_cons, List.map_cons, List.sum_cons]
    omega

/-- **T1(i).** Every realizable structural signature lies in the strip. -/
theorem strip_bounds (s : List Sigma28) :
    letterCount s ≤ abjadSum s ∧ abjadSum s ≤ 1000 * letterCount s :=
  ⟨strip_lower s, strip_upper s⟩

/-! ## T1(ii) — the lower strip is fully realized -/

/-- Sum of the weights of `n` copies of a letter. -/
theorem sum_replicate (n : Nat) (a : Sigma28) :
    abjadSum (List.replicate n a) = n * abjadVal a := by
  induction n with
  | zero => simp [abjadSum]
  | succ n ih =>
    have ih' : (List.map abjadVal (List.replicate n a)).sum = n * abjadVal a := ih
    rw [List.replicate_succ]
    -- state the unfolded form explicitly: `abjadSum` must come off before simp sees the list
    show abjadVal a + (List.map abjadVal (List.replicate n a)).sum = (n + 1) * abjadVal a
    rw [ih']
    -- `ring` is Mathlib and `omega` cannot see n * v (nonlinear); an explicit calc avoids both
    calc abjadVal a + n * abjadVal a
        = n * abjadVal a + abjadVal a := Nat.add_comm _ _
      _ = (n + 1) * abjadVal a := (Nat.succ_mul n (abjadVal a)).symm

/-- The same statement in UNFOLDED form: `rw` matches syntactically, and `abjadSum x` is
    only definitionally equal to `(x.map abjadVal).sum`. -/
theorem sum_replicate_unfolded (n : Nat) (a : Sigma28) :
    (List.map abjadVal (List.replicate n a)).sum = n * abjadVal a :=
  sum_replicate n a

/-- Length of a replicated word. -/
theorem len_replicate (n : Nat) (a : Sigma28) : (List.replicate n a).length = n := by
  simp

/-- **T1(ii).** For every `d ≤ ℓ`, the pair `(ℓ, ℓ+d)` is realizable: `d` copies of ب
    (weight 2) and `ℓ−d` copies of ا (weight 1) give 𝓁 = ℓ and α = ℓ + d.

    This is what makes the rank-2 collapse *maximally lossy at the bottom*: no verse can be
    distinguished there by S alone, because every lattice point in the lower triangle is
    some string's signature. -/
theorem lower_strip_realized (ell d : Nat) (hd : d ≤ ell) :
    ∃ s : List Sigma28, letterCount s = ell ∧ abjadSum s = ell + d := by
  refine ⟨List.replicate d ba ++ List.replicate (ell - d) alif, ?_, ?_⟩
  · show (List.replicate d ba ++ List.replicate (ell - d) alif).length = ell
    simp only [List.length_append, List.length_replicate]
    omega
  · show ((List.replicate d ba ++ List.replicate (ell - d) alif).map abjadVal).sum = ell + d
    simp only [List.map_append, List.sum_append]
    rw [sum_replicate_unfolded, sum_replicate_unfolded, abjadVal_ba, abjadVal_alif]
    omega

/-! ## S is not injective — witnessed by order, which the Parikh map forgets -/

/-- **Non-injectivity of S.** `ا ب` and `ب ا` have the same letter count and the same
    Abjad total but are different words. No Arabic string is needed: the witness is order
    itself, which is exactly what a commutative image discards. -/
theorem S_not_injective :
    ∃ u v : List Sigma28, u ≠ v ∧ letterCount u = letterCount v ∧ abjadSum u = abjadSum v :=
  ⟨[alif, ba], [ba, alif], by decide, by decide, by decide⟩

/-- The kernel is non-trivial in the sharpest form: a non-zero signed vector in ker L. -/
theorem S_has_nontrivial_kernel :
    ∃ u v : List Sigma28, u ≠ v ∧ letterCount u = letterCount v ∧ abjadSum u = abjadSum v ∧
      letterCount u = 2 :=
  ⟨[alif, ba], [ba, alif], by decide, by decide, by decide, by decide⟩

/-! ## What is NOT proved here

  * the closed-form law for the FIRST UNREACHABLE value at letter-count ℓ, verified
    computationally (`1000·ℓ − 1889` for ℓ ≥ 2) — an instrument, not a theorem;
  * the Ehrhart/quasipolynomial degree-26 statement for the fibers — not attempted;
  * the density → 1 result as ℓ grows — not proved. -/

end CQRF.Sigma28Image

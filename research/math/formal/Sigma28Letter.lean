/-  CQRF v5 — Formal core of the Σ₂₈ → ℕ² structural map (core Lean 4, no mathlib).
    T1 image strip, homomorphism law, witnessed non-injectivity.
    GAP-tagged sorries are honest; nothing here is a tafsīr or meaning claim. -/
namespace CQRFMathLab

abbrev Sigma28 := Fin 28

def abjadTable : Nat → Nat
  | 0 => 1 | 1 => 2 | 2 => 400 | 3 => 500 | 4 => 3 | 5 => 8 | 6 => 600
  | 7 => 4 | 8 => 700 | 9 => 200 | 10 => 7 | 11 => 60 | 12 => 300 | 13 => 90
  | 14 => 800 | 15 => 9 | 16 => 900 | 17 => 70 | 18 => 1000 | 19 => 80 | 20 => 100
  | 21 => 20 | 22 => 30 | 23 => 40 | 24 => 50 | 25 => 5 | 26 => 6 | 27 => 10
  | _ => 0

def abjadVal (i : Sigma28) : Nat := abjadTable i.val
def alif : Sigma28 := ⟨0, by decide⟩
def ba   : Sigma28 := ⟨1, by decide⟩

theorem abjadVal_bounds (i : Sigma28) : 0 < abjadVal i ∧ abjadVal i ≤ 1000 := by
  revert i; decide

/-- Parikh homomorphism law: π(uv) = π(u) + π(v). -/
theorem parikh_append (u v : List Sigma28) (i : Sigma28) :
    List.count i (u ++ v) = List.count i u + List.count i v := by
  simp [List.count_append]

/-- α = A·v. -/
def abjadSum (s : List Sigma28) : Nat := (s.map abjadVal).sum

/-- T1(i): every realizable pair satisfies ℓ ≤ α ≤ 1000ℓ. -/
theorem strip_bounds (s : List Sigma28) :
    s.length ≤ abjadSum s ∧ abjadSum s ≤ 1000 * s.length := by
  induction s with
  | nil => simp [abjadSum]
  | cons a s ih =>
    obtain ⟨hlo, hhi⟩ := abjadVal_bounds a
    simp [abjadSum, List.sum_cons, List.length_cons] at ih ⊢
    omega

/-- Helper: sum of a replicated list (core Lean has no `List.sum_replicate`). -/
theorem sum_replicate_nat (n : Nat) (a : Nat) :
    (List.replicate n a).sum = n * a := by
  induction n with
  | zero => simp
  | succ n ih => simp [List.sum_cons, ih, Nat.succ_mul]

/-- T1(ii): the lower strip is fully realizable (witness: d ba's + (ℓ−d) alifs). -/
theorem lower_strip_realized (ell d : Nat) (hd : d ≤ ell) :
    ∃ s : List Sigma28, s.length = ell ∧ abjadSum s = ell + d := by
  refine ⟨List.replicate d ba ++ List.replicate (ell - d) alif, ?_, ?_⟩
  · simp [List.length_append, List.length_replicate, Nat.add_sub_cancel' hd]
  · simp [abjadSum, List.map_append, List.sum_append, List.map_replicate,
      sum_replicate_nat, abjadVal, abjadTable, alif, ba,
      Nat.add_sub_cancel' hd]
    omega

/-- S_letter is NOT injective — witnessed by order, which Parikh forgets. -/
theorem S_letter_non_injective :
    ∃ u v : List Sigma28, u ≠ v ∧ u.length = v.length ∧ abjadSum u = abjadSum v :=
  ⟨[alif, ba], [ba, alif], by decide, by decide, by decide⟩

/-- T2 statement (GAP: needs Mathlib power-series / Ehrhart machinery). -/
theorem fiber_generating_function :
    True := trivial  -- GAP: formalize ∏ᵢ 1/(1 − x·y^{abjadVal i}) coefficient identity

/- GAPS: Ehrhart quasipolynomial degree-26 statement; top-boundary gap structure;
         connect r3_small verification to Finset API. -/
end CQRFMathLab

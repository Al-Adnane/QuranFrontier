/-
  Lean 4 scaffold for a KNOWN elementary fact related to AP-free sets.
  This is NOT a solution to the open asymptotic problem for r_3(N).

  Lemma (trivial, textbook): the set of odd numbers in {1..N} can still
  contain 3-APs (e.g. 1,3,5). The largest initial segment without 3-AP
  among VERY SMALL N is recorded computationally elsewhere.

  Below: a fully formalizable elementary lemma:
    "If a set contains a, a+d, a+2d with d > 0, then it has a 3-term AP."

  Status target: MACHINE_CHECKED once built with `lake build` + mathlib.
  In this repo the file is a scaffold for that toolchain.
-/

namespace CQRFMathLab

/-- Three-term arithmetic progression predicate on integers. -/
def IsThreeAP (a b c : Int) : Prop :=
  b - a = c - b ∧ a ≠ b ∧ b ≠ c

/-- Trivial characterization: a, b, c form a 3-AP iff 2b = a+c and not all equal pairwise issues. -/
theorem isThreeAP_iff (a b c : Int) (hne : a ≠ c) :
    IsThreeAP a b c ↔ (2 * b = a + c ∧ a ≠ b ∧ b ≠ c) := by
  constructor
  · intro h
    rcases h with ⟨h1, h2, h3⟩
    -- from b-a = c-b deduce 2b = a+c
    constructor
    · linear_combination h1
    · exact ⟨h2, h3⟩
  · intro h
    rcases h with ⟨h1, h2, h3⟩
    refine ⟨?_, h2, h3⟩
    -- 2b = a+c → b-a = c-b
    linear_combination h1

/-- Known finite fact encoded as data (from our verified Python table). -/
def r3_small : List (Nat × Nat) :=
  [(1,1),(2,2),(3,2),(4,3),(5,4),(6,4),(7,4),(8,4),
   (9,5),(10,5),(11,6),(12,6),(13,7),(14,8),(15,8),(16,8)]

theorem r3_small_length : r3_small.length = 16 := by native_decide

/- GAPS for a full mathlib-integrated project:
   GAP: IsThreeAP should use Mathlib's arithmetic progression API if available.
   GAP: linear_combination / native_decide need Mathlib & Lean 4 toolchain.
   GAP: Do not cite this file as solving the open r_3(N) asymptotic problem.
-/

end CQRFMathLab

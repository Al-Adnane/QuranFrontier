/-  CQRF — General-ℓ top-boundary gap law (core Lean 4, no mathlib).
    T9 (was MEASURED, verified ℓ ∈ [2,60] by bitset DP): for every ℓ ≥ 2,
    every α ∈ [ℓ, 1000ℓ − 1890] is realized by some length-ℓ letter string.

    Proof by excess reformulation. Write α = ℓ + e (excess over all-alif).
    Per-letter excesses are E = {a−1} (28 values, max consecutive gap 100).
    Key step: peel one letter. Given e ≤ 999(ℓ+1) − 1890 with ℓ ≥ 2:
      - if e ≤ 999ℓ − 1890, take excess 0 (alif), remainder e;
      - else L := e − (999ℓ − 1890) ∈ [1, 999], and nextE L ∈ E satisfies
        L ≤ nextE L ≤ L + 99 ≤ e (needs 999ℓ ≥ 1989, i.e. ℓ ≥ 2),
        so the remainder e − nextE L ≤ 999ℓ − 1890.
    Base ℓ = 2 (e ≤ 108) by exhaustive `decide` over letter pairs.
    Nothing here is a tafsīr or meaning claim. -/
namespace CQRF.GapLaw

set_option maxRecDepth 100000
set_option maxHeartbeats 1000000

def abjadTable : Nat → Nat
  | 0 => 1 | 1 => 2 | 2 => 400 | 3 => 500 | 4 => 3 | 5 => 8 | 6 => 600
  | 7 => 4 | 8 => 700 | 9 => 200 | 10 => 7 | 11 => 60 | 12 => 300 | 13 => 90
  | 14 => 800 | 15 => 9 | 16 => 900 | 17 => 70 | 18 => 1000 | 19 => 80 | 20 => 100
  | 21 => 20 | 22 => 30 | 23 => 40 | 24 => 50 | 25 => 5 | 26 => 6 | 27 => 10
  | _ => 0

abbrev Sigma28 := Fin 28

def excessOf (i : Sigma28) : Nat := abjadTable i.val - 1

def excessSum (s : List Sigma28) : Nat := (s.map excessOf).sum

/-- The 28 per-letter excess values, ascending. -/
def EList : List Nat :=
  [0,1,2,3,4,5,6,7,8,9,19,29,39,49,59,69,79,89,
   99,199,299,399,499,599,699,799,899,999]

/-- Smallest excess value ≥ L (0 default, unreachable for L ≤ 999). -/
def nextE (L : Nat) : Nat :=
  (EList.filter (fun e => decide (L ≤ e))).head? |>.getD 0

/-- nextE spec: always in E, above L, at most 99 above (max consec gap 100),
    and below 1000. -/
theorem nextE_spec : ∀ L : Fin 1000,
    nextE L.val ∈ EList ∧ L.val ≤ nextE L.val ∧ nextE L.val ≤ L.val + 99
    ∧ nextE L.val < 1000 := by
  decide

/-- Explicit inverse: a witnessing letter index for each excess value. -/
def excLetter : Nat → Sigma28
  | 0 => ⟨0, by decide⟩ | 1 => ⟨1, by decide⟩ | 2 => ⟨4, by decide⟩
  | 3 => ⟨7, by decide⟩ | 4 => ⟨25, by decide⟩ | 5 => ⟨26, by decide⟩
  | 6 => ⟨10, by decide⟩ | 7 => ⟨5, by decide⟩ | 8 => ⟨15, by decide⟩
  | 9 => ⟨27, by decide⟩ | 19 => ⟨21, by decide⟩ | 29 => ⟨22, by decide⟩
  | 39 => ⟨23, by decide⟩ | 49 => ⟨24, by decide⟩ | 59 => ⟨11, by decide⟩
  | 69 => ⟨17, by decide⟩ | 79 => ⟨19, by decide⟩ | 89 => ⟨13, by decide⟩
  | 99 => ⟨20, by decide⟩ | 199 => ⟨9, by decide⟩ | 299 => ⟨12, by decide⟩
  | 399 => ⟨2, by decide⟩ | 499 => ⟨3, by decide⟩ | 599 => ⟨6, by decide⟩
  | 699 => ⟨8, by decide⟩ | 799 => ⟨14, by decide⟩ | 899 => ⟨16, by decide⟩
  | 999 => ⟨18, by decide⟩ | _ => ⟨0, by decide⟩

theorem excLetter_spec : ∀ e : Fin 1000,
    e.val ∈ EList → excessOf (excLetter e.val) = e.val := by
  decide

def alif : Sigma28 := ⟨0, by decide⟩

theorem excessOf_alif : excessOf alif = 0 := by decide

/-- All 784 letter pairs. -/
def allPairs : List (Fin 28 × Fin 28) :=
  (List.finRange 28).flatMap fun i =>
    (List.finRange 28).map fun j => (i, j)

/-- First pair with the given excess sum (default: alif pair). -/
def pairWit (e : Nat) : Fin 28 × Fin 28 :=
  (allPairs.find? (fun p => excessOf p.1 + excessOf p.2 == e)).getD (alif, alif)

/-- Base case ℓ = 2: every e ≤ 108 is a sum of two excesses. -/
theorem base_two : ∀ e : Fin 109,
    excessOf (pairWit e.val).1 + excessOf (pairWit e.val).2 = e.val := by
  decide

/-- The dense-prefix predicate. -/
def Q (l : Nat) : Prop :=
  ∀ e : Nat, e ≤ 999 * l - 1890 →
    ∃ s : List Sigma28, s.length = l ∧ excessSum s = e

theorem Q_base : Q 2 := by
  intro e he
  have hf : e < 109 := by omega
  have hp := base_two ⟨e, hf⟩
  have hval : (⟨e, hf⟩ : Fin 109).val = e := rfl
  rw [hval] at hp
  exact ⟨[(pairWit e).1, (pairWit e).2], rfl,
    by simpa [excessSum, excessOf] using hp⟩

theorem Q_step : ∀ l : Nat, 2 ≤ l → Q l → Q (l + 1) := by
  intro l hl IH e he
  by_cases hcase : e ≤ 999 * l - 1890
  · -- remainder fits in ℓ slots already: prepend alif (excess 0)
    obtain ⟨s, hslen, hssum⟩ := IH e hcase
    refine ⟨alif :: s, by simp [hslen], ?_⟩
    show excessOf alif + excessSum s = e
    rw [excessOf_alif, hssum]
    omega
  · -- peel one letter via nextE
    have hcase' : 999 * l - 1890 < e := by omega
    have hLpos : 1 ≤ e - (999 * l - 1890) := by omega
    have hLle : e - (999 * l - 1890) ≤ 999 := by
      have : e ≤ 999 * (l + 1) - 1890 := he
      omega
    have hLfin : e - (999 * l - 1890) < 1000 := by omega
    obtain ⟨hmem, hlo, hhi, h1000⟩ := nextE_spec ⟨e - (999 * l - 1890), hLfin⟩
    simp only at hlo hhi
    have hwE : nextE (e - (999 * l - 1890)) ∈ EList := hmem
    have hWe : nextE (e - (999 * l - 1890)) ≤ e := by
      have h99 : 999 * l ≥ 1989 := by omega
      omega
    have hrem : e - nextE (e - (999 * l - 1890)) ≤ 999 * l - 1890 := by omega
    obtain ⟨s, hslen, hssum⟩ :=
      IH (e - nextE (e - (999 * l - 1890))) hrem
    have hexc : excessOf (excLetter (nextE (e - (999 * l - 1890))))
        = nextE (e - (999 * l - 1890)) := by
      exact excLetter_spec ⟨nextE (e - (999 * l - 1890)), h1000⟩ hwE
    exact ⟨excLetter (nextE (e - (999 * l - 1890))) :: s, by simp [hslen], by
      show excessOf (excLetter (nextE (e - (999 * l - 1890))))
        + excessSum s = e
      rw [hexc, hssum]
      exact Nat.add_sub_cancel' hWe⟩

/-- T9, machine-checked: the dense prefix law holds for every ℓ ≥ 2. -/
theorem Q_all (k : Nat) : Q (k + 2) := by
  induction k with
  | zero => exact Q_base
  | succ n IH => exact Q_step (n + 2) (by omega) IH

theorem dense_prefix_all : ∀ l : Nat, 2 ≤ l → Q l := by
  intro l hl
  obtain ⟨k, rfl⟩ : ∃ k, l = k + 2 := ⟨l - 2, by omega⟩
  exact Q_all k

end CQRF.GapLaw

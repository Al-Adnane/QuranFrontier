/-
  DeckKernel.lean — the decidable core of the corrected P10, machine-checked in Lean 4.

  CQRF's claim P10 asserted that the n-gram deck Φ_n determines the word for n ≥ 2. That
  claim is FALSE. This file machine-checks the refutation and the kernel sizes, so the
  falsehood rests on a proof object rather than on a paragraph.

  Everything here is *decidable*: the deck is a finite computation over `List Nat`, so
  `decide` closes each statement outright — no axioms, no `sorry`, no Mathlib. The words
  are over the alphabet {0,1} with sentinels 2 (⊳) and 3 (⊲).

  What this file does NOT do: it does not prove the general iff theorem (injectivity ⟺
  unique Eulerian path). That is the hand proof in THEOREM.md and remains unformalised.
-/

namespace CQRF.DeckKernel

-- `decide` evaluates in the kernel; the exhaustive kernel-size searches recurse deeply.
-- Preferred over `native_decide`, which would compile and RUN the check and thereby trust
-- the compiler rather than the kernel.
set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

/-- Insertion sort on ℕ — written out so the file depends on nothing but core Lean. -/
def insertNat (x : Nat) : List Nat → List Nat
  | [] => [x]
  | y :: ys => if x ≤ y then x :: y :: ys else y :: insertNat x ys

def sortNat : List Nat → List Nat
  | [] => []
  | x :: xs => insertNat x (sortNat xs)

/-- Encode an n-gram (a list of small ℕ) as one ℕ, so decks compare as sorted lists. -/
def enc : List Nat → Nat := List.foldl (fun a x => a * 8 + x) 0

/-- Bracket the word with distinct sentinels: ⊳^(n-1) w ⊲^(n-1). -/
def pad (n : Nat) (w : List Nat) : List Nat :=
  List.replicate (n - 1) 2 ++ w ++ List.replicate (n - 1) 3

/-- All length-`n` windows of `s`, in order. -/
def windows (n : Nat) (s : List Nat) : List (List Nat) :=
  if n ≤ s.length then
    (List.range (s.length - n + 1)).map (fun i => (s.drop i).take n)
  else []

/-- The deck Φ_n(w): the multiset of n-grams of the bracketed word, as a sorted ℕ-list.

A first version gave this a spurious extra `Nat →` argument, which stopped `decide`
reducing the definition and made every `by decide` proof fail. -/
def deck (n : Nat) (w : List Nat) : List Nat :=
  sortNat ((windows n (pad n w)).map enc)

/-- Every word of length `L` over the alphabet {0,…,k-1}. -/
def allWords (k : Nat) : Nat → List (List Nat)
  | 0 => [[]]
  | L + 1 => List.flatten ((allWords k L).map (fun t => (List.range k).map (fun x => x :: t)))

/-- The kernel size of Φ_n at w: how many words of the same length share w's deck. -/
def kernelSize (k n : Nat) (w : List Nat) : Nat :=
  ((allWords k w.length).filter (fun u => deck n u = deck n w)).length

/-- Reverse, so the reversal statement is explicit rather than notation. -/
def rev (w : List Nat) : List Nat := w.reverse

/-! ## The refutation (T6)

P10 as first stated is false: three distinct words share one trigram deck. The third is the
first reversed; the second is no reversal of either. `[0,0,0,0,1,0,0]` = aaabaa-style, `[0,0,0,1,0,0,0]`, `[0,0,1,0,0,0,0]`. -/

def w1 : List Nat := [0, 0, 0, 0, 1, 0, 0]
def w2 : List Nat := [0, 0, 0, 1, 0, 0, 0]
def w3 : List Nat := [0, 0, 1, 0, 0, 0, 0]

/-- The three witnesses are pairwise distinct. -/
theorem witnesses_distinct : w1 ≠ w2 ∧ w2 ≠ w3 ∧ w1 ≠ w3 := by decide

/-- …and one of them is a palindrome, and the third is the first's reversal. -/
theorem witnesses_are_not_independent_reversals : rev w1 = w3 ∧ rev w2 = w2 := by decide

/-- **THE REFUTATION.** All three share a trigram deck. -/
theorem same_deck : deck 3 w1 = deck 3 w2 ∧ deck 3 w3 = deck 3 w1 := by decide

/-- So Φ_3 is not injective: three words, one deck. -/
theorem phi_three_not_injective :
    ∃ a b c : List Nat, a ≠ b ∧ b ≠ c ∧ a ≠ c ∧
      deck 3 a = deck 3 b ∧ deck 3 b = deck 3 c :=
  ⟨w1, w2, w3, by decide, by decide, by decide, by decide, by decide⟩

/-- The kernel size at w1, computed exhaustively over {0,1}^7: **three**. -/
theorem kernel_size_w1 : kernelSize 2 3 w1 = 3 := by decide

/-! ## Reversal can be in the kernel -/

/-- A word and its reverse can share a deck, sentinels included. They need not:
    `P10_reversal_not_always` in `CoreModel.lean`. -/
theorem reversal_in_kernel : deck 2 [0, 1, 0, 0] = deck 2 [0, 0, 1, 0] := by decide

/-- `aaba` and `abaa` share a bigram deck, and are not the same word. -/
theorem reversal_pair :
    deck 2 [0, 0, 1, 0] = deck 2 [0, 1, 0, 0] ∧ ([0, 0, 1, 0] : List Nat) ≠ [0, 1, 0, 0] :=
  ⟨by decide, by decide⟩

/-! ## The sufficient condition (Corollary 1), on instances -/

/-- Distinct n-grams ⇒ the deck determines the word: checked on a bigram case… -/
theorem distinct_bigrams_determine : kernelSize 4 2 [0, 1, 2, 3] = 1 := by decide

/-- …and on a trigram case, kept small enough for the kernel to evaluate (3^4 candidates;
    a 4^6 search exceeded the heartbeat budget, which is a limit of `decide`, not of the
    claim). -/
theorem distinct_trigrams_determine : kernelSize 3 3 [0, 1, 2, 0] = 1 := by decide

/-- Control: a repeated bigram does NOT determine the word — kernel 4. -/
theorem repeated_bigram_not_determined : kernelSize 2 2 [0, 0, 1, 1, 0, 1] = 4 := by decide

/-! ## What is deliberately absent

  * the general theorem `deckDetermines w n ↔ UniqueEulerianPath (graph w n)` — hand-proved
    in THEOREM.md, NOT formalised here;
  * the BEST-theorem arborescence count — computed and verified against enumeration in
    Python (`cqrf/core/deck_kernel.py`), not reproduced in Lean;
  * any use of Mathlib. -/

end CQRF.DeckKernel

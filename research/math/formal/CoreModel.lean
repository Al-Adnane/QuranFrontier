/- The propositions of `research/cqrf/MODEL.md` that rested on tests, on a hand proof or on Z3 alone:
   P2, P3, P6, P9, P10 and the CHSH bound. Core Lean 4 only; no axioms of our own, no `sorry`. -/
namespace CQRFCore

abbrev Letter := Fin 28

/-! ### P2: words with the same letter counts are exactly the rearrangements -/

/-- π: how often each letter occurs. -/
def parikh (w : List Letter) (i : Letter) : Nat := w.count i

theorem P2_kernel (a b : List Letter) : (∀ i, parikh a i = parikh b i) ↔ a.Perm b :=
  List.perm_iff_count.symm

theorem count_blocks (v : Letter → Nat) (i : Letter) (l : List Letter) :
    (l.flatMap fun j => List.replicate (v j) j).count i = l.count i * v i := by
  induction l with
  | nil => simp
  | cons j l ih =>
    simp only [List.flatMap_cons, List.count_append, ih, List.count_replicate, List.count_cons]
    by_cases h : j = i
    · subst h; simp [Nat.add_mul, Nat.add_comm]
    · simp [h]

/-- Every vector of 28 counts is the vector of some word, so π gives Σ₂₈*/~ ≅ ℕ²⁸. -/
theorem P2_onto (v : Letter → Nat) : ∃ w, ∀ i, parikh w i = v i := by
  refine ⟨(List.finRange 28).flatMap fun j => List.replicate (v j) j, fun i => ?_⟩
  have one : ∀ i : Letter, (List.finRange 28).count i = 1 := by decide
  simp [parikh, count_blocks, one]

/-! ### P3: ℓ and α are independent, and the kernel of (ℓ, α) has dimension 26 -/

def abjad : List Rat :=
  [1, 2, 400, 500, 3, 8, 600, 4, 700, 200, 7, 60, 300, 90, 800, 9, 900, 70, 1000, 80, 100,
   20, 30, 40, 50, 5, 6, 10]

def ell (v : List Rat) : Rat := v.sum
def alpha (v : List Rat) : Rat := (List.zipWith (· * ·) abjad v).sum

/-- Rank 2: no combination of ℓ and α vanishes on every vector except the zero one. -/
theorem P3_independent (c d : Rat) (h : ∀ v : List Rat, v.length = 28 → c * ell v + d * alpha v = 0) :
    c = 0 ∧ d = 0 := by
  have h1 := h (1 :: List.replicate 27 0) (by decide)
  have h2 := h (0 :: 1 :: List.replicate 26 0) (by decide)
  have e1 : ell (1 :: List.replicate 27 0) = 1 := by decide +kernel
  have e2 : alpha (1 :: List.replicate 27 0) = 1 := by decide +kernel
  have e3 : ell (0 :: 1 :: List.replicate 26 0) = 1 := by decide +kernel
  have e4 : alpha (0 :: 1 :: List.replicate 26 0) = 2 := by decide +kernel
  rw [e1, e2] at h1; rw [e3, e4] at h2
  constructor <;> grind

/-- Kernel of dimension 26: the last 26 coordinates are free and fix the first two. -/
theorem P3_kernel (r : List Rat) (_ : r.length = 26) :
    ∃ x y, (ell (x :: y :: r) = 0 ∧ alpha (x :: y :: r) = 0) ∧
      ∀ x' y', ell (x' :: y' :: r) = 0 ∧ alpha (x' :: y' :: r) = 0 → x' = x ∧ y' = y := by
  refine ⟨(List.zipWith (· * ·) (abjad.drop 2) r).sum - 2 * r.sum,
          r.sum - (List.zipWith (· * ·) (abjad.drop 2) r).sum, ⟨?_, ?_⟩, ?_⟩
  · simp only [ell, List.sum_cons]; grind
  · simp only [alpha, abjad, List.zipWith_cons_cons, List.sum_cons, List.drop]; grind
  · intro x' y' h
    simp only [ell, alpha, abjad, List.zipWith_cons_cons, List.sum_cons] at h
    simp only [abjad, List.drop]
    constructor <;> grind

/-! ### P6: the number of words is not a function of the letter counts -/

/-- A text: letters, with `none` for a space. -/
abbrev Text := List (Option Letter)

/-- ν drops the spaces. -/
def nu (t : Text) : List Letter := t.filterMap id

/-- The number of maximal runs of letters. -/
def words : Text → Nat
  | [] => 0
  | none :: t => words t
  | [some _] => 1
  | some _ :: none :: t => words t + 1
  | some _ :: some b :: t => words (some b :: t)

theorem P6 : ¬ ∃ f : (Letter → Nat) → Nat, ∀ t, words t = f (parikh (nu t)) := by
  rintro ⟨f, h⟩
  have h1 := h [some 0, some 1]
  have h2 := h [some 0, none, some 1]
  have e : nu [some 0, none, some 1] = nu [some 0, some 1] := by decide
  rw [e, ← h1] at h2
  exact absurd h2 (by decide)

/-! ### P9: the n-gram lift turns joining words into the window operation -/

section Window
variable {α : Type} [BEq α]

/-- The n-grams of a word, in order. -/
def grams (n : Nat) : List α → List (List α)
  | [] => []
  | a :: w => (if n ≤ (a :: w).length then [(a :: w).take n] else []) ++ grams n w

/-- The n-grams of `s ++ h` that start in `s`; `s` is a tail, so they all cross the join. -/
def cross (n : Nat) : List α → List α → List (List α)
  | [], _ => []
  | a :: s, h => (if n ≤ (a :: s ++ h).length then [(a :: s ++ h).take n] else []) ++ cross n s h

def last (k : Nat) (w : List α) : List α := w.drop (w.length - k)

/-- (first n-1 letters, count of each n-gram, last n-1 letters). -/
structure State (α : Type) where
  head : List α
  count : List α → Nat
  tail : List α

def phi (n : Nat) (w : List α) : State α :=
  ⟨w.take (n - 1), fun g => (grams n w).count g, last (n - 1) w⟩

/-- ⊗, as `core/model.py` computes it. -/
def join (n : Nat) (a b : State α) : State α :=
  ⟨(a.head ++ b.head).take (n - 1),
   fun g => a.count g + b.count g + (cross n a.tail b.head).count g,
   last (n - 1) (a.tail ++ b.tail)⟩

omit [BEq α] in
theorem last_cons (k : Nat) (a : α) (u : List α) (h : k ≤ u.length) : last k (a :: u) = last k u := by
  unfold last
  rw [List.length_cons, show u.length + 1 - k = (u.length - k) + 1 by omega, List.drop_succ_cons]

omit [BEq α] in
theorem last_all (k : Nat) (u : List α) (h : u.length ≤ k) : last k u = u := by
  unfold last; rw [show u.length - k = 0 by omega]; rfl

omit [BEq α] in
theorem grams_short (n : Nat) (u : List α) (h : u.length < n) : grams n u = [] := by
  induction u with
  | nil => rfl
  | cons a u ih =>
    have : ¬ n ≤ (a :: u).length := by omega
    simp only [grams, this, ite_false, List.nil_append]
    exact ih (by simp at h; omega)

theorem grams_join (n : Nat) (hn : 1 ≤ n) (u w g : List α) :
    (grams n (u ++ w)).count g =
      (grams n u).count g + (grams n w).count g + (cross n (last (n - 1) u) (w.take (n - 1))).count g := by
  induction u with
  | nil => simp [grams, last, cross]
  | cons a u ih =>
    by_cases h : n - 1 ≤ u.length
    · have h1 : n ≤ (a :: (u ++ w)).length := by simp; omega
      have h2 : n ≤ (a :: u).length := by simp; omega
      have h3 : (a :: (u ++ w)).take n = (a :: u).take n := by
        rw [← List.cons_append, List.take_append_of_le_length h2]
      rw [last_cons _ _ _ h, List.cons_append]
      simp only [grams, h1, h2, ite_true, h3, List.count_append, ih]
      omega
    · have hu : (a :: u).length ≤ n - 1 := by simp; omega
      have h2 : ¬ n ≤ (a :: u).length := by omega
      have e1 := last_all (n - 1) (a :: u) hu
      have e2 := last_all (n - 1) u (by omega)
      rw [e2] at ih
      rw [e1, List.cons_append]
      have h4 : (n ≤ (a :: (u ++ w)).length) ↔ (n ≤ (a :: u ++ w.take (n - 1)).length) := by
        simp [List.length_take]; omega
      have h5 : (a :: (u ++ w)).take n = (a :: u ++ w.take (n - 1)).take n := by
        rw [← List.cons_append, List.take_append, List.take_append, List.take_take]
        congr 2; simp; omega
      simp only [grams, cross, h2, ite_false, List.nil_append, List.count_append, ih]
      by_cases h6 : n ≤ (a :: (u ++ w)).length
      · have h7 := h4.mp h6
        simp only [h6, h7, ite_true, h5]; omega
      · have h7 := fun h => h6 (h4.mpr h)
        rw [ite_eq_right h6, ite_eq_right h7]; simp only [List.count_nil]; omega

/-- P9: Φₙ(u·w) = Φₙ(u) ⊗ Φₙ(w), for all words, however short, and every n ≥ 1. -/
theorem P9 (n : Nat) (hn : 1 ≤ n) (u w : List α) : phi n (u ++ w) = join n (phi n u) (phi n w) := by
  have h1 : (u ++ w).take (n - 1) = (u.take (n - 1) ++ w.take (n - 1)).take (n - 1) := by
    simp only [List.take_append, List.take_take, List.length_take]
    congr 1
    · congr 1; omega
    · congr 1; omega
  have h3 : last (n - 1) (u ++ w) = last (n - 1) (last (n - 1) u ++ last (n - 1) w) := by
    unfold last
    simp only [List.drop_append, List.length_append, List.length_drop, List.drop_drop]
    rcases Nat.le_total (n - 1) w.length with h | h
    · rw [List.drop_eq_nil_of_le (as := u) (by omega), List.drop_eq_nil_of_le (as := u) (by omega)]
      congr 2; omega
    · congr 1
      · congr 1; omega
      · congr 1; omega
  simp only [phi, join, State.mk.injEq]
  exact ⟨h1, funext (grams_join n hn u w), h3⟩

/-- Joining states of words is associative, because joining words is. -/
theorem P9_assoc (n : Nat) (hn : 1 ≤ n) (u v w : List α) :
    join n (join n (phi n u) (phi n v)) (phi n w) = join n (phi n u) (join n (phi n v) (phi n w)) := by
  rw [← P9 n hn, ← P9 n hn, ← P9 n hn, ← P9 n hn, List.append_assoc]

omit [BEq α] in
/-- For n = 1 the n-grams are the letters, so Φ₁ is π. -/
theorem P9_one (w : List α) : grams 1 w = w.map fun a => [a] := by
  induction w with
  | nil => rfl
  | cons a w ih => simp [grams, ih]

end Window

/-- The first draft's claim, that n-gram counts simply add, is false. -/
theorem P9_not_additive :
    ¬ ∀ u w : List Letter, ∀ g, (grams 2 (u ++ w)).count g = (grams 2 u).count g + (grams 2 w).count g :=
  fun h => absurd (h [0, 1] [4, 7] [1, 4]) (by decide)

/-! ### P10: a deck determines its word exactly when it has one Eulerian path -/

section Euler
variable {α : Type}

/-- A letter, or one of the two end marks ⊳ and ⊲. -/
inductive Mark (α : Type) where
  | start : Mark α
  | letter : α → Mark α
  | stop : Mark α
deriving DecidableEq

/-- The word between n-1 start marks and n-1 stop marks. -/
def pad (n : Nat) (w : List α) : List (Mark α) :=
  List.replicate (n - 1) .start ++ w.map .letter ++ List.replicate (n - 1) .stop

/-- A path in the graph whose points are (n-1)-grams, and in which an n-gram `e` leads from its
    first n-1 letters to its last n-1. The list holds the n-grams in the order they are used. -/
inductive Path {β : Type} (n : Nat) : List β → List (List β) → List β → Prop where
  | nil (p : List β) : Path n p [] p
  | cons (e : List β) (es : List (List β)) (q : List β) :
      e.length = n → Path n (e.drop 1) es q → Path n (e.take (n - 1)) (e :: es) q

/-- A path from the start marks to the stop marks that uses each n-gram of `w`'s deck as often as
    the deck holds it. Equal n-grams are not told apart. -/
def Eulerian (n : Nat) (w : List α) (es : List (List (Mark α))) : Prop :=
  Path n (List.replicate (n - 1) .start) es (List.replicate (n - 1) .stop) ∧ es.Perm (grams n (pad n w))

theorem path_of_word {β : Type} (n : Nat) (hn : 1 ≤ n) (s : List β) (h : n - 1 ≤ s.length) :
    Path n (s.take (n - 1)) (grams n s) (last (n - 1) s) := by
  induction s with
  | nil => simp only [grams, last, List.take_nil, List.drop_nil]; exact .nil _
  | cons a s ih =>
    by_cases h1 : n ≤ (a :: s).length
    · have h2 : n - 1 ≤ s.length := by simp at h1; omega
      have e1 : (a :: s).take (n - 1) = ((a :: s).take n).take (n - 1) := by
        rw [List.take_take]; congr 1; omega
      have e2 : s.take (n - 1) = ((a :: s).take n).drop 1 := by
        obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
        simp
      rw [last_cons _ _ _ h2, e1]
      simp only [grams, h1, ite_true, List.singleton_append]
      exact .cons _ _ _ (by rw [List.length_take]; omega) (e2 ▸ ih h2)
    · have h2 : (a :: s).length = n - 1 := by omega
      rw [grams_short n _ (by omega), last_all _ _ (by omega), List.take_of_length_le (by omega)]
      exact .nil _

theorem word_of_path {β : Type} (n : Nat) (hn : 2 ≤ n) (p q : List β) (es : List (List β))
    (h : Path n p es q) (hp : p.length = n - 1) :
    ∃ s, n - 1 ≤ s.length ∧ s.take (n - 1) = p ∧ grams n s = es ∧ last (n - 1) s = q := by
  induction h with
  | nil p => exact ⟨p, by omega, List.take_of_length_le (by omega), grams_short n p (by omega), last_all _ _ (by omega)⟩
  | cons e es q he _ ih =>
    obtain ⟨s, h1, h2, h3, h4⟩ := ih (by rw [List.length_drop]; omega)
    obtain ⟨k, rfl⟩ : ∃ k, n = k + 2 := ⟨n - 2, by omega⟩
    match e, he with
    | a :: e, he =>
      simp only [Nat.add_one_sub_one, List.drop_succ_cons, List.drop_zero] at h1 h2 h4 ⊢
      have h5 : (a :: s).take (k + 2) = a :: e := by rw [List.take_succ_cons, h2]
      refine ⟨a :: s, by simp; omega, ?_, ?_, ?_⟩
      · rw [← h5, List.take_take]; congr 1; omega
      · have : k + 2 ≤ (a :: s).length := by simp; omega
        simp only [grams, this, ite_true, h5, h3, List.singleton_append]
      · rw [last_cons _ _ _ h1, h4]

theorem grams_inj {β : Type} (n : Nat) (hn : 1 ≤ n) (s t : List β) (hs : n - 1 ≤ s.length)
    (ht : n - 1 ≤ t.length) (h : s.take (n - 1) = t.take (n - 1)) (g : grams n s = grams n t) : s = t := by
  induction s generalizing t with
  | nil =>
    have : n = 1 := by simp at hs; omega
    subst this
    cases t with
    | nil => rfl
    | cons b t => simp [grams] at g
  | cons a s ih =>
    by_cases h1 : n ≤ (a :: s).length
    · cases t with
      | nil => simp [grams] at g; simp at h1; omega
      | cons b t =>
        by_cases h2 : n ≤ (b :: t).length
        · simp only [grams, h1, h2, ite_true, List.singleton_append, List.cons.injEq] at g
          obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
          simp only [List.take_succ_cons, List.cons.injEq] at g
          rw [g.1.1, ih t (by simp at h1 ⊢; omega) (by simp at h2 ⊢; omega) g.1.2 g.2]
        · rw [grams_short n (b :: t) (by omega)] at g
          simp [grams] at g; simp at h1; omega
    · have h2 : ¬ n ≤ t.length := by
        intro h2
        rw [grams_short n (a :: s) (by omega)] at g
        cases t with
        | nil => simp at h2; omega
        | cons b t => simp [grams] at g; simp at h2; omega
      rwa [List.take_of_length_le (by omega), List.take_of_length_le (by omega)] at h

theorem grams_length {β : Type} (n : Nat) (hn : 1 ≤ n) (s : List β) :
    (grams n s).length = s.length - (n - 1) := by
  induction s with
  | nil => simp [grams]
  | cons a s ih =>
    by_cases h : n ≤ (a :: s).length
    · have h' := h
      simp only [List.length_cons] at h'
      simp only [grams, ite_true, List.singleton_append, List.length_cons, h', ih]
      omega
    · rw [grams_short n _ (by omega)]; simp at h ⊢; omega

/-- The last letters of the n-grams are the word without its first n-1 letters. -/
theorem grams_ends {β : Type} (n : Nat) (hn : 1 ≤ n) (s : List β) :
    (grams n s).map List.getLast? = (s.drop (n - 1)).map some := by
  induction s with
  | nil => simp [grams]
  | cons a s ih =>
    obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
    simp only [Nat.add_one_sub_one] at ih ⊢
    by_cases h : k + 1 ≤ (a :: s).length
    · have hk : k < (a :: s).length := h
      simp only [grams, h, ite_true, List.singleton_append, List.map_cons, ih]
      rw [List.drop_eq_getElem_cons hk, List.map_cons, List.drop_succ_cons]
      congr 1
      rw [List.getLast?_eq_getElem?, List.length_take, Nat.min_eq_left h, List.getElem?_take]
      simp
    · rw [grams_short _ _ (by omega), List.drop_eq_nil_of_le (by omega)]; rfl

/-- Their first letters are the word without its last n-1 letters. -/
theorem grams_starts {β : Type} (n : Nat) (hn : 1 ≤ n) (s : List β) :
    (grams n s).map List.head? = (s.take (s.length - (n - 1))).map some := by
  induction s with
  | nil => simp [grams]
  | cons a s ih =>
    obtain ⟨k, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
    simp only [Nat.add_one_sub_one] at ih ⊢
    by_cases h : k + 1 ≤ (a :: s).length
    · have : (a :: s).length - k = (s.length - k) + 1 := by simp at h ⊢; omega
      simp only [grams, h, ite_true, List.singleton_append, List.map_cons, ih, this, List.take_succ_cons,
        List.head?_cons]
    · rw [grams_short _ _ (by omega), show (a :: s).length - k = 0 by omega]; rfl

theorem pad_length (n : Nat) (w : List α) : (pad n w).length = w.length + 2 * (n - 1) := by
  simp [pad]; omega

theorem pad_take (n : Nat) (w : List α) : (pad n w).take (n - 1) = List.replicate (n - 1) .start := by
  unfold pad; rw [List.append_assoc, List.take_left' (by simp)]

theorem pad_last (n : Nat) (w : List α) : last (n - 1) (pad n w) = List.replicate (n - 1) .stop := by
  unfold last pad; exact List.drop_left' (by simp; omega)

theorem pad_inj (n : Nat) (u w : List α) (h : pad n u = pad n w) : u = w := by
  unfold pad at h
  exact (List.map_inj_right fun _ _ e => Mark.letter.inj e).mp
    (List.append_cancel_left (List.append_cancel_right h))

/-- A word with the same deck gives an Eulerian path: its own n-grams, in order. -/
theorem P10_path (n : Nat) (hn : 2 ≤ n) (u w : List α) (h : (grams n (pad n u)).Perm (grams n (pad n w))) :
    Eulerian n w (grams n (pad n u)) := by
  have := path_of_word n (by omega) (pad n u) (by rw [pad_length]; omega)
  rw [pad_take, pad_last] at this
  exact ⟨this, h⟩

/-- Every Eulerian path is that of exactly one word. So the words sharing a deck and the Eulerian
    paths of the deck correspond one to one, and there are equally many of them. -/
theorem P10_word (n : Nat) (hn : 2 ≤ n) (w : List α) (es : List (List (Mark α))) (h : Eulerian n w es) :
    ∃ u, grams n (pad n u) = es ∧ ∀ v, grams n (pad n v) = es → v = u := by
  obtain ⟨hp, perm⟩ := h
  obtain ⟨s, h1, h2, h3, h4⟩ := word_of_path n hn _ _ _ hp (by simp)
  have len : s.length = w.length + 2 * (n - 1) := by
    have := perm.length_eq
    rw [← h3, grams_length n (by omega), grams_length n (by omega), pad_length] at this
    omega
  -- no letter after the first n-1 is a start mark
  have a1 : Mark.start ∉ s.drop (n - 1) := by
    intro m
    have m := List.mem_map_of_mem (f := some) m
    rw [← grams_ends n (by omega), h3, (perm.map _).mem_iff, grams_ends n (by omega)] at m
    unfold pad at m
    rw [List.append_assoc, List.drop_left' (by simp)] at m
    simp at m
  have a2 : Mark.stop ∉ s.take (s.length - (n - 1)) := by
    intro m
    have m := List.mem_map_of_mem (f := some) m
    rw [← grams_starts n (by omega), h3, (perm.map _).mem_iff, grams_starts n (by omega), pad_length] at m
    unfold pad at m
    rw [List.take_left' (by simp; omega)] at m
    simp at m
  let m := (s.drop (n - 1)).take w.length
  have split : s = List.replicate (n - 1) .start ++ m ++ List.replicate (n - 1) .stop := by
    have e : s.drop (n - 1) = m ++ List.replicate (n - 1) .stop := by
      rw [← List.take_append_drop w.length (s.drop (n - 1)), List.drop_drop, ← h4]
      unfold last; congr 2; omega
    rw [List.append_assoc, ← e, ← h2, List.take_append_drop]
  have letters : ∀ x ∈ m, ∃ a, x = Mark.letter a := by
    intro x hx
    have b1 : x ∈ s.drop (n - 1) := List.mem_of_mem_take hx
    have b2 : x ∈ s.take (s.length - (n - 1)) := by
      have : m = (s.take (s.length - (n - 1))).drop (n - 1) := by
        show (s.drop (n - 1)).take w.length = _
        rw [List.drop_take]; congr 1; omega
      rw [this] at hx; exact List.mem_of_mem_drop hx
    match x with
    | .start => exact absurd b1 a1
    | .stop => exact absurd b2 a2
    | .letter a => exact ⟨a, rfl⟩
  have all : ∀ l : List (Mark α), (∀ x ∈ l, ∃ a, x = Mark.letter a) → ∃ u : List α, l = u.map .letter := by
    intro l
    induction l with
    | nil => exact fun _ => ⟨[], rfl⟩
    | cons x l ih =>
      intro h
      obtain ⟨a, rfl⟩ := h x (List.mem_cons_self ..)
      obtain ⟨u, rfl⟩ := ih fun y hy => h y (List.mem_cons_of_mem _ hy)
      exact ⟨a :: u, rfl⟩
  obtain ⟨u, hu⟩ := all m letters
  have hs : s = pad n u := by rw [split, hu]; rfl
  refine ⟨u, hs ▸ h3, fun v hv => pad_inj n v u (grams_inj n (by omega) _ _ ?_ ?_ ?_ ?_)⟩
  · rw [pad_length]; omega
  · rw [pad_length]; omega
  · rw [pad_take, pad_take]
  · rw [hv, ← hs, h3]

/-- P10: the deck determines the word if and only if the deck has a single Eulerian path. -/
theorem P10 (n : Nat) (hn : 2 ≤ n) (w : List α) :
    (∀ u, (grams n (pad n u)).Perm (grams n (pad n w)) → u = w) ↔
      ∀ es, Eulerian n w es → es = grams n (pad n w) := by
  constructor
  · intro h es he
    obtain ⟨u, hu, _⟩ := P10_word n hn w es he
    rw [← hu, h u (hu ▸ he.2)]
  · intro h u hu
    obtain ⟨_, _, one⟩ := P10_word n hn w _ (P10_path n hn u w hu)
    rw [one u rfl, one w (h _ (P10_path n hn u w hu)).symm]

theorem path_unique {β : Type} (n : Nat) (p q r : List β) (es fs : List (List β)) (h : Path n p es q)
    (g : Path n p fs r) (perm : es.Perm fs) (once : (es.map (List.take (n - 1))).Nodup) : es = fs := by
  induction h generalizing fs r with
  | nil p => exact perm.nil_eq
  | cons e es q _ _ ih =>
    generalize hp : e.take (n - 1) = p at g
    cases g with
    | nil => exact absurd perm.length_eq (by simp)
    | cons f fs _ _ g =>
      have same : e = f := by
        rcases List.mem_cons.mp (perm.symm.subset (List.mem_cons_self ..)) with h | h
        · exact h.symm
        · have := (List.nodup_cons.mp once).1
          exact absurd (List.mem_map.mpr ⟨f, h, hp.symm⟩) this
      subst same
      rw [ih _ _ g (perm.cons_inv) (List.nodup_cons.mp once).2]

/-- Corollary 1: when no two n-grams begin with the same n-1 letters, the deck determines the word. -/
theorem P10_when_starts_differ (n : Nat) (hn : 2 ≤ n) (w : List α)
    (once : ((grams n (pad n w)).map (List.take (n - 1))).Nodup) :
    ∀ u, (grams n (pad n u)).Perm (grams n (pad n w)) → u = w :=
  (P10 n hn w).mpr fun _ h =>
    (path_unique n _ _ _ _ _ (P10_path n hn w w (List.Perm.refl _)).1 h.1 h.2.symm once).symm

end Euler

/-- It is not enough that the n-grams differ from each other: `abaca` and `acaba` have the same
    bigrams, each once. -/
theorem P10_distinct_not_enough :
    ¬ ∀ u w : List (Fin 3), (grams 2 (pad 2 w)).Nodup →
      (grams 2 (pad 2 u)).Perm (grams 2 (pad 2 w)) → u = w :=
  fun h => absurd (h [0, 2, 0, 1, 0] [0, 1, 0, 2, 0] (by decide) (by decide)) (by decide)

/-- Reading backwards does not keep the deck in general: two different letters are enough. -/
theorem P10_reversal_not_always :
    ¬ ∀ w : List Bool, (grams 2 (pad 2 w)).Perm (grams 2 (pad 2 w.reverse)) := by
  intro h
  have := (h [true, false]).mem_iff (a := [.start, .letter true])
  simp [grams, pad] at this

/-! ### CHSH: no joint distribution of four ±1 quantities exceeds 2 -/

def sign (b : Bool) : Rat := if b then 1 else -1

/-- One outcome: its weight and the four signs a, a', b, b'. -/
structure Outcome where
  weight : Rat
  a : Bool
  a' : Bool
  b : Bool
  b' : Bool

def mean (f : Outcome → Rat) (d : List Outcome) : Rat := (d.map fun o => o.weight * f o).sum

theorem CHSH (d : List Outcome) (pos : ∀ o ∈ d, 0 ≤ o.weight) (one : (d.map Outcome.weight).sum = 1) :
    mean (fun o => sign o.a * sign o.b) d - mean (fun o => sign o.a * sign o.b') d
      + mean (fun o => sign o.a' * sign o.b) d + mean (fun o => sign o.a' * sign o.b') d ≤ 2 := by
  suffices h : mean (fun o => sign o.a * sign o.b) d - mean (fun o => sign o.a * sign o.b') d
      + mean (fun o => sign o.a' * sign o.b) d + mean (fun o => sign o.a' * sign o.b') d
      ≤ 2 * (d.map Outcome.weight).sum by rw [one] at h; grind
  clear one
  induction d with
  | nil => simp only [mean, List.map_nil, List.sum_nil]; decide +kernel
  | cons o d ih =>
    have ih := ih fun x hx => pos x (List.mem_cons_of_mem _ hx)
    have hw := pos o (List.mem_cons_self ..)
    simp only [mean, List.map_cons, List.sum_cons] at ih ⊢
    rcases o with ⟨w, a, a', b, b'⟩
    cases a <;> cases a' <;> cases b <;> cases b' <;> simp only [sign] at ih hw ⊢ <;> grind

end CQRFCore

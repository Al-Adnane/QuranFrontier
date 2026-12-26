/-
  Statements of open problems, and nothing else.

  No theorem, no `sorry`, no axiom: this file records what the conjecture *says* in the
  only toolchain we can audit (core Lean 4, no Mathlib). It exists because of the 2026
  failure mode documented in arXiv:2610.08144 — a Lean-checked proof whose formal
  statement did not correspond to the natural-language claim. A formal statement with no
  proof is honest; a formal statement that is secretly a proxy for the real one is the
  dangerous artefact.

  Three conjectures can be stated faithfully here because their objects are `Nat`:
  Collatz, Goldbach, twin primes. The Riemann hypothesis cannot: it quantifies over ℂ and
  the zeta function, which this toolchain does not contain. Defining a stand-in and
  calling it RH would be precisely the autoformalisation error we refuse.

  `#print axioms` on a `def` of type `Prop` reports nothing, because a statement is not a
  claim of proof. That is the point of keeping them as `def`.
-/

namespace CQRF.OpenProblems

/-- `d` divides `n`, computably (0 divides nothing). -/
def divides (d n : Nat) : Bool := d != 0 && n % d == 0

/-- Primality, computably: at least 2, and no divisor in `[2, p)`. -/
def isPrimeB (p : Nat) : Bool :=
  if p < 2 then false else (List.range p).all (fun d => d < 2 || !divides d p)

/-- `p` is prime. Defined by the computable test so the statement carries no hidden
    decidability hypothesis, and `decide` can check instances of it. `abbrev` so instance
    search unfolds it. -/
abbrev IsPrime (p : Nat) : Prop := isPrimeB p = true

/-- `n` is even. -/
def Even (n : Nat) : Prop := ∃ k, n = 2 * k

/-- One Collatz step: halve if even, otherwise 3n+1. -/
def collatzStep (n : Nat) : Nat :=
  if n % 2 = 0 then n / 2 else 3 * n + 1

/-- `k` Collatz steps from `n`. -/
def collatzIter : Nat → Nat → Nat
  | 0, n => n
  | k + 1, n => collatzIter k (collatzStep n)

/-- Every positive integer reaches 1 under the Collatz map. Open. -/
def Collatz : Prop := ∀ n, 0 < n → ∃ k, collatzIter k n = 1

/-- Every even integer ≥ 4 is a sum of two primes. Open. -/
def Goldbach : Prop := ∀ n, 4 ≤ n → Even n → ∃ p q, IsPrime p ∧ IsPrime q ∧ p + q = n

/-- Infinitely many primes `p` with `p + 2` also prime. Open. -/
def TwinPrimes : Prop := ∀ n, ∃ p, n < p ∧ IsPrime p ∧ IsPrime (p + 2)

/-- Sanity: the predicates are not vacuous. `IsPrime 7` and `Even 6` hold definitionally,
    so a statement built on them speaks about real numbers. -/
example : IsPrime 7 := by decide
example : Even 6 := ⟨3, rfl⟩
example : collatzStep 6 = 3 := by decide
example : collatzStep 7 = 22 := by decide
example : collatzIter 8 6 = 1 := by decide

end CQRF.OpenProblems

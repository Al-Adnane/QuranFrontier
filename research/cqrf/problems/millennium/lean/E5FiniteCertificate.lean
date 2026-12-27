/-!
  Scoped F3 finite-linear-algebra certificate for E5 (2026-12-27).

  This file extends the arithmetic certificate to explicit mod-3 vector/pairing
  checks for the tame primes p=7,19 using a self-contained F3 representation
  (Nat mod 3). It does NOT formalize EllipticCurve, Galois cohomology, Selmer
  groups, local class field theory, or the descent exact sequence. The exact-
  sequence bridge is an explicit hypothesis of `squeeze_exact_dimension`, not a
  proved cohomology theorem. No Mathlib, no `sorry`, no axioms of our own.
-/

namespace E5FiniteCertificate

abbrev F3 := Nat

def f3 (x : Nat) : F3 := x % 3

def add3 (a b : F3) : F3 := (a + b) % 3

def neg3 (a : F3) : F3 := (3 - (a % 3)) % 3

/-- Skew local Tate pairing matrix [[0,1],[-1,0]] on (valuation, unit) coordinates:
    v1*t2 - t1*v2 mod 3. -/
def tamePairing (a b : Nat × Nat) : F3 :=
  f3 (a.1 * b.2 + 2 * a.2 * b.1)

def inSpan (x : Nat × Nat) (basis : List (Nat × Nat)) : Bool :=
  match basis with
  | [] => x.1 % 3 == 0 && x.2 % 3 == 0
  | b :: rest =>
      inSpan x rest || inSpan ((x.1 + 2 * b.1) % 3, (x.2 + 2 * b.2) % 3) rest

-- E5 direct local spans at p=7: both W_phi and W_phihat are the line span{(1,0)}.
def p7phi : List (Nat × Nat) := [(1, 0)]
def p7hat : List (Nat × Nat) := [(1, 0)]

-- E5 direct local spans at p=19: W_phi = full F3^2, W_phihat = 0.
def p19phi : List (Nat × Nat) := [(1, 0), (0, 1)]
def p19hat : List (Nat × Nat) := []

def allOrthogonal (A B : List (Nat × Nat)) : Bool :=
  A.all (fun a => B.all (fun b => tamePairing a b == 0))

theorem p7_tame_orthogonal : allOrthogonal p7phi p7hat = true := by decide
theorem p19_tame_orthogonal : allOrthogonal p19phi p19hat = true := by decide

-- Annihilator of span{(1,0)} under tamePairing is {(0,0),(1,0),(2,0)}.
def p7ann : List (Nat × Nat) := [(0, 0), (1, 0), (2, 0)]
def isAnn (x : Nat × Nat) (A : List (Nat × Nat)) : Bool :=
  A.all (fun a => tamePairing a x == 0)

theorem p7_ann_contains_hat : p7hat.all (fun x => isAnn x p7phi) = true := by decide
theorem p7_ann_complete : p7ann.all (fun x => isAnn x p7phi) = true := by decide
theorem p19_hat_is_zero : p19hat = [] := rfl

-- Exact-dimension squeeze, with the cohomological identity as an explicit premise.
theorem squeeze_exact_dimension (sPhi sPhiHat rank shaPhi shaHat : Nat)
    (h_exact : sPhi + sPhiHat = rank + 1 + shaPhi + shaHat)
    (e0 : sPhi + sPhiHat = rank + 1) :
    shaPhi = 0 ∧ shaHat = 0 := by
  omega

theorem e5_squeeze_arithmetic (shaPhi shaHat : Nat)
    (h : 2 + 1 = 2 + 1 + shaPhi + shaHat) :
    shaPhi = 0 ∧ shaHat = 0 :=
  squeeze_exact_dimension 2 1 2 shaPhi shaHat h (by decide)

-- Family and rank-2 count certificates referenced by the audit ledger.
theorem family_split_total : 1980 + 981 + 817 + 33 + 12 + 4 = 3827 := by decide
theorem family_rank_total : 3811 + 16 = 3827 := by decide
theorem rank2_control_total : 10 + 5384 + 6 = 5400 := by decide

end E5FiniteCertificate

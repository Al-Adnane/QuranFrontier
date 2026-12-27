/-!
  Scoped F3 certificate: finite arithmetic checks for the E5 3-isogeny descent
  and the 3,827-curve family counts.

  IMPORTANT SCOPE: this file kernel-checks only the finite natural-number
  dimension/arithmetic certificate. It does NOT formalize elliptic curves,
  Galois cohomology, Selmer groups, or the descent exact sequences. It is a
  scoped Lean 4 core artifact, not a formal proof of BSD or of Sha[3] = 0.
  No Mathlib, no `sorry`, no axioms of our own.
-/

namespace E5Certificate

/-- Dimension squeeze: if the computed Selmer dimension sum equals r+1 and also
equals r+1 plus both Sha-kernel dimensions, both kernel dimensions are zero. -/
theorem squeeze (sPhi sP r shaPhi shaP : Nat)
    (h0 : sPhi + sP = r + 1)
    (h1 : sPhi + sP = r + 1 + shaPhi + shaP) :
    shaPhi = 0 ∧ shaP = 0 := by
  omega

-- E5 = 1862a1: direct Selmer dimensions, rank, and the assumed exact-sequence identity.
def e5SelPhi : Nat := 2
def e5SelPhiHat : Nat := 1
def e5Rank : Nat := 2

theorem e5_dimension_sum : e5SelPhi + e5SelPhiHat = e5Rank + 1 := by decide

/-- Conditional on the exact-sequence dimension identity, excess zero forces the two
E5 Sha-kernel dimensions to vanish (the cohomological inputs are outside this file). -/
theorem e5_squeeze (shaPhi shaP : Nat)
    (h1 : e5SelPhi + e5SelPhiHat = e5Rank + 1 + shaPhi + shaP) :
    shaPhi = 0 ∧ shaP = 0 :=
  squeeze e5SelPhi e5SelPhiHat e5Rank shaPhi shaP e5_dimension_sum h1

-- E5 local certificate entries: (dim H^1(Q_p,Z/3), dim W_phi, dim W_phihat).
def e5Local : List (Nat × Nat × Nat) :=
  [(1, 1, 0), (2, 1, 1), (2, 1, 1), (2, 2, 0)]

def localDualityOK : Bool :=
  e5Local.all (fun t => t.2.1 + t.2.2 == t.1)

theorem e5_local_duality_dims : localDualityOK = true := by decide

-- Family counts from the 3,827-curve computation.
def splitTotal : Nat := 1980 + 981 + 817 + 33 + 12 + 4
def rankTotal : Nat := 3811 + 16

theorem family_split_total : splitTotal = 3827 := by decide
theorem family_rank_total : rankTotal = 3827 := by decide

-- Rank-2 calibration: 10 positive controls, 5,384 true negatives, 6 unresolved.
theorem rank2_counts : 10 + 5384 + 6 = 5400 := by decide

end E5Certificate

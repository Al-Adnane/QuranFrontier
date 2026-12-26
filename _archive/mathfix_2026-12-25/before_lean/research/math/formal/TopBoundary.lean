/-  CQRF v5 — Top-boundary gap structure for ℓ=2 (core Lean 4, no mathlib).
    T1(iii): of the 99 integers in (1900, 2000), NONE is a sum of two Abjad
    values, while both endpoints 1900 = 1000+900 and 2000 = 1000+1000 are.
    Stated via an explicit Boolean decision procedure over the 28² pairs,
    proved by `decide`. Nothing here is a tafsīr or meaning claim. -/
namespace CQRFTopBoundary

set_option maxRecDepth 100000
set_option maxHeartbeats 1000000

def abjadTable : Nat → Nat
  | 0 => 1 | 1 => 2 | 2 => 400 | 3 => 500 | 4 => 3 | 5 => 8 | 6 => 600
  | 7 => 4 | 8 => 700 | 9 => 200 | 10 => 7 | 11 => 60 | 12 => 300 | 13 => 90
  | 14 => 800 | 15 => 9 | 16 => 900 | 17 => 70 | 18 => 1000 | 19 => 80 | 20 => 100
  | 21 => 20 | 22 => 30 | 23 => 40 | 24 => 50 | 25 => 5 | 26 => 6 | 27 => 10
  | _ => 0

def allPairs : List (Nat × Nat) :=
  (List.finRange 28).flatMap fun i => (List.finRange 28).map fun j =>
    (abjadTable i.val, abjadTable j.val)

/-- Decision procedure: is `a` a sum of two Abjad values? -/
def isPairSum (a : Nat) : Bool :=
  allPairs.any fun p => decide (p.1 + p.2 = a)

/-- Upper endpoint realized: 2000 = 1000 + 1000 (two ghayns). -/
theorem top_endpoint_realized : isPairSum 2000 = true := by
  decide

/-- Lower edge of the gap interval realized: 1900 = 1000 + 900. -/
theorem gap_edge_realized : isPairSum 1900 = true := by
  decide

/-- T1(iii): every integer strictly between is missed — the full gap interval. -/
theorem top_boundary_gap : ∀ k : Fin 99, isPairSum (1901 + k.val) = false := by
  decide

end CQRFTopBoundary

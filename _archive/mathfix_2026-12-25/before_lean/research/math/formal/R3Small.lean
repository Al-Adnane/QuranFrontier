/-  CQRF v5 — Certified small Ramsey-type fact: r₃(8) = 4 (core Lean 4, no mathlib).
    Work in Fin 8 (values 0..7 ~ the set {1..8} shifted). A set is 3-AP-free if
    no triple a < b < c with b - a = c - b is fully contained.
    - Lower bound: explicit witness {0,1,3,4}, checked by `decide`.
    - Upper bound: every 5-element subset of Fin 8 contains a 3-AP (`decide`
      over the C(8,5) = 56 subsets, enumerated as a literal list).
    Nothing here is a tafsīr or meaning claim. -/
namespace CQRFReductions

set_option maxRecDepth 100000
set_option maxHeartbeats 1000000

/-- All 3-term arithmetic progressions inside {0..7}, as index triples. -/
def triples8 : List (Nat × Nat × Nat) :=
  [(0,1,2),(0,2,4),(0,3,6),(1,2,3),(1,3,5),(1,4,7),(2,3,4),(2,4,6),
   (2,5,8),(3,4,5),(3,5,7),(4,5,6),(5,6,7),(0,4,8)]
  |>.filter fun t => decide (t.2.2 < 8)

/-- Boolean 3-AP test for a mask (bit i = membership of i). -/
def maskHas3AP (mask : Nat) : Bool :=
  triples8.any fun t =>
    decide (mask &&& (1 <<< t.1) != 0) &&
    decide (mask &&& (1 <<< t.2.1) != 0) &&
    decide (mask &&& (1 <<< t.2.2) != 0)

/-- Population count of the low 8 bits. -/
def pop8 (mask : Nat) : Nat :=
  ((List.finRange 8).filter fun i => decide (mask &&& (1 <<< i.val) != 0)).length

/-- Lower bound witness: {0,1,3,4} is 3-AP-free with 4 elements. -/
theorem r3_8_witness : maskHas3AP 0b00011011 = false ∧ pop8 0b00011011 = 4 := by
  decide

/-- Upper bound: no 5-element subset of {0..7} is 3-AP-free. -/
theorem r3_8_upper : ∀ m : Fin 256, pop8 m.val = 5 → maskHas3AP m.val = true := by
  decide

end CQRFReductions

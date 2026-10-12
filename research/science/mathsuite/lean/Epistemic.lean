/-  CQRF — Epistemic hierarchy as a Lean order type (core Lean 4, no mathlib).
    Levels L1..L4 with decidable strict order; upward inference is REFUSED
    by construction: there is no term of `UpwardInference .Auxiliary .Divine`.
    Nothing here is a tafsīr or meaning claim. -/
namespace CQRF.Epistemic

inductive Level where
  | Divine
  | Transmitted
  | Methodology
  | Auxiliary
deriving DecidableEq, Repr

/-- Rank: lower number = higher authority. -/
def rank : Level → Nat
  | .Divine => 0 | .Transmitted => 1 | .Methodology => 2 | .Auxiliary => 3

def outranks (a b : Level) : Bool := decide (rank a < rank b)

/-- Divine strictly outranks Auxiliary. -/
theorem divine_outranks_aux : outranks .Divine .Auxiliary = true := by decide

/-- The order is strict: nothing outranks itself. -/
theorem outranks_irrefl (a : Level) : outranks a a = false := by
  cases a <;> decide

/-- Transitivity of the hierarchy (64 ground instances, exhaustive). -/
theorem outranks_trans (a b c : Level) :
    outranks a b = true → outranks b c = true → outranks a c = true := by
  cases a <;> cases b <;> cases c <;> decide

/-- Upward inference is uninhabited: no derivation path from Auxiliary to Divine. -/
def UpwardInference : Level → Level → Prop
  | .Auxiliary, .Divine => False
  | .Auxiliary, .Transmitted => False
  | .Methodology, .Divine => False
  | _, _ => True

theorem no_aux_to_divine : ¬ UpwardInference .Auxiliary .Divine :=
  fun h => h

theorem no_aux_to_transmitted : ¬ UpwardInference .Auxiliary .Transmitted :=
  fun h => h

theorem no_method_to_divine : ¬ UpwardInference .Methodology .Divine :=
  fun h => h

end CQRF.Epistemic

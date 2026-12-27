import ComparatorChallenges.BSD

/-- The statement of `WeierstrassCurve.Affine.Rat.weakBSD` (quantified over `E`), with the challenge's two
definitions `NumberField.WeakBSD` and `HasseWeil.HasMeromorphicContinuation` unfolded: only Mathlib remains. -/
def weakBSDStmt : Prop :=
  ∀ (E : WeierstrassCurve.Affine ℚ) [E.IsElliptic],
    ∃ L : ℂ → ℂ,
      (Meromorphic L ∧ ∀ s : ℂ, 3 / 2 < s.re → L s = WeierstrassCurve.LSeries E s) ∧
      meromorphicOrderAt L 1 = Module.finrank ℤ E.Point

/-- Lean accepts the unfolded statement as equal, by definition, to the challenge's. -/
theorem weakBSDStmt_eq :
    weakBSDStmt = ∀ (E : WeierstrassCurve.Affine ℚ) [E.IsElliptic], WeierstrassCurve.Affine.NumberField.WeakBSD E :=
  rfl

#check @WeierstrassCurve.Affine.Rat.weakBSD
#print axioms weakBSDStmt_eq
set_option pp.all true in
#print weakBSDStmt

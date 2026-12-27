import Mathlib.LinearAlgebra.Dimension.Finite
import Mathlib.LinearAlgebra.FiniteDimensional.Defs
import Mathlib.LinearAlgebra.Dimension.Finrank
import Mathlib.Data.ZMod.Basic
import Mathlib.Data.Fintype.Pi
/-!
  E5MathlibLinAlg: the finite F_3 statements about the stored E5 = 1862a1 local data, as REAL
  statements about F_3-subspaces and `Module.finrank` (Mathlib), not table checks.

  Data source: the lists in ../lean/E5LocalData.lean (generated from stored JSON; SHA-256s in that
  file's header; RESULT.md). The vectors below are copied from those lists:
    tateBases : p=2 phi [[0,1]] hat []; p=3 phi [[0,0,0,1]] hat [[0,1]];
                p=7 phi [[1,0]] hat [[1,0]]; p=19 phi [[1,0],[0,1]] hat [].
    storedSelmerBasis : [[0,0,1,0]].
  BOUNDARY: this file proves F_3-linear-algebra facts about those vectors. It does NOT formalize
  elliptic curves, Q_p, Kummer maps, Galois cohomology, Selmer groups as cohomological objects, the
  descent exact sequences or Tate duality. Sha(E)[phi] = 0 is NOT proved here; the bridge is a
  documented interface. BSD is not addressed.
-/
namespace E5MathlibLinAlg
open Module

abbrev F3 := ZMod 3

/-- Rank of a finite family of explicit F_3 vectors: if the family is independent (decided by
    exhaustive check over all coefficient vectors), the span has finrank = number of vectors. -/
theorem finrank_span_of_indep {n k : ℕ} (v : Fin k → Fin n → F3)
    (h : ∀ g : Fin k → F3, ∑ i, g i • v i = 0 → ∀ i, g i = 0) :
    finrank F3 (Submodule.span F3 (Set.range v)) = k := by
  have hli : LinearIndependent F3 v := Fintype.linearIndependent_iff.mpr h
  simpa using finrank_span_eq_card hli

-- p = 3 : W_phi basis (dim 1, in F_3^4) and W_phihat basis (dim 1, in F_3^2)
def p3phi : Fin 1 → Fin 4 → F3 := ![![0,0,0,1]]
def p3hat : Fin 1 → Fin 2 → F3 := ![![0,1]]
-- p = 7 (both sides in F_3^2)
def p7phi : Fin 1 → Fin 2 → F3 := ![![1,0]]
def p7hat : Fin 1 → Fin 2 → F3 := ![![1,0]]
-- p = 19 : W_phi = F_3^2 (dim 2), W_phihat = 0
def p19phi : Fin 2 → Fin 2 → F3 := ![![1,0],![0,1]]
-- p = 2 : W_phi dim 1 in F_3^2, W_phihat = 0
def p2phi : Fin 1 → Fin 2 → F3 := ![![0,1]]

theorem rank_p2phi : finrank F3 (Submodule.span F3 (Set.range p2phi)) = 1 :=
  finrank_span_of_indep _ (by decide)
theorem rank_p3phi : finrank F3 (Submodule.span F3 (Set.range p3phi)) = 1 :=
  finrank_span_of_indep _ (by decide)
theorem rank_p3hat : finrank F3 (Submodule.span F3 (Set.range p3hat)) = 1 :=
  finrank_span_of_indep _ (by decide)
theorem rank_p7phi : finrank F3 (Submodule.span F3 (Set.range p7phi)) = 1 :=
  finrank_span_of_indep _ (by decide)
theorem rank_p7hat : finrank F3 (Submodule.span F3 (Set.range p7hat)) = 1 :=
  finrank_span_of_indep _ (by decide)
theorem rank_p19phi : finrank F3 (Submodule.span F3 (Set.range p19phi)) = 2 :=
  finrank_span_of_indep _ (by decide)

/-- The ranks match the stored `direct` dimensions (dim W_phi, dim W_phihat) = (1,0),(1,1),(1,1),(2,0)
    and the duality sums dim W_phi + dim W_phihat = dim H^1(Q_p,Z/3) = 1,2,2,2 of the stored record. -/
theorem local_duality_sums_by_rank :
    (finrank F3 (Submodule.span F3 (Set.range p2phi)) + 0 = 1) ∧
    (finrank F3 (Submodule.span F3 (Set.range p3phi)) + finrank F3 (Submodule.span F3 (Set.range p3hat)) = 2) ∧
    (finrank F3 (Submodule.span F3 (Set.range p7phi)) + finrank F3 (Submodule.span F3 (Set.range p7hat)) = 2) ∧
    (finrank F3 (Submodule.span F3 (Set.range p19phi)) + 0 = 2) := by
  rw [rank_p2phi, rank_p3phi, rank_p3hat, rank_p7phi, rank_p7hat, rank_p19phi]; decide

/-! ## Sel^{phihat} as an F_3-subspace of Q_S^*/cubes = F_3^4 (coordinates e2,e3,e7,e19) -/

def selBasis : Fin 1 → Fin 4 → F3 := ![![0,0,1,0]]
def selSub : Submodule F3 (Fin 4 → F3) := Submodule.span F3 (Set.range selBasis)

theorem rank_sel : finrank F3 selSub = 1 := finrank_span_of_indep _ (by decide)

/-- Local conditions from the stored alpha-images, evaluated on x = 2^e2 3^e3 7^e7 19^e19:
    p=2: e2 = 0 (image trivial); p=3: e3 = 0 (image = unit line); p=7: unit part of
    2^e2 3^e3 19^e19 is a cube mod 7 (image = valuation line); p=19: e19 = 0 and unit part
    2^e2 3^e3 7^e7 is a cube mod 19 (image trivial). Written with exponents e.val. -/
def cond (e : Fin 4 → F3) : Prop :=
  let a := (e 0).val; let b := (e 1).val; let c := (e 2).val; let d := (e 3).val
  a = 0 ∧ b = 0 ∧ (2 ^ a * 3 ^ b * 19 ^ d) ^ 2 % 7 = 1 ∧ d = 0 ∧ (2 ^ a * 3 ^ b * 7 ^ c) ^ 6 % 19 = 1

instance (e : Fin 4 → F3) : Decidable (cond e) := by unfold cond; infer_instance

/-- The solution set of the stored local conditions IS the F_3-subspace spanned by the stored basis
    (the class of 7), hence has F_3-dimension 1 = stored dim Sel^{phihat}. -/
theorem sel_solution_set_is_subspace : ∀ e : Fin 4 → F3, cond e ↔ e ∈ selSub := by
  intro e
  unfold selSub
  rw [show Set.range selBasis = {selBasis 0} from by
        ext x; simp [Set.mem_range, Fin.exists_fin_one, eq_comm]]
  rw [Submodule.mem_span_singleton]
  revert e; decide

/-- (c) the excess identity as dimensions: dim Sel^phi (stored 2) + dim Sel^phihat (computed above, 1)
    = rank (2) + 1, i.e. excess 0. The value 2 for dim Sel^phi and rank 2 are STORED inputs. -/
theorem excess_zero : 2 + finrank F3 selSub = (2 + 1) + 0 := by rw [rank_sel]

end E5MathlibLinAlg

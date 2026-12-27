import E5LocalData
/-!
  E5LocalTheorems: finite F_3 linear-algebra facts about the STORED local data of E5 = 1862a1.

  BOUNDARY (read this first).
  PROVED (kernel-checked, finite computation): statements about the lists in E5LocalData
  (stored output of PARI/GP + Python scripts), and about explicit finite subsets of
  (Z/3)^4 defined below.
  NOT FORMALIZED: elliptic curves, Q_p, Kummer maps, Galois cohomology, Selmer groups as
  cohomological objects, the descent exact sequence over Q, local Tate duality, correctness of the
  point-sampling that produced the local images. The bridge from these finite facts to
  Sha(E)[phi] = 0 is a DOCUMENTED INTERFACE (see `DescentInterface`, an explicit hypothesis).
  Nothing in this file proves Sha(E5)[3] = 0, BSD, or finiteness of Sha.
-/
namespace E5LocalTheorems
open E5LocalData

/-! ## F_3 span and rank (coefficients 0,1,2; vectors are Nat lists mod 3) -/

def addv (u v : List Nat) : List Nat := List.zipWith (fun a b => (a + b) % 3) u v
def smul (c : Nat) (v : List Nat) : List Nat := v.map fun a => (c * a) % 3

/-- All F_3-combinations of `basis` in F_3^n (with repeats removed). -/
def span (n : Nat) : List (List Nat) → List (List Nat)
  | [] => [List.replicate n 0]
  | b :: bs => ((span n bs).flatMap fun w => [0, 1, 2].map fun c => addv w (smul c b)).eraseDups

/-- `rank` = dimension: size of span = 3^dim. -/
def spanSize (n : Nat) (b : List (List Nat)) : Nat := (span n b).length

/-! ## (b1) dimensions of the stored local images -/

/-- Each stored direct-script local image has span size 3^dim, matching `direct`. -/
theorem tate_spans_match_direct :
    tateBases.all (fun t =>
      direct.any fun d => d.1 == t.1 &&
        spanSize t.2.1 t.2.2.2.1 == 3 ^ d.2.2.1 && spanSize t.2.2.1 t.2.2.2.2 == 3 ^ d.2.2.2) = true := by
  decide +kernel

/-- Local duality sum dim W_phi + dim W_phihat = dim H^1(Q_p, Z/3) in the stored `direct` record. -/
theorem direct_duality_sums : direct.all (fun d => d.2.2.1 + d.2.2.2 == d.2.1) = true := by decide +kernel

/-- alpha-images (stored basis) have span size 3^stored dimension, equal to stored local span counts,
    and their dimension equals dim W_phihat of `direct`. -/
theorem alpha_images_consistent :
    alphaImages.all (fun a =>
      spanSize 2 a.2.1 == 3 ^ a.2.2 &&
      storedLocalSpans.contains (a.1, 3 ^ a.2.2) &&
      direct.any fun d => d.1 == a.1 && d.2.2.2 == a.2.2) = true := by decide +kernel

/-- Stored ratio table agrees with `direct`: (h, d_alpha, d_phi_img) = (dim H^1, dim W_phihat, dim W_phi). -/
theorem ratio_table_matches_direct :
    ratioLocal.all (fun r => direct.any fun d =>
      d.1 == r.1 && d.2.1 == r.2.1 && d.2.2.2 == r.2.2.1 && d.2.2.1 == r.2.2.2.1) = true := by decide +kernel

/-! ## Tame primes 7, 19: skew-form orthogonality (the form is a MODELLING CHOICE, not derived) -/

/-- skew form on (valuation, unit class) coordinates, as in E5FiniteCertificate. -/
def skew (a b : List Nat) : Nat := (a[0]! * b[1]! + 2 * a[1]! * b[0]!) % 3

def perp (W : List (List Nat)) : List (List Nat) :=
  (span 2 [[1, 0], [0, 1]]).filter fun x => W.all fun w => skew w x == 0

/-- At p = 7, 19: W_phihat = W_phi^perp as sets (sizes and containment), under the assumed skew form. -/
theorem tame_hat_is_perp :
    tameSpans.all (fun t =>
      (perp (span 2 t.2.1)).length == (span 2 t.2.2).length &&
      (span 2 t.2.2).all fun x => (perp (span 2 t.2.1)).contains x) = true := by decide +kernel

/-! ## (b2) Sel^{phihat} as a finite subset of Q_S^*/cubes = F_3^4, from the stored local conditions -/

/-- Unit part of x = 2^e2 3^e3 7^e7 19^e19 with the p-part removed, reduced mod p^k. -/
def unitPart (e : List Nat) (p : Nat) : Nat :=
  let fs : List (Nat × Nat) := [(2, e[0]!), (3, e[1]!), (7, e[2]!), (19, e[3]!)]
  (fs.foldl (fun acc q => if q.1 == p then acc else acc * q.1 ^ q.2) 1)

/-- Class of a unit u mod p in F_p^*/cubes encoded in F_3 (0 iff u is a cube); p = 7, 19. -/
def cubeClass (p u : Nat) : Nat :=
  let t := (u ^ ((p - 1) / 3)) % p   -- 1 iff cube
  if t == 1 then 0 else if t == 2 || t == 7 then 1 else 2

/-- Class of a 3-adic unit in Z_3^*/cubes (via u mod 9: +-u = 1 mod 3, class of (u'-1)/3). -/
def class3 (u : Nat) : Nat :=
  let u9 := u % 9
  let u' := if u9 % 3 == 1 then u9 else (9 - u9) % 9
  ((u' - 1) / 3) % 3

/-- Restriction of e = (e2,e3,e7,e19) in F_3^4 to Q_p^*/cubes with coordinates (valuation, unit class).
    At p = 2 the unit group of Z_2 consists of cubes, so only the valuation (1 coordinate). -/
def res (p : Nat) (e : List Nat) : List Nat :=
  match p with
  | 2 => [e[0]!]
  | 3 => [e[1]!, class3 (unitPart e 3)]
  | 7 => [e[2]!, cubeClass 7 (unitPart e 7)]
  | _ => [e[3]!, cubeClass 19 (unitPart e 19)]

def resDim (p : Nat) : Nat := if p == 2 then 1 else 2

def allE : List (List Nat) :=
  (List.range 3).flatMap fun a => (List.range 3).flatMap fun b =>
    (List.range 3).flatMap fun c => (List.range 3).map fun d => [a, b, c, d]

/-- Sel^{phihat}: classes whose local restriction lies in the stored alpha-image span at every p in S. -/
def selHat : List (List Nat) :=
  allE.filter fun e => alphaImages.all fun a => (span (resDim a.1) a.2.1).contains (res a.1 e)

theorem allE_card : allE.length = 81 := by decide +kernel

/-- Sel^{phihat} computed from the stored local conditions has exactly 3 = 3^1 elements ... -/
theorem selHat_card : selHat.length = 3 ^ storedSelPhiHat := by decide +kernel

/-- ... namely the span of the stored global basis [0,0,1,0] (the class of 7) ... -/
theorem selHat_eq_stored_span :
    selHat.length == (span 4 storedSelmerBasis).length &&
    selHat.all (fun x => (span 4 storedSelmerBasis).contains x) = true := by decide +kernel

/-- ... and it is closed under addition (a subgroup). -/
theorem selHat_closed : selHat.all (fun x => selHat.all fun y => selHat.contains (addv x y)) = true := by
  decide +kernel

/-! ## (c) the excess identity (arithmetic on stored numbers) -/

theorem excess_zero : directSelPhi + directSelPhiHat = (directRank + 1) + directExcess ∧ directExcess = 0 := by decide


theorem stored_equals_direct : storedSelPhi = directSelPhi ∧ storedSelPhiHat = directSelPhiHat := by decide

/-- Selmer-ratio bookkeeping on stored numbers: sum of local exponents c_v (finite primes) plus the
    real place exponent -1 (c_inf = 1/3, from e5_selmer_review_2026-12-27.md) equals stored exp_sum = 0;
    plus torsion-ratio exponent 1 gives dim Sel^phi - dim Sel^phihat = 1. -/
theorem ratio_bookkeeping :
    (ratioLocal.foldl (fun s r => s + (r.2.2.2.2 : Int)) 0) + (-1) = (ratioExpSum : Int) ∧
    ratioExpSum + ratioTorsionExp = ratioSelDiff ∧ storedSelPhi = storedSelPhiHat + ratioSelDiff := by decide

/-! ## Interface to the (unformalized) descent exact sequences -/

/-- DOCUMENTED INTERFACE, NOT PROVED. The two hypotheses are the cohomological statements
    dim Sel^phi = dim E'(Q)/phi E(Q) + dim Sha(E)[phi] and
    dim Sel^phihat = dim E(Q)/phihat E'(Q) + dim Sha(E')[phihat] (as F_3-dimensions, Sha parts being
    unknowns). They are NOT derived in this development. -/
structure DescentInterface (shaPhi shaPhiHat : Nat) : Prop where
  seq_phi : storedSelPhi = quotEpOverPhiE + shaPhi
  seq_hat : storedSelPhiHat = quotEOverPhiHatEp + shaPhiHat

/-- Conditional arithmetic only: IF the interface holds for unknown dimensions, THEN they are 0.
    This is a statement about natural numbers; it is not a theorem about Sha(E5). -/
theorem conditional_on_interface (a b : Nat) (h : DescentInterface a b) : a = 0 ∧ b = 0 := by
  have := h.seq_phi; have := h.seq_hat
  simp [storedSelPhi, quotEpOverPhiE, storedSelPhiHat, quotEOverPhiHatEp] at *
  omega

end E5LocalTheorems


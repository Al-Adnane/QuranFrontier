/-!
  E5Unit3: the principal-unit quotient U1/U4 at p = 3, by exhaustive finite check.

  BOUNDARY. This file is pure finite arithmetic on pairs (a,b) in (Z/9)^2 standing for a + b*w,
  w^2 + w + 1 = 0, i.e. the ring Z[w]/(9) = Z[w]/(pi^4), pi = 1 - w. It does NOT formalize
  Q_3(w), local class field theory, Kummer maps or Selmer groups. Nothing here says anything
  about Sha. The generator list is copied from research/ops/outbox/f2_p3_certificate.py
  (SHA-256 recorded in RESULT.md): gens = (2,8), (1,6), (7,3) = 1+pi, 1+pi^2, 1+pi^3.

  Not proved here (and not established anywhere in the stored data): the claimed
  "annihilator of W_phi has dim 3 = h - 1" at p = 3. That needs the local Tate pairing.
-/
namespace E5Unit3

abbrev El := Nat × Nat

def mul9 (x y : El) : El :=
  ((x.1 * y.1 + 8 * x.2 * y.2) % 9, (x.1 * y.2 + x.2 * y.1 + 8 * x.2 * y.2) % 9)

/-- N(a,b) = a^2 - ab + b^2 over Z, reduced mod 9 (written without subtraction). -/
def norm9 (x : El) : Nat := (x.1 * x.1 + 8 * x.1 * x.2 + x.2 * x.2) % 9

def pairs : List El := (List.range 9).flatMap fun a => (List.range 9).map fun b => (a, b)

/-- Principal units: residue 1 mod pi, i.e. a + b = 1 mod 3 (w = 1 mod pi). -/
def U1 : List El := pairs.filter fun x => (x.1 + x.2) % 3 == 1

def one : El := (1, 0)
def gens : List El := [(2, 8), (1, 6), (7, 3)]

def pow9 (x : El) : Nat → El
  | 0 => one
  | n + 1 => mul9 (pow9 x n) x

/-- The 27 products g0^i g1^j g2^k, i,j,k < 3 (the script's table). -/
def generated : List El :=
  (List.range 3).flatMap fun i => (List.range 3).flatMap fun j => (List.range 3).map fun k =>
    mul9 (mul9 (pow9 gens[0]! i) (pow9 gens[1]! j)) (pow9 gens[2]! k)

theorem U1_card : U1.length = 27 := by decide +kernel
theorem U1_closed : U1.all (fun x => U1.all fun y => U1.contains (mul9 x y)) = true := by decide +kernel
theorem U1_comm : U1.all (fun x => U1.all fun y => mul9 x y == mul9 y x) = true := by decide +kernel
theorem U1_one : U1.contains one = true ∧ U1.all (fun x => mul9 one x == x) = true := by decide +kernel
theorem U1_inverses : U1.all (fun x => U1.any fun y => mul9 x y == one) = true := by decide +kernel
theorem U1_assoc : U1.all (fun x => U1.all fun y => U1.all fun z =>
    mul9 (mul9 x y) z == mul9 x (mul9 y z)) = true := by decide +kernel

/-- The script's 27-element table is exactly U1 (same elements; table has no repeats). -/
theorem generated_eq_U1 :
    generated.eraseDups.length = 27 ∧ generated.all (U1.contains ·) = true ∧
    U1.all (generated.contains ·) = true := by decide +kernel

/-- U1/U4 has exponent 3: every element cubes to 1, so it is an F_3-vector space, of dimension
    log_3 27 = 3. -/
theorem U1_exponent_three : U1.all (fun x => pow9 x 3 == one) = true := by decide +kernel

/-- Norm is multiplicative on U1. -/
theorem norm_mul : U1.all (fun x => U1.all fun y => norm9 (mul9 x y) == (norm9 x * norm9 y) % 9) = true := by
  decide +kernel

/-- Norm image on U1 is exactly {1,4,7} (size 3 = 3^1) ... -/
theorem norm_image : (U1.map norm9).eraseDups.length = 3 ∧ U1.all (fun x => [1, 4, 7].contains (norm9 x)) = true := by
  decide +kernel

/-- ... and its kernel has 9 = 3^2 elements; 27 = 9 * 3 (rank-nullity over F_3: 3 = 2 + 1). -/
theorem norm_kernel_card : (U1.filter fun x => norm9 x == 1).length = 9 := by decide +kernel

end E5Unit3

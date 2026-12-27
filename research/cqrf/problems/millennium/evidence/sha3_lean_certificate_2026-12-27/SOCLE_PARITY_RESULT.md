# Socle lemma and alternating-form parity in Lean (2026-12-27)

BSD stays OPEN. These are pure-algebra lemmas about abelian groups and finite-dimensional vector spaces. Nothing here is about elliptic curves. The bridge "Sha(E)[3] = 0 implies Sha(E)[3^inf] = 0" for the torsion group Sha(E) is NOT formalized; only the group-theoretic fact it relies on (Lemma A2) is. Lean proves nothing about Sha of any curve.

File: `lean_mathlib/E5SocleParity.lean` (namespace `E5SocleParity`), added to the roots in `lean_mathlib/lakefile.toml` (existing roots kept; no existing .lean file edited). Lemma A needs `AddCommGroup`/Cauchy from Mathlib, so there is no core-Lean (`lean/`) file; `lean/` was not touched. Mathlib has `LinearMap.IsAlt` but no even-rank theorem for alternating forms (searched), so Lemma B is proved from scratch (induction on dimension, splitting off a hyperbolic plane).

## Statements in plain words
Lemma A (socle):
- `pow_smul_eq_zero_of_socle_trivial`: any abelian group G, any p: if p*g=0 implies g=0, then p^n*g=0 implies g=0.
- `primary_group_trivial_of_socle_trivial` (A2): if every element of G is killed by some power of p and G[p]=0, then G is trivial (possibly infinite G).
- `not_dvd_card_of_no_order_p` (A3): finite abelian G, p prime, G[p]=0 implies p does not divide |G| (Cauchy, `exists_prime_addOrderOf_dvd_card`).
- `finite_socle_trivial_primary_part_trivial` (A4): same hypotheses imply gcd(p,|G|)=1 and p^n*g=0 implies g=0.
Lemma B (parity), F a field, V finite-dimensional, B: V x V -> F bilinear with B(x,x)=0:
- `alt_rank_even`: the rank of B (finrank of its range in Dual V) is even.
- `alt_nondeg_finrank_even`: if ker B = 0 then dim V is even.
- `alt_eq_zero_of_basis_pair`: with a basis b of 2 elements, B(b0,b1)=0 implies B=0.
- `alt_nondeg_basis_pair_ne_zero`: nondegenerate alternating B on a 2-dimensional space has B(b0,b1) != 0 for every basis.
- `zmod_alt_nondeg_finrank_even`: over ZMod p (p prime), finite V, nondegenerate alternating B implies finrank even.
- `zmod3_sq_alt_nondeg_ne_zero`: on (ZMod 3)^2, nondegenerate alternating B is nonzero on the standard basis pair; so B=0 is degenerate.

## Build
`lake build` in `lean_mathlib/`: "Build completed successfully (18256 jobs)", log `socle_parity_build.log`. No sorry (grep: none). Only linter warnings (unused simp arg, module-system notice). `lean/` was not rebuilt (untouched).

## Axioms (`socle_parity_axioms.log`, from `lean_mathlib/E5SocleParityAxiomsCheck.lean`)
A1, A2: propext only. A3, A4, all of Lemma B: propext, Classical.choice, Quot.sound (standard). No sorryAx, no Lean.ofReduceBool.

## Disk
Free space was 5.1 GiB at start, 3.9 GiB before build, dipped to 2.9 GiB right after the build (other processes also write; briefly below the 3 GiB line, then back to 3.9 GiB). New files are a few KiB; the build wrote only the E5SocleParity oleans.

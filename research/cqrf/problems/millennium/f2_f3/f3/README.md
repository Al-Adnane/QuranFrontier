# F3 module — Scoped Lean 4 formalization

Status: scoped arithmetic certificate kernel-checked; full formalization open;
BSD remains OPEN.

Contract:
- Target curve E5: y^2 - 7xy + 7y = x^3, N=1862.
- Formalize exactness of the 3-isogeny Selmer sequence
  0 -> E'(Q)/phi(E(Q)) -> Sel_phi(E) -> Sha(E)[phi] -> 0
  in a future Mathlib Galois-cohomology setting.
- Kernel-check a ternary plane cubic torsor certificate
  C_d: a X^3 + b Y^3 + c Z^3 + d X Y Z = 0 in P^2
  and combine to a formal Sha(E5)[phi] conclusion.

Current state:
- A bare Lean 4 core file proves only the finite arithmetic squeeze and certificate
  counts (no Mathlib, no `sorry`, no axioms of our own): E5 Selmer dimensions 2+1=2+1,
  local dimension-sum bools, family totals, and rank-2 counts.
- It does NOT formalize elliptic curves, Galois cohomology, Selmer groups, the descent
  exact sequences, or a ternary-cubic torsor.

Next work:
1. Add explicit finite-dimensional F3 linear algebra of exact sequences.
2. Connect to Mathlib Galois cohomology once the required API is available.
3. Formalize the ternary cubic torsor local-solubility certificate for E5.

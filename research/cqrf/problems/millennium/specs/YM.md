# YM — Yang–Mills existence and mass gap

## Statement

A non-trivial quantum Yang–Mills theory exists on ℝ⁴ for compact simple gauge group G, with mass gap Δ > 0.

## Status

`OPEN` — Clay Millennium Prize problem. Nothing in this repository upgrades it.

## Status basis

Clay lists it unsolved.

## Formalisation

`formalStatement: null`. The statement requires functional analysis on infinite-dimensional
gauge orbits and the Jaffe–Witten axioms (Wightman or Osterwalder–Schrader); no library
here contains these, and a proxy would be the autoformalisation error of arXiv:2610.08144.
No formal statement is entered.

## Domain map

`research/cqrf/problems/mathematical_physics/` — 8 nodes, 8 edges (head `YM`, with `BPST`,
`UHLENBECK`, `DUY`, `MASS_GAP_LATTICE`, `NS_REGULARITY`, `HODGE`, `QUANTUM_GRAVITY`).
The classical/quantum distinction is stated on every edge.

## Probes

`research/cqrf/data/problem_YM.json` — four probes, all classical or lower-dimensional:

| Probe | What it checks |
|---|---|
| `instanton_action` | BPST instanton action = 8π²/g² by radial quadrature (relative error ~1.9×10⁻⁵) |
| `bps_bound` | S ≥ 8π²\|k\| saturated by self-dual connections across scales |
| `uhlenbeck_gauge` | gradient descent reduces ‖d\*A‖ on a 2D U(1) grid |
| `lattice_mass_gap` | exact diagonalisation of the 1+1D transverse-field Ising chain (Δ = 2.003) |

None constructs the quantum theory; the mass gap is a spectral property of an operator
that has not been built.

## Receipts

`research/cqrf/data/problem_YM.json` — digest `b6c6af63d588…`. Check with
`python3.14 -m research.cqrf.problems.mathematical_physics.ym --check`.

## What would count as a solution

- A construction of a non-trivial quantum Yang–Mills theory on ℝ⁴ for a compact simple
  gauge group G satisfying the Jaffe–Witten axioms, together with a proof that its
  Hamiltonian has a spectral gap Δ > 0.

## Open items

- No formal statement (Jaffe–Witten axioms absent from Lean libraries here).
- No proof; all probes are classical or 1+1D and say so.

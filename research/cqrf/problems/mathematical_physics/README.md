# Problem #6 — Yang–Mills existence and mass gap

**Status:** `OPEN` (Clay Millennium Prize).

**Statement:** A non-trivial quantum Yang–Mills theory with compact simple gauge group G
exists on ℝ⁴ and has a mass gap Δ > 0.

**Why there is no formal statement here.** The statement requires functional analysis on
infinite-dimensional gauge orbits and the Jaffe–Witten axioms (Wightman or
Osterwalder–Schrader). No existing Lean library contains these; writing a proxy would be
the autoformalisation error documented in arXiv:2610.08144.

## Classical vs quantum

The prize asks for a **quantum** field theory. Almost everything we can compute is
**classical** (finite-action solutions to the YM equations) or **lower-dimensional**
(1+1D spin models). The classical/quantum gap is acknowledged at every step.

## The map

Eight nodes, eight typed edges. `implies` only where a theorem is named.

```
  BPST ──implies──▶ YM ◀──implies── UHLENBECK
                    │
        ┌───────────┤
        ▼           ▼
    HODGE       NS_REGULARITY
  (shares_methods)  (shares_methods)

  DUY ──implies──▶ YM        DUY ──shares_methods── HODGE
  MASS_GAP_LATTICE ──implies──▶ YM   (conditional on continuum limit)
```

`research/cqrf/problems/mathematical_physics/domain.py` holds the nodes and edges as
data. The quantum/classical distinction is never elided in any edge note.

## What this folder executes

| Probe | Checks | What it establishes |
|---|---|---|
| `instanton_action` | BPST instanton action = 8π²/g² via radial quadrature | Classical finite-action solution exists; not the quantum theory |
| `bps_bound` | S ≥ 8π²\|k\| over a family of scales ρ ∈ [2⁻⁴, 2⁴] | Topological lower bound saturated by self-dual connections |
| `uhlenbeck_gauge` | Gradient descent reduces ‖d\*A‖ on a 2D U(1) grid | Coulomb gauge-fixing concept, not Uhlenbeck's full theorem |
| `lattice_mass_gap` | Exact diagonalisation of the transverse-field Ising chain | 1+1D model has Δ > 0; not 3+1D YM |

Measured: instanton action 78.955 ≈ 8π² (relative error 1.9×10⁻⁵); BPS bound saturated
at all scales; Uhlenbeck gauge reduction factor ~200×; Ising gap 2.003 ≈ 2|h−J| = 2.

**What none of them establishes.** The quantum Yang–Mills theory is not constructed by any
probe here. The mass gap is a spectral property of an operator that has not been built.
Lattice results at finite volume do not survive the continuum limit. Every probe carries
`establishes` and `doesNotEstablish` in its receipt.

## Reproduce

```bash
python3 -m research.cqrf.problems.mathematical_physics.ym --write
python3 -m research.cqrf.problems.mathematical_physics.ym --check
```

## Files

| File | What it is |
|---|---|
| `domain.py` | typed map: 8 nodes, 8 edges with sources; quantum/classical distinction explicit |
| `ym.py` | four probes (instanton, BPS, gauge, lattice), receipt writer, --check |
| `../../../data/problem_YM.json` | the receipt |

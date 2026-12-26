# TOOLING — what research on each Millennium problem needs

Companion to `SPEC.md`: the dossier format says what must be recorded; this file says what
instruments a serious attempt at each problem needs. Tools are instruments, not solutions —
each item maps to an **Open item** in `specs/<ID>.md`, and none of them settles a problem.

## 0. What is installed in this repository today (measured 2026-12-26)

| Family | Present | Absent |
|---|---|---|
| Proof assistant | Lean 4.34.1 (`elan`, `lake`, `leanchecker`), **core only** — `lakefile.lean` has no Mathlib dependency; 11 Lean roots in `research/math/formal/` | Mathlib, Coq/Isabelle, any complexity/PDE/QFT library |
| Python | 3.14 with `numpy 2.4.2`, `scipy 1.17.1`, `sympy 1.14.0`, `mpmath 1.3.0`, `z3`, `networkx 3.6.1`, `pandas 3.0.3`, `torch 2.10.0` | `gmpy2`, `python-flint` (Arb/FLINT), `python-lmfdb` |
| CAS / number theory | — | SageMath, PARI/GP, Magma, Macaulay2, Singular, GAP, FLINT/Arb stand-alone |
| Numerical ODE/PDE | numpy/scipy (spectral possible by hand) | Dedalus, FEniCS, Chebfun, Julia interval/Taylor-model libraries |
| Proof loggers / SAT | a pure-Python DPLL in `pnp.py` | CaDiCaL/Kissat, DRAT/LRAT checkers (`drat-trim`, `cake_lpr`) |
| Data access | arXiv/Clay pages via the ledger's source URLs | LMFDB, Cremona tables, Stacks Project, zbMATH/MathSciNet |

The problem folders' current probes are pure Python or `mpmath` only; that is the right
baseline for bounded checks and the wrong instrument for the research programmes below.

## 1. Shared stack needed for any of the seven

1. **Proof assistant with libraries** — Lean 4 + Mathlib (or Coq/Isabelle for parts).
   The project currently builds core-only by policy; adding Mathlib is a deliberate change
   (it brings classical choice/`propext`, which the existing axiom audit already allows)
   and should be a separate `lean_lib`, keeping the core-only build.
2. **Exact arithmetic** — FLINT/Arb via `python-flint` (rigorous ball arithmetic), PARI/GP
   (number theory), gmpy2. Needed wherever a numerical statement must be proved for an
   interval, not plotted.
3. **Computer algebra** — SageMath (glue for PARI, FLINT, elliptic curves, graphs),
   Macaulay2/Singular (algebraic geometry), GAP (groups, low-dimensional topology),
   Magma (proprietary; the strongest for elliptic-curve descent and algebraic geometry).
4. **Literature and data** — arXiv API, ECCC, LMFDB, Cremona `ecdata`, Stacks Project,
   SATLIB/SAT Competition, Clay problem pages, zbMATH/MathSciNet (subscription). Sources
   already cited by the ledger stay the reference; these are the lookup instruments.
5. **Evidence workflow** — already in the repo: per-probe `establishes` / `doesNotEstablish`,
   sha256 receipts with `--check`, pinned toolchain, `leanchecker --fresh`, axiom audit.
   Every new tool should enter the receipt (name + version) so a result can be replayed.

## 2. Per problem

| Problem | Computation / data tools | Formal tools | What is missing here first |
|---|---|---|---|
| **PNP** | SAT solver (CaDiCaL, Kissat) + proof logger + DRAT/LRAT checker (`drat-trim`, `cake_lpr`) for proof-complexity experiments; QBF solvers; SATLIB benchmarks; ECCC / arXiv cs.CC | A formal machine model: Turing machines or circuits, classes P/NP, polynomial reductions, oracles. **No standard Lean complexity library** — would be built or adapted on Mathlib computability (or Isabelle/HOL) | One solver + one proof checker; then the machine-model library for `formalStatement` |
| **HODGE** | Macaulay2 + Singular (intersection theory, Schubert calculus, cycle class maps), SageMath, Magma (proprietary), PARI/GP; exact linear algebra over ℚ (FLINT); Hodge-diamond computation for concrete varieties; LMFDB varieties, Stacks Project | Mathlib algebraic geometry (schemes, sheaves) is partial; Hodge theory, Hodge structures, cycle classes are absent. Project-scale formalisation | A domain folder and typed map first; then Macaulay2/Singular and a concrete small-variety computation |
| **RH** | `mpmath` (present) for zeros; **rigorous** zero verification needs Arb/FLINT (`python-flint`), PARI/GP, Sage, lcalc; Turing-method zero counting; LMFDB zero tables; Alpöge replay toolchain for the `CLAIMED_UNVERIFIED` announcement | Lean + Mathlib complex analysis (`riemannZeta` lives there); formalising RH itself is project-scale. The immediate formal task is replay/verify the announced proof: source build, `leanchecker --fresh`, axiom audit | `python-flint` for interval zero checks; clone and audit the replay repository |
| **BSD** | SageMath (`E.rank()`, `E.analytic_rank()`, descent), PARI/GP (`ellrank`, `ellanalyticrank`), Magma (descent, BSD invariants, Sha), Cremona `ecdata`, LMFDB; modular-symbol and Dokchitser L-function algorithms | Mathlib has elliptic curves and arithmetic geometry fragments; L-functions, Mordell–Weil rank, Sha, regulators are not formalised | Sage or PARI/GP + Cremona/LMFDB access; then extend `bsd.py` beyond small curves |
| **YM** | Lattice gauge theory codes (Chroma, Grid, MILC, openQCD; GPU: QUDA) — only lattice approximations, no continuum limit; low-dimensional spectral toy models with numpy/scipy (present); rigorous functional analysis is pen-and-paper | Mathlib has measure theory, Hilbert spaces, distributions in part; Wightman/Osterwalder–Schrader axioms, gauge orbits and quantum fields are absent — a large library would be needed | Formal library of QFT axioms; lattice stack only if a lattice programme is chosen (and a GPU cluster) |
| **NS** | Spectral PDE solvers (Dedalus, Tarang, FEniCS, OpenFOAM), **validated numerics** — Arb/python-flint, CAPD, Julia `IntervalArithmetic.jl` + `TaylorModels.jl`, MPFR — for blow-up candidates with rigorous bounds; high-resolution initial-data families; arXiv math.AP / math.NA | Mathlib analysis covers ODE/basic PDE little; a formal statement needs Sobolev spaces, weak solutions, a 3D Navier–Stokes model — project-scale | A domain folder; a validated-numerics stack (Julia or Arb) before any serious probe beyond toy flows |
| **POINCARE** | Resolved. Only for checking/examples: Regina (3-manifold software), SnapPy, GAP (3-manifold groups), Regina/SnapPy censuses | Formalising geometrisation/Ricci flow is far beyond current libraries; not a target | Nothing for research; a formal statement would need 3-manifold topology in Lean, which does not exist |

## 3. Suggested order of acquisition (cheapest first)

1. `pip install gmpy2 python-flint` — exact integers and Arb ball arithmetic; unlocks
   rigorous checks for RH/NS/BSD with no new language.
2. `brew install pari-gp` then SageMath (or the Sage `.dmg`/conda) — number theory,
   elliptic curves, L-functions; covers BSD and most of RH's computational side.
3. DRAT/LRAT checkers (`drat-trim`, `cake_lpr`) + a SAT competition binary — unlocks the
   proof-complexity programme for PNP.
4. Mathlib as a second `lean_lib` (`require mathlib`, `lake exe cache get`) — unlocks
   formal statements for RH (ℂ, ζ), HODGE/YM (measure theory, algebraic geometry).
   Keep the core-only `CQRFMath` build untouched; watch the axiom audit.
5. Macaulay2/Singular (brew) and GAP — HODGE and POINCARE-side examples; Magma only if a
   licence exists.
6. Julia interval/Taylor-model packages, or Dedalus/FEniCS — NS validated numerics.
7. Lattice gauge codes (Grid/Chroma) + GPU compute — only if a YM lattice programme is
   chosen; it will not settle the continuum problem.

## 4. Explicit non-tools

- A SAT solver does not decide P vs NP; it finds proofs/assignments on instances.
- Lattice QCD does not construct a 4D continuum Yang–Mills theory with a mass gap.
- Numerical PDE simulations do not prove smoothness or blow-up without validated bounds.
- A zero computation up to `T` does not prove RH; it is a finite check.
- None of the software above proves a Millennium statement; the dossiers' `Open items`
  stay open until a mathematical proof (and its verification receipt) exists.

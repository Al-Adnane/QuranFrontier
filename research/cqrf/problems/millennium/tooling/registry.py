"""Per-problem tool inventory — maps Millennium problem ids to available instruments
and their declared scope.  Honest about what each instrument can and cannot do."""
from __future__ import annotations

from research.cqrf.problems.millennium.tooling.arb_int import (
    exact_int,
    ball_from_frac,
)
from research.cqrf.problems.millennium.tooling.spectral import (
    spectral_yang_mills_2d,
    spectral_navier_stokes_linearized,
)

TOOLING = {
    # P vs NP: no SAT solver installed; framework only references existing probes
    "PNP": {
        "tool": None,
        "scope": (
            "no SAT solver installed (CaDiCaL/Kissat); framework has 6 PNP probes "
            "(DPLL, Cook-Levin, GI certificates, Shor reduction, proof-strategy dispute, "
            "ARS confluence) but these check finite machinery, not the open statement."
        ),
    },
    # Hodge conjecture: no cycle-class or intersection-theory tool installed
    "HODGE": {
        "tool": None,
        "scope": (
            "no Macaulay2/Singular/PARI/GP installed; framework has no probes "
            "and no domain folder.  spec records `HODGE` as `OPEN` with no "
            "domain folder and no probes — named gap, not hidden."
        ),
    },
    # Riemann Hypothesis: exact arithmetic + Arb ball arithmetic available
    "RH": {
        "tool": "arb_int",
        "scope": (
            "python-flint / gmpy2 give exact integers and Arb ball arithmetic for "
            "zero verification.  provides: (a) `ball_from_frac(num,den,eps)` — "
            "create an [m-r, m+r] ball around a rational; (b) `exact_int(n)` — "
            "gmpy2.mpz.  does NOT compute ζ(1/2+it) zeros — that would require "
            "lcalc, PARI/GP, or rigorous mpmath zero-counting; these are Open items."
        ),
    },
    # BSD: exact arithmetic available; Sage/PARI absent for rank/L-function
    "BSD": {
        "tool": "arb_int",
        "scope": (
            "arb_int gives exact integers (gmpy2) and Arb balls for rational "
            "L-function error checks on small elliptic curves.  does NOT compute "
            "ranks or analytic ranks (needs SageMath: `rank()`, `analytic_rank()`, or "
            "PARI/GP: `ellrank()`, `ellanalyticrank()`).  Open items require those."
        ),
    },
    # Yang-Mills: low-dimensional spectral models via numpy/scipy
    "YM": {
        "tool": "spectral",
        "scope": (
            "spectral provides low-dimensional Yang-Mills spectral models via numpy/scipy "
            "(2D lattice Hamiltonian eigenvalue estimation).  does NOT construct a "
            "continuum limit or prove a mass gap — the mass gap is a continuum property; "
            "the spec records YM as `OPEN` with probes that admit only finite-lattice data."
        ),
    },
    # Navier-Stokes: exact ball arithmetic for validated energy bounds;
    # spectral low-dim PDE probes available
    "NS": {
        "tool": "arb_int",
        "scope": (
            "arb_int (gmpy2 + python-flint arb) gives exact integer and ball arithmetic "
            "for validated energy-norm bounds on finite Fourier/truncated spectral "
            "approximations.  does NOT prove 3D smoothness or blow-up — validated "
            "numerics need Dedalus/Tarang/FEniCES + Arb/`python-flint` interval "
            "packages; the spec records NS as `ACTIVE_AT_CLAY` with no domain folder."
        ),
    },
    # Poincaré conjecture: resolved; no research tool needed
    "POINCARE": {
        "tool": None,
        "scope": (
            "resolved case; ledger has `RESOLVED_LITERATURE` status and a separate "
            "`SMOOTH_POINCARE4` OPEN row.  no probes or domain folder."
        ),
    },
}
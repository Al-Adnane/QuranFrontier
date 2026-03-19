#!/usr/bin/env python3
"""AlArafBarrierPde: Steady-state diffusion PDE for the Al-Araf barrier.

Al-Araf (7:46-49) describes a barrier (hijab) and heights between Jannah
and Jahannam, with people on the heights (al-araf) who can see both sides.
This is modelled as the 1D Poisson equation (steady-state diffusion with
source), solved with finite differences under Dirichlet boundary conditions.
"""
from typing import Any, Dict, List, Optional


class AlArafBarrierPde:
    """Steady-state diffusion PDE model for the Al-Araf barrier.

    Islamic source: Quran 7:46-49, al-Araf — barrier/heights between Jannah
    and Jahannam.
    """

    model_id = "QSM-307"
    islamic_source = "Quran 7:46-49, al-Araf — barrier/heights between Jannah and Jahannam"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Araf Barrier PDE"
        self.framework = "Steady-state diffusion PDE, Dirichlet boundary conditions"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "1D Poisson equation: -u''(x) = f(x) on [0,1]",
            "Dirichlet BCs: u(0) = a (Jannah side), u(1) = b (Jahannam side)",
            "Finite difference discretisation: -u_{i-1} + 2u_i - u_{i+1} = h^2*f",
            "Tridiagonal system: A*u = b, solved by Thomas algorithm",
            "Barrier strength: integral of |u(x)| dx",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "-u''(x) = f(x),  u(0)=a,  u(1)=b",
            "(-u_{i-1} + 2u_i - u_{i+1}) / h^2 = f_i",
            "barrier_strength = sum(|u_i|) * h",
            "araf_score = tanh(barrier_strength / (1 + |a - b|))",
        ]

    def _solve_tridiagonal(self, a_diag: List[float], b_diag: List[float],
                           c_diag: List[float], rhs: List[float]) -> List[float]:
        """Thomas algorithm for tridiagonal system."""
        n = len(rhs)
        if n == 0:
            return []

        # Forward sweep
        c_star = [0.0] * n
        d_star = [0.0] * n

        c_star[0] = c_diag[0] / b_diag[0]
        d_star[0] = rhs[0] / b_diag[0]

        for i in range(1, n):
            denom = b_diag[i] - a_diag[i] * c_star[i - 1]
            if abs(denom) < 1e-15:
                denom = 1e-15
            c_star[i] = c_diag[i] / denom if i < n - 1 else 0.0
            d_star[i] = (rhs[i] - a_diag[i] * d_star[i - 1]) / denom

        # Back substitution
        x = [0.0] * n
        x[-1] = d_star[-1]
        for i in range(n - 2, -1, -1):
            x[i] = d_star[i] - c_star[i] * x[i + 1]

        return x

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Solve 1D Poisson equation -u''(x) = f on [0,1].

        Parameters
        ----------
        inputs:
            n_points: int   — number of interior grid points (default 10).
            left_bc : float — u(0) Dirichlet BC (default 1.0, Jannah).
            right_bc: float — u(1) Dirichlet BC (default 0.0, Jahannam).
            source  : float — constant source f(x) = source (default 0.0).

        Returns
        -------
        dict with keys:
            solution        : list  — PDE solution at interior + boundary points.
            max_value       : float — maximum of solution.
            barrier_strength: float — integral of |u| over [0,1].
            araf_score      : float — normalised barrier measure [0,1].
        """
        import math

        n_points: int = max(2, int(inputs.get("n_points", 10)))
        left_bc: float = float(inputs.get("left_bc", 1.0))
        right_bc: float = float(inputs.get("right_bc", 0.0))
        source: float = float(inputs.get("source", 0.0))

        # Interior points: n_points - 2 unknowns
        n_interior = n_points - 2
        h = 1.0 / (n_points - 1)

        if n_interior <= 0:
            # Only boundary points
            solution = [left_bc, right_bc]
            barrier_strength = abs(left_bc + right_bc) * 0.5
            araf_score = math.tanh(barrier_strength)
            return {
                "solution": solution,
                "max_value": max(abs(left_bc), abs(right_bc)),
                "barrier_strength": barrier_strength,
                "araf_score": araf_score,
            }

        # Build tridiagonal system
        # -u_{i-1} + 2u_i - u_{i+1} = h^2 * f
        diag_main = [2.0] * n_interior
        diag_lower = [-1.0] * n_interior  # sub-diagonal
        diag_upper = [-1.0] * n_interior  # super-diagonal

        rhs = [source * h * h] * n_interior
        # Apply boundary conditions
        rhs[0] += left_bc
        rhs[-1] += right_bc

        u_interior = self._solve_tridiagonal(diag_lower, diag_main, diag_upper, rhs)

        # Full solution including boundaries
        solution = [left_bc] + u_interior + [right_bc]

        max_value = max(abs(v) for v in solution)
        barrier_strength = sum(abs(v) for v in solution) * h

        araf_score = math.tanh(barrier_strength / (1.0 + abs(left_bc - right_bc) + 1e-9))

        return {
            "solution": solution,
            "max_value": max_value,
            "barrier_strength": barrier_strength,
            "araf_score": araf_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        import math

        checks = []

        r = self.compute({"n_points": 10, "left_bc": 1.0, "right_bc": 0.0, "source": 0.0})

        checks.append({
            "name": "boundary_conditions_satisfied",
            "passed": abs(r["solution"][0] - 1.0) < 1e-9 and abs(r["solution"][-1] - 0.0) < 1e-9,
            "detail": "Dirichlet BCs are enforced at boundaries",
        })
        checks.append({
            "name": "solution_length",
            "passed": len(r["solution"]) == 10,
            "detail": "Solution has correct number of points",
        })
        checks.append({
            "name": "araf_score_range",
            "passed": 0.0 <= r["araf_score"] <= 1.0,
            "detail": "Araf score is in [0,1]",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}

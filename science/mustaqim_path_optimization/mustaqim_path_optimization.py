#!/usr/bin/env python3
"""MustaqimPathOptimization: Sirat al-mustaqim as optimal control trajectory.

Sirat al-mustaqim (the straight path, Quran 1:6) is formalised as the solution
to an optimal control problem: minimise a cost functional J = integral(L(x,u,t)dt)
subject to state dynamics. The Euler-Lagrange equations give the optimal trajectory
as the unique geodesic of moral action.
"""
from typing import Any, Dict, List, Optional
import math


class MustaqimPathOptimization:
    """Optimal control model of sirat al-mustaqim (the straight path).

    Islamic sources: Quran 1:6 (Al-Fatiha:6); 6:153 (Al-An'am:153).
    """

    model_id = "QSM-550"
    islamic_source = "Quran 1:6 (Al-Fatiha:6); 6:153 (Al-An'am:153)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mustaqim Path Optimization"
        self.framework = (
            "Sirat al-mustaqim as optimal control trajectory minimising cost "
            "functional; Euler-Lagrange equations"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Cost functional: J = integral(L(x,u,t) dt)",
            "Euler-Lagrange: dL/dx - d/dt(dL/dx') = 0",
            "Hamiltonian: H(x, p, u) = L(x, u) + p^T * f(x, u)",
            "Pontryagin minimum principle: u* = argmin_u H",
            "Transversality: p(T) = dV/dx|_{T} (boundary conditions)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "J = integral(L(x,u,t) dt); Euler-Lagrange: dL/dx - d/dt(dL/dx') = 0",
            "Optimal state: x*(t) minimises J over admissible trajectories",
            "Deviation cost: L = (1/2)*||x - x_target||^2 + (1/2)*rho*||u||^2",
            "Optimal control: u* = -R^{-1} B^T P x (LQR solution)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute optimal trajectory for a 1D linear-quadratic problem.

        Parameters
        ----------
        inputs:
            x0       : float — initial state (default 1.0).
            x_target : float — target state representing mustaqim (default 0.0).
            rho      : float — control cost weighting (default 1.0).
            dt       : float — time step (default 0.1).
            n_steps  : int   — number of steps (default 10).

        Returns
        -------
        dict with keys:
            final_state     : x after n_steps of optimal control.
            total_cost      : accumulated cost J.
            path_length     : sum of |dx| along trajectory.
            converged       : bool — |x_final - x_target| < 0.1.
            optimal_gain    : LQR gain K.
        """
        x = float(inputs.get("x0", 1.0))
        x_t = float(inputs.get("x_target", 0.0))
        rho = float(inputs.get("rho", 1.0))
        dt = float(inputs.get("dt", 0.1))
        n_steps = int(inputs.get("n_steps", 10))

        if rho <= 0:
            rho = 1.0
        n_steps = max(1, n_steps)

        # LQR optimal gain for 1D system dx/dt = u: K = 1/sqrt(rho)
        K_gain = 1.0 / math.sqrt(rho)

        total_cost = 0.0
        path_length = 0.0

        for _ in range(n_steps):
            error = x - x_t
            u = -K_gain * error  # optimal control
            cost_step = 0.5 * error ** 2 + 0.5 * rho * u ** 2
            total_cost += cost_step * dt
            x_new = x + dt * u
            path_length += abs(x_new - x)
            x = x_new

        converged = abs(x - x_t) < 0.1

        return {
            "final_state": x,
            "total_cost": total_cost,
            "path_length": path_length,
            "converged": converged,
            "optimal_gain": K_gain,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_converge = self.compute({"x0": 1.0, "x_target": 0.0, "rho": 1.0, "dt": 0.1, "n_steps": 50})
        r_zero = self.compute({"x0": 0.0, "x_target": 0.0, "rho": 1.0})

        checks.append({
            "name": "converges_to_target",
            "passed": r_converge["converged"],
            "detail": "Optimal control drives state to target",
        })
        checks.append({
            "name": "zero_cost_at_target",
            "passed": r_zero["total_cost"] < 1e-9,
            "detail": "Starting at target: zero cost",
        })
        checks.append({
            "name": "optimal_gain_positive",
            "passed": r_converge["optimal_gain"] > 0,
            "detail": "LQR gain is positive",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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

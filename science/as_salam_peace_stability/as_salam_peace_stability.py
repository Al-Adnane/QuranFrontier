#!/usr/bin/env python3
"""AsSalamPeaceStability: As-Salam as Lyapunov stability certificate.

As-Salam (السلام) means The Peace, a divine name in Al-Hashr:23. Al-An'am:54
describes Allah prescribing peace upon Himself. This model formalises the peace
state x* as a Lyapunov-stable equilibrium: V(x) > 0 and dV/dt < 0, meaning the
system always returns to the state of salam. The basin of attraction is dar al-salam.
"""
from typing import Any, Dict, List, Optional
import math


class AsSalamPeaceStability:
    """Lyapunov stability model of divine peace (As-Salam).

    Islamic source: Quran Al-Hashr:23; Al-An'am:54
    ('Al-Salam al-Mu'min al-Muhaymin').
    """

    model_id = "QSM-579"
    islamic_source = "Quran Al-Hashr:23; Al-An'am:54 ('Al-Salam al-Mu'min al-Muhaymin')"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "As-Salam Peace Stability"
        self.framework = "Lyapunov stability theory, potential function, basin of attraction"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Lyapunov function: V(x) = (x - x*)^T P (x - x*), P > 0",
            "Stability condition: V(x) > 0 for x != x*, V(x*) = 0",
            "Decay condition: dV/dt = grad(V) * f(x) < 0",
            "Salam equilibrium: x* = 0 (peace state)",
            "Basin of attraction: {x : V(x) < c} = dar al-salam",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "V(x) = ||x - x*||^2  (quadratic Lyapunov function)",
            "dV/dt = 2*(x - x*)^T * dx/dt < 0  (stability)",
            "dx/dt = -k*(x - x*)  (linear return to peace)",
            "x(t) = x* + (x0 - x*)*exp(-k*t)  (exponential convergence)",
            "Basin radius: r_salam = sqrt(c / lambda_min(P))",
        ]

    def _lyapunov_value(self, x: float, x_star: float = 0.0) -> float:
        """Quadratic Lyapunov function V(x) = (x - x*)^2."""
        return (x - x_star) ** 2

    def _lyapunov_derivative(self, x: float, k: float, x_star: float = 0.0) -> float:
        """dV/dt = 2*(x-x*)*(-k*(x-x*)) = -2k*(x-x*)^2."""
        return -2.0 * k * (x - x_star) ** 2

    def _trajectory(self, x0: float, k: float, t: float, x_star: float = 0.0) -> float:
        """x(t) = x* + (x0 - x*)*exp(-k*t)."""
        return x_star + (x0 - x_star) * math.exp(-k * t)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Lyapunov stability metrics for the salam state.

        Parameters
        ----------
        inputs:
            x        : float — current state (default 2.0).
            x_star   : float — equilibrium / peace state (default 0.0).
            k        : float — return-to-peace rate (default 1.0).
            t        : float — time for trajectory (default 1.0).

        Returns
        -------
        dict with keys:
            lyapunov_value     : V(x).
            lyapunov_derivative: dV/dt.
            is_stable          : True if dV/dt < 0 for x != x*.
            x_at_t             : x(t) after time t.
            distance_to_salam  : |x(t) - x*|.
        """
        x: float = float(inputs.get("x", 2.0))
        x_star: float = float(inputs.get("x_star", 0.0))
        k: float = float(inputs.get("k", 1.0))
        t: float = float(inputs.get("t", 1.0))

        if k <= 0:
            k = 1.0

        v = self._lyapunov_value(x, x_star)
        dvdt = self._lyapunov_derivative(x, k, x_star)
        x_t = self._trajectory(x, k, t, x_star)
        dist = abs(x_t - x_star)
        is_stable = (dvdt < 0) or (abs(x - x_star) < 1e-12)

        return {
            "lyapunov_value": v,
            "lyapunov_derivative": dvdt,
            "is_stable": is_stable,
            "x_at_t": x_t,
            "distance_to_salam": dist,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"x": 2.0, "x_star": 0.0, "k": 1.0, "t": 1.0})
        checks.append({
            "name": "lyapunov_positive",
            "passed": r["lyapunov_value"] > 0,
            "detail": "Lyapunov function is positive away from equilibrium",
        })
        checks.append({
            "name": "lyapunov_decays",
            "passed": r["lyapunov_derivative"] < 0,
            "detail": "Lyapunov function decreases over time",
        })
        checks.append({
            "name": "trajectory_converges",
            "passed": r["distance_to_salam"] < abs(2.0 - 0.0),
            "detail": "System moves toward salam state",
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

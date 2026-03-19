#!/usr/bin/env python3
"""AlAkhirTerminalState: Al-Akhir as global attractor — terminal state of all processes.

Al-Akhir (الآخر, The Last) is modelled as a global attractor x_akhir such that
lim_{t -> +inf} x(t) = x_akhir for all initial conditions. This is the Omega-limit
set containing only the terminal point — every trajectory in the universe converges
to the divine endpoint.
"""
from typing import Any, Dict, List, Optional
import math


class AlAkhirTerminalState:
    """Global attractor model grounded in Al-Akhir (The Last).

    Islamic source: Quran Al-Hadid:3 — He is Al-Awwal and Al-Akhir. Al-Akhir is
    formalised as a global attractor: lim_{t->+inf} x(t) = x_akhir; the Omega-limit
    set of all trajectories = {x_akhir}.
    """

    model_id = "QSM-600"
    islamic_source = "Quran Al-Hadid:3 (Al-Akhir — The Last, terminal attractor)"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Akhir Terminal State"
        self.framework = "Global attractor, Omega-limit set, asymptotic convergence to divine endpoint"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Global attractor: lim_{t->+inf} x(t) = x_akhir for all x(0)",
            "Omega-limit set: omega(x0) = {x_akhir} (singleton)",
            "Lyapunov function: V(x) >= 0; V(x) = 0 iff x = x_akhir; dV/dt < 0",
            "Exponential convergence: |x(t) - x_akhir| <= C * exp(-lambda * t)",
            "All paths lead to Al-Akhir — the eschatological endpoint",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dx/dt = -lambda * (x - x_akhir)  (linear attractor)",
            "x(t) = x_akhir + (x_0 - x_akhir) * exp(-lambda * t)",
            "distance_to_akhir(t) = |x(t) - x_akhir|",
            "convergence_time = -log(epsilon) / lambda  (to reach epsilon-neighbourhood)",
            "omega_limit_set = {x_akhir}",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Evolve toward terminal attractor and measure convergence.

        Parameters
        ----------
        inputs:
            x_0      : float — initial state (default 10.0).
            x_akhir  : float — terminal attractor state (default 0.0).
            lam      : float — convergence rate lambda > 0 (default 1.0).
            t        : float — time (default 5.0).

        Returns
        -------
        dict with keys:
            x_t              : state at time t.
            x_akhir          : terminal state.
            distance_to_akhir: |x_t - x_akhir|.
            convergence_frac : 1 - distance_to_akhir / |x_0 - x_akhir|.
            has_converged    : bool, distance < 0.01 * |x_0 - x_akhir|.
        """
        x_0 = float(inputs.get("x_0", 10.0))
        x_akhir = float(inputs.get("x_akhir", 0.0))
        lam = float(inputs.get("lam", 1.0))
        t = float(inputs.get("t", 5.0))

        if lam <= 0:
            lam = 1e-10

        x_t = x_akhir + (x_0 - x_akhir) * math.exp(-lam * t)
        distance = abs(x_t - x_akhir)
        initial_dist = abs(x_0 - x_akhir)

        convergence_frac = 1.0 - distance / initial_dist if initial_dist > 0 else 1.0
        has_converged = distance < 0.01 * max(initial_dist, 1e-10)

        return {
            "x_t": x_t,
            "x_akhir": x_akhir,
            "distance_to_akhir": distance,
            "convergence_frac": convergence_frac,
            "has_converged": has_converged,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"x_0": 10.0, "x_akhir": 0.0, "lam": 1.0, "t": 100.0})
        checks.append({
            "name": "convergence_at_large_t",
            "passed": r["has_converged"] is True,
            "detail": "System converges to x_akhir at large t",
        })

        r2 = self.compute({"x_0": 10.0, "x_akhir": 0.0, "lam": 1.0, "t": 0.0})
        checks.append({
            "name": "initial_condition_at_t0",
            "passed": abs(r2["x_t"] - 10.0) < 1e-10,
            "detail": "x(0) = x_0",
        })

        r3 = self.compute({"x_0": 10.0, "x_akhir": 0.0, "lam": 1.0, "t": 1.0})
        r4 = self.compute({"x_0": 10.0, "x_akhir": 0.0, "lam": 1.0, "t": 2.0})
        checks.append({
            "name": "distance_decreases",
            "passed": r4["distance_to_akhir"] < r3["distance_to_akhir"],
            "detail": "Distance to x_akhir decreases over time",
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

#!/usr/bin/env python3
"""TawbahRepentanceAttractor: Repentance as dynamical attractor basin.

Tawbah (توبة) is modelled as a gradient descent in a potential well
V(x) = (x - x_tawbah)^2 / 2. After a perturbation, the state returns to
the equilibrium x_tawbah exponentially fast. The basin of attraction radius R
determines how far a soul can stray while still returning — mirroring
Az-Zumar:53's promise that Allah forgives all sins.
"""
from typing import Any, Dict, List, Optional
import math


class TawbahRepentanceAttractor:
    """Attractor-basin model of repentance dynamics.

    Islamic source: Quran At-Tawbah:104 (Allah accepts tawbah);
    Az-Zumar:53 (do not despair of Allah's mercy).
    """

    model_id = "QSM-552"
    islamic_source = "Quran At-Tawbah:104; Az-Zumar:53"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tawbah Repentance Attractor"
        self.framework = (
            "Gradient descent in quadratic potential; "
            "basin of attraction; Lyapunov stability; exponential return"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Potential: V(x) = (x - x_tawbah)^2 / 2",
            "Gradient flow: dx/dt = -dV/dx = -(x - x_tawbah)",
            "Solution: x(t) = x_tawbah + (x0 - x_tawbah)*exp(-t)",
            "Basin radius: R = max displacement before divergence",
            "Return time: tau = 1 / damping_coefficient",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dx/dt = -grad(V(x))",
            "V(x) = (x - x_tawbah)^2 / 2",
            "x(t) = x_tawbah + delta_x0 * exp(-lambda * t)",
            "basin radius R: V(R) = V_max",
            "convergence rate lambda: larger lambda = faster tawbah",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate return to tawbah equilibrium from perturbed state.

        Parameters
        ----------
        inputs:
            x0         : float — initial perturbed state (default 1.0).
            x_tawbah   : float — equilibrium (default 0.0).
            lam        : float — convergence rate lambda (default 1.0).
            t          : float — time elapsed (default 3.0).
            basin_radius: float — maximum tolerated deviation (default 5.0).

        Returns
        -------
        dict with keys:
            x_t              : state at time t.
            distance_from_eq : |x(t) - x_tawbah|.
            potential_initial: V(x0).
            potential_final  : V(x(t)).
            in_basin         : bool — initial state within basin radius.
            convergence_rate : lambda.
        """
        x0 = float(inputs.get("x0", 1.0))
        x_tawbah = float(inputs.get("x_tawbah", 0.0))
        lam = float(inputs.get("lam", 1.0))
        if lam <= 0:
            lam = 1.0
        t = float(inputs.get("t", 3.0))
        basin_radius = float(inputs.get("basin_radius", 5.0))

        delta_x0 = x0 - x_tawbah
        x_t = x_tawbah + delta_x0 * math.exp(-lam * t)

        V = lambda x: 0.5 * (x - x_tawbah) ** 2
        potential_initial = V(x0)
        potential_final = V(x_t)
        in_basin = abs(delta_x0) <= basin_radius

        return {
            "x_t": x_t,
            "distance_from_eq": abs(x_t - x_tawbah),
            "potential_initial": potential_initial,
            "potential_final": potential_final,
            "in_basin": in_basin,
            "convergence_rate": lam,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"x0": 2.0, "x_tawbah": 0.0, "lam": 1.0, "t": 5.0})
        checks.append({
            "name": "convergence_to_equilibrium",
            "passed": r["distance_from_eq"] < 0.1,
            "detail": "State returns close to equilibrium after t=5",
        })
        checks.append({
            "name": "potential_decreases",
            "passed": r["potential_final"] < r["potential_initial"],
            "detail": "Potential energy decreases along trajectory",
        })
        checks.append({
            "name": "in_basin_flag",
            "passed": r["in_basin"] is True,
            "detail": "Initial state within default basin radius",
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

#!/usr/bin/env python3
"""NasPopulationDynamics: Nas as logistic population with guidance term.

Nas (الناس) — mankind / people — is modelled as a population undergoing
logistic growth dN/dt = r*N*(1 - N/K) + hidayah_rate, where hidayah (divine
guidance) acts as a positive inflow. The equilibrium shifts to N* = K + delta.
"""
from typing import Any, Dict, List, Optional
import math


class NasPopulationDynamics:
    """Logistic population model with guidance term, grounded in Nas.

    Islamic source: Al-Baqarah 2:213; An-Nas 114:1
    ('Mankind was one community; Allah sent prophets as bringers of good
    tidings and warners.')
    """

    model_id = "QSM-617"
    islamic_source = "Quran 2:213 (Al-Baqarah); 114:1 (An-Nas)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nas Population Dynamics"
        self.framework = (
            "Logistic growth with guidance: dN/dt = r*N*(1-N/K) + hidayah_rate; "
            "carrying capacity K; equilibrium N* > K with hidayah"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Logistic ODE: dN/dt = r*N*(1 - N/K)",
            "Guided logistic: dN/dt = r*N*(1 - N/K) + h  [h = hidayah_rate]",
            "Carrying capacity: K (environmental limit)",
            "Equilibrium: N* ≈ K + h*K/(r) for small h/r",
            "Verhulst solution: N(t) = K*N0*e^{rt} / (K + N0*(e^{rt}-1))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dN/dt = r * N * (1 - N/K) + hidayah_rate",
            "N_{n+1} = N_n + dt * (r * N_n * (1 - N_n/K) + h)",
            "Equilibrium: N* where dN/dt = 0",
            "Growth rate: r = intrinsic growth parameter",
            "Saturation: N(t) -> N* as t -> infinity",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate population dynamics with logistic growth and guidance.

        Parameters
        ----------
        inputs:
            N0            : float — initial population (default 100).
            K             : float — carrying capacity (default 1000).
            r             : float — growth rate (default 0.1).
            hidayah_rate  : float — guidance inflow (default 5.0).
            dt            : float — time step (default 0.5).
            steps         : int   — number of iterations (default 100).

        Returns
        -------
        dict with keys:
            final_population : N after simulation.
            carrying_capacity: K.
            growth_rate      : r.
            hidayah_rate     : h.
            exceeds_K        : bool, N_final > K.
            trajectory_end   : final 5 values for trend inspection.
        """
        N = float(inputs.get("N0", 100.0))
        K = float(inputs.get("K", 1000.0))
        r = float(inputs.get("r", 0.1))
        h = float(inputs.get("hidayah_rate", 5.0))
        dt = float(inputs.get("dt", 0.5))
        steps = int(inputs.get("steps", 100))

        if K <= 0:
            K = 1000.0
        if dt <= 0:
            dt = 0.5

        trajectory = []
        for _ in range(steps):
            dN = r * N * (1.0 - N / K) + h
            N = N + dt * dN
            N = max(0.0, N)
            trajectory.append(N)

        return {
            "final_population": N,
            "carrying_capacity": K,
            "growth_rate": r,
            "hidayah_rate": h,
            "exceeds_K": N > K,
            "trajectory_end": trajectory[-5:] if len(trajectory) >= 5 else trajectory,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # With hidayah > 0, equilibrium should exceed K
        r1 = self.compute({"N0": 100.0, "K": 1000.0, "r": 0.2, "hidayah_rate": 10.0,
                            "dt": 0.5, "steps": 300})
        checks.append({
            "name": "hidayah_pushes_above_K",
            "passed": r1["exceeds_K"],
            "detail": "Positive hidayah rate lifts equilibrium above K",
        })

        # Without hidayah, population should approach K
        r2 = self.compute({"N0": 100.0, "K": 500.0, "r": 0.3, "hidayah_rate": 0.0,
                            "dt": 0.5, "steps": 300})
        checks.append({
            "name": "no_hidayah_approaches_K",
            "passed": abs(r2["final_population"] - 500.0) < 20.0,
            "detail": "Without hidayah, N converges near K",
        })

        checks.append({
            "name": "population_nonneg",
            "passed": r1["final_population"] >= 0.0,
            "detail": "Population remains non-negative",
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

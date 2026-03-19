#!/usr/bin/env python3
"""SalihCamelSign: Salih's camel as population dynamics with hunting quota.

Salih (صالح) — prophet mentioned in Al-A'raf:73 and Hud:64. His camel (naqa)
as a divine sign is modelled via logistic population dynamics: maximum
sustainable yield and extinction threshold from overhunting.
"""
from typing import Any, Dict, List, Optional
import math


class SalihCamelSign:
    """Logistic population dynamics model with sustainable yield analysis.

    Islamic source: Al-A'raf:73; Hud:64.
    Framework: Logistic growth, maximum sustainable yield, extinction threshold.
    """

    model_id = "QSM-653"
    islamic_source = "Quran Al-A'raf:73; Hud:64"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Salih Camel Sign"
        self.framework = "Logistic growth, maximum sustainable yield, population extinction"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Logistic growth: dN/dt = r*N*(1 - N/K)",
            "MSY: H_max = r*K/4 at N = K/2",
            "Extinction: H > r*K/4 leads to collapse",
            "Equilibrium: N* = K*(1 - H/(r*K))",
            "Critical hunt: H_crit = r*K/4",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dN/dt = r*N*(1 - N/K) - H",
            "MSY = r*K/4",
            "N_equilibrium = K/2 * (1 + sqrt(1 - 4*H/(r*K)))",
            "N* = 0 when H > r*K/4",
            "Time to extinction increases near H_crit",
        ]

    def logistic_growth_rate(self, N: float, r: float, K: float) -> float:
        """dN/dt = r*N*(1 - N/K) (individuals/time)."""
        return r * N * (1.0 - N / max(K, 1.0))

    def max_sustainable_yield(self, r: float, K: float) -> float:
        """MSY = r*K/4."""
        return r * K / 4.0

    def equilibrium_population(self, r: float, K: float, H: float) -> float:
        """Equilibrium N* with hunting H. Returns 0 if H > MSY."""
        MSY = self.max_sustainable_yield(r, K)
        if H > MSY:
            return 0.0
        discriminant = 1.0 - 4.0 * H / (r * K)
        return K / 2.0 * (1.0 + math.sqrt(max(discriminant, 0.0)))

    def will_go_extinct(self, r: float, K: float, H: float) -> bool:
        """True if hunting rate exceeds MSY."""
        return H > self.max_sustainable_yield(r, K)

    def simulate_population(self, N0: float, r: float, K: float, H: float,
                             steps: int = 100, dt: float = 0.1) -> List[float]:
        """Simulate logistic growth with constant harvest H."""
        N = N0
        trajectory = [N]
        for _ in range(steps):
            dN = self.logistic_growth_rate(N, r, K) - H
            N = max(N + dN * dt, 0.0)
            trajectory.append(N)
        return trajectory

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute population dynamics parameters.

        Parameters
        ----------
        inputs:
            r       : float — intrinsic growth rate (default 0.5)
            K       : float — carrying capacity (default 100)
            H       : float — hunting rate (default 5.0)
            N0      : float — initial population (default 50)

        Returns
        -------
        dict with MSY, equilibrium_N, will_go_extinct, final_population.
        """
        r = float(inputs.get("r", 0.5))
        K = float(inputs.get("K", 100.0))
        H = float(inputs.get("H", 5.0))
        N0 = float(inputs.get("N0", 50.0))

        MSY = self.max_sustainable_yield(r, K)
        N_eq = self.equilibrium_population(r, K, H)
        extinct = self.will_go_extinct(r, K, H)
        traj = self.simulate_population(N0, r, K, H)

        return {
            "MSY": MSY,
            "equilibrium_population": N_eq,
            "will_go_extinct": extinct,
            "final_population": traj[-1],
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # MSY = r*K/4
        MSY = self.max_sustainable_yield(0.5, 100.0)
        checks.append({
            "name": "msy_formula",
            "passed": abs(MSY - 12.5) < 1e-9,
            "detail": "MSY = r*K/4 = 0.5*100/4 = 12.5",
        })

        # Hunting below MSY -> stable
        checks.append({
            "name": "below_msy_stable",
            "passed": not self.will_go_extinct(0.5, 100.0, 10.0),
            "detail": "Hunting below MSY is sustainable",
        })

        # Hunting above MSY -> extinct
        checks.append({
            "name": "above_msy_extinct",
            "passed": self.will_go_extinct(0.5, 100.0, 15.0),
            "detail": "Hunting above MSY leads to extinction",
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

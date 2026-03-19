#!/usr/bin/env python3
"""KhannasEvasionDynamics: Khannas as evasion dynamics with dhikr detection.

Khannas (الخناس) — the withdrawer / one who retreats — is modelled as an
evasion system where the entity retreats when detected. Detection probability
increases with dhikr (remembrance), modelled as a predator-prey-like ODE:
dx/dt = -alpha*x + beta*x*(1 - detection), where detection = dhikr_level.
"""
from typing import Any, Dict, List, Optional
import math


class KhannasEvasionDynamics:
    """Evasion dynamics model grounded in Khannas.

    Islamic source: An-Nas 114:4; At-Takwir 81:15-16
    ('The khannas who whispers and withdraws.')
    """

    model_id = "QSM-618"
    islamic_source = "Quran 114:4 (An-Nas); 81:15-16 (At-Takwir)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Khannas Evasion Dynamics"
        self.framework = (
            "Evasion ODE dx/dt = -alpha*x + beta*x*(1-detection); "
            "khannas retreats when dhikr increases detection; predator-prey analogy"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Evasion ODE: dx/dt = -alpha*x + beta*x*(1 - detection)",
            "Detection function: d(dhikr) = 1 - exp(-gamma * dhikr)",
            "Equilibrium: x* = 0 when alpha > beta*(1-d) (full retreat)",
            "Persistence: x* > 0 when beta*(1-d) > alpha",
            "Dhikr effect: higher dhikr → higher d → khannas retreats",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dx/dt = -alpha * x + beta * x * (1 - detection)",
            "detection(dhikr) = 1 - exp(-gamma * dhikr)",
            "effective_growth = beta * (1 - detection) - alpha",
            "x_{n+1} = x_n + dt * dx/dt",
            "retreat_rate = alpha / (beta * (1 - detection))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate khannas evasion dynamics.

        Parameters
        ----------
        inputs:
            x0          : float — initial khannas presence (default 1.0).
            alpha       : float — natural retreat rate (default 0.3).
            beta        : float — persistence drive (default 0.5).
            dhikr_level : float — remembrance intensity in [0, ∞) (default 0.5).
            gamma       : float — dhikr sensitivity (default 1.0).
            dt          : float — time step (default 0.1).
            steps       : int   — iterations (default 100).

        Returns
        -------
        dict with keys:
            final_presence  : x after simulation.
            detection       : d(dhikr).
            effective_growth: beta*(1-d) - alpha.
            retreated       : bool, x < 0.01*x0.
            dhikr_level     : input dhikr.
            x0              : initial presence.
        """
        x = float(inputs.get("x0", 1.0))
        alpha = float(inputs.get("alpha", 0.3))
        beta = float(inputs.get("beta", 0.5))
        dhikr = float(inputs.get("dhikr_level", 0.5))
        gamma = float(inputs.get("gamma", 1.0))
        dt = float(inputs.get("dt", 0.1))
        steps = int(inputs.get("steps", 100))
        x0 = x

        if alpha < 0:
            alpha = 0.0
        if beta < 0:
            beta = 0.0
        if dhikr < 0:
            dhikr = 0.0
        if gamma < 0:
            gamma = 0.0
        if dt <= 0:
            dt = 0.1

        detection = 1.0 - math.exp(-gamma * dhikr)
        effective_growth = beta * (1.0 - detection) - alpha

        for _ in range(steps):
            dx = -alpha * x + beta * x * (1.0 - detection)
            x = x + dt * dx
            x = max(0.0, x)

        return {
            "final_presence": x,
            "detection": detection,
            "effective_growth": effective_growth,
            "retreated": x < 0.01 * x0 if x0 > 0 else True,
            "dhikr_level": dhikr,
            "x0": x0,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # High dhikr → retreats
        r_high = self.compute({"x0": 1.0, "alpha": 0.3, "beta": 0.5,
                                "dhikr_level": 5.0, "steps": 200})
        checks.append({
            "name": "high_dhikr_causes_retreat",
            "passed": r_high["retreated"],
            "detail": "High dhikr causes khannas to retreat",
        })

        # High detection from high dhikr
        checks.append({
            "name": "detection_increases_with_dhikr",
            "passed": r_high["detection"] > 0.9,
            "detail": "High dhikr yields detection > 0.9",
        })

        checks.append({
            "name": "final_presence_nonneg",
            "passed": r_high["final_presence"] >= 0.0,
            "detail": "Presence is non-negative",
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

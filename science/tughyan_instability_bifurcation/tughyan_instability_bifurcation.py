#!/usr/bin/env python3
"""TughyanInstabilityBifurcation: Tughyan as unstable bifurcation past carrying capacity.

Tughyan (transgression/arrogance) from Quran 96:6-7 is modelled via logistic
dynamics and bifurcation theory. When wealth/power x exceeds carrying capacity K,
the system undergoes pitchfork bifurcation at r=0 — stable equilibrium becomes
unstable, representing the destabilising arrogance of tughyan.
"""
from typing import Any, Dict, List, Optional
import math


class TughyanInstabilityBifurcation:
    """Bifurcation model of tughyan (transgression/arrogance).

    Islamic sources: Quran 2:15 (Al-Baqarah:15); 96:6-7 (Al-Alaq:6-7).
    """

    model_id = "QSM-549"
    islamic_source = "Quran 2:15 (Al-Baqarah:15); 96:6-7 (Al-Alaq:6-7)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tughyan Instability Bifurcation"
        self.framework = (
            "Tughyan (transgression/arrogance) as unstable bifurcation past "
            "carrying capacity; pitchfork bifurcation at r=0"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Logistic equation: dx/dt = r*x*(1 - x/K)",
            "Pitchfork bifurcation: dx/dt = r*x - x^3 (normal form)",
            "Fixed points: x* = 0 (unstable) and x* = +/-sqrt(r) for r > 0",
            "Stability: d/dx(f(x*)): negative => stable, positive => unstable",
            "Tughyan regime: x >> K => dx/dt < 0 (crash/punishment)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dx/dt = rx(1-x/K); tughyan when x >> K; pitchfork bifurcation at r=0",
            "Bifurcation parameter: r = growth rate; K = carrying capacity",
            "Excess: epsilon = (x - K) / K; tughyan when epsilon > threshold",
            "Stability eigenvalue: lambda = r*(1 - 2*x/K)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute logistic dynamics and tughyan excess.

        Parameters
        ----------
        inputs:
            x : float — current state/wealth (default 1.5).
            r : float — growth rate (default 1.0).
            K : float — carrying capacity (default 1.0).
            dt: float — time step (default 0.1).

        Returns
        -------
        dict with keys:
            dxdt         : rate of change dx/dt.
            x_next       : x after one Euler step.
            excess_ratio : (x - K) / K (negative if below K).
            is_tughyan   : bool — x > 1.5*K (50% overshoot).
            stability    : 'stable' or 'unstable'.
        """
        x = float(inputs.get("x", 1.5))
        r = float(inputs.get("r", 1.0))
        K = float(inputs.get("K", 1.0))
        dt = float(inputs.get("dt", 0.1))

        if K <= 0:
            K = 1.0

        dxdt = r * x * (1.0 - x / K)
        x_next = max(0.0, x + dt * dxdt)
        excess_ratio = (x - K) / K
        is_tughyan = x >= 1.5 * K

        # Stability: eigenvalue at x = lambda = r*(1 - 2x/K)
        lam = r * (1.0 - 2.0 * x / K)
        stability = "stable" if lam < 0 else "unstable"

        return {
            "dxdt": dxdt,
            "x_next": x_next,
            "excess_ratio": excess_ratio,
            "is_tughyan": is_tughyan,
            "stability": stability,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_below = self.compute({"x": 0.5, "r": 1.0, "K": 1.0})
        r_above = self.compute({"x": 2.0, "r": 1.0, "K": 1.0})
        r_tughyan = self.compute({"x": 5.0, "r": 1.0, "K": 1.0})

        checks.append({
            "name": "below_K_grows",
            "passed": r_below["dxdt"] > 0,
            "detail": "x < K: population grows",
        })
        checks.append({
            "name": "above_K_declines",
            "passed": r_above["dxdt"] < 0,
            "detail": "x > K: logistic decline",
        })
        checks.append({
            "name": "tughyan_detected",
            "passed": r_tughyan["is_tughyan"] is True,
            "detail": "x >> K triggers tughyan flag",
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

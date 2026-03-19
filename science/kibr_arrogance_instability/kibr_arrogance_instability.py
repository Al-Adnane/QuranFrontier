#!/usr/bin/env python3
"""KibrArroganceInstability: Arrogance as unstable equilibrium (inverted pendulum).

Kibr (كبر) — arrogance — is modelled as the inverted pendulum: an unstable
equilibrium where any perturbation leads to divergence. Quran 17:37 warns
against walking exultantly on earth; one cannot cleave the earth or match
mountains in height — arrogance is inherently unstable.
"""
import math
from typing import Any, Dict, List, Optional


class KibrArroganceInstability:
    """Inverted pendulum model of arrogance instability.

    Islamic source: Quran 17:37 — 'Walk not on earth exultantly — you cannot
    cleave the earth nor reach the mountains in height.'
    """

    model_id = "QSM-442"
    islamic_source = (
        "Quran 17:37 — 'Walk not on earth exultantly — you cannot cleave the "
        "earth nor reach the mountains in height'"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # Physical constants for inverted pendulum
    G = 9.81   # gravity m/s²
    L = 1.0    # pendulum length m

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Kibr Arrogance Instability"
        self.framework = "Unstable equilibrium, inverted pendulum dynamics"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Inverted pendulum: d²θ/dt² = (g/L)*sin(θ) - b*dθ/dt",
            "Linearised: d²θ/dt² ≈ (g/L)*θ  (unstable for θ ≈ 0)",
            "Eigenvalues: ±√(g/L) — one positive (unstable mode)",
            "Stability: requires |b| > 2√(g/L) for overdamping",
            "Kibr score: κ = 1 - exp(-|θ_max| / π)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "d²θ/dt² = (g/L)*sin(θ) - b*(dθ/dt)  (inverted pendulum)",
            "Linearised eigenvalue: λ = +√(g/L) ≈ +3.13  (unstable)",
            "θ_{t+1} ≈ θ_t + dt*ω_t",
            "ω_{t+1} = ω_t + dt*((g/L)*sin(θ_t) - b*ω_t)",
            "kibr_score = 1 - exp(-|θ_final| / π)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate inverted pendulum (arrogance) dynamics.

        Parameters
        ----------
        inputs:
            initial_angle  : float — initial angle in radians (perturbation)
            damping        : float — damping coefficient b
            n_steps        : int — simulation steps (dt = 0.05 s)

        Returns
        -------
        dict with keys:
            trajectory      : list of float (angles)
            is_unstable     : bool — True if pendulum falls
            divergence_time : float — time step when |θ| > π/2
            kibr_score      : float
        """
        theta0: float = float(inputs.get("initial_angle", 0.1))
        damping: float = float(inputs.get("damping", 0.1))
        n_steps: int = int(inputs.get("n_steps", 50))
        n_steps = max(1, n_steps)

        dt = 0.05
        g_over_L = self.G / self.L  # ≈ 9.81

        theta = theta0
        omega = 0.0
        trajectory = [theta]
        divergence_time = float("inf")

        for t in range(n_steps):
            alpha = g_over_L * math.sin(theta) - damping * omega
            omega = omega + dt * alpha
            theta = theta + dt * omega
            trajectory.append(theta)
            if abs(theta) > math.pi / 2 and divergence_time == float("inf"):
                divergence_time = (t + 1) * dt

        # Unstable: angle exceeded π/2 (fallen over)
        is_unstable = abs(trajectory[-1]) > math.pi / 2 or divergence_time < float("inf")

        # Kibr score: measure of how far it diverged
        max_angle = max(abs(a) for a in trajectory)
        kibr_score = 1.0 - math.exp(-max_angle / math.pi)
        kibr_score = max(0.0, min(1.0, kibr_score))

        return {
            "trajectory": trajectory,
            "is_unstable": is_unstable,
            "divergence_time": divergence_time if divergence_time < float("inf") else -1.0,
            "kibr_score": kibr_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: small perturbation → unstable (inverted pendulum always falls)
        r1 = self.compute({"initial_angle": 0.05, "damping": 0.0, "n_steps": 200})
        checks.append({
            "name": "inverted_pendulum_unstable",
            "passed": r1["is_unstable"] is True,
            "detail": "Undamped inverted pendulum always diverges",
        })

        # Check 2: kibr_score increases with larger angle
        r2 = self.compute({"initial_angle": 0.1, "damping": 0.5, "n_steps": 30})
        r3 = self.compute({"initial_angle": 0.5, "damping": 0.5, "n_steps": 30})
        checks.append({
            "name": "larger_angle_higher_kibr",
            "passed": r3["kibr_score"] >= r2["kibr_score"],
            "detail": "Larger initial angle → higher kibr score",
        })

        # Check 3: kibr_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r1["kibr_score"] <= 1.0,
            "detail": "Kibr score is in valid range",
        })

        # Check 4: islamic source present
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

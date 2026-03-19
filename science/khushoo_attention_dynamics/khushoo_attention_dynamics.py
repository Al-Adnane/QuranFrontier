#!/usr/bin/env python3
"""KhushooAttentionDynamics: Humble prayer as attention equilibrium dynamics.

Khushoo (خشوع) — humble, focused prayer — is modelled as attention dynamics
where distraction pulls focus away and recovery brings it back. The equilibrium
attention level A* = r/(d+r) represents the sustainable level of khushoo
during prayer, where r is the recovery rate and d the distraction rate.
"""
import math
from typing import Any, Dict, List, Optional


class KhushooAttentionDynamics:
    """Attention dynamics model grounded in Quran 23:2.

    Islamic source: Quran 23:2 — 'Those who are humble in their prayers
    (alladhina hum fi salatihim khashi'un).'
    """

    model_id = "QSM-441"
    islamic_source = (
        "Quran 23:2 — 'Those who are humble in their prayers (khashi'un)'"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Khushoo Attention Dynamics"
        self.framework = "Attention mechanism, focus dynamics, signal-to-noise"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Attention ODE: dA/dt = -d*A + r*(1-A)",
            "Equilibrium: A* = r / (d + r)",
            "Discrete update: A_{t+1} = A_t + dt*(-d*A_t + r*(1-A_t))",
            "Focus quality: Q = mean(A_history)",
            "SNR: signal-to-noise = A* / (1 - A*)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dA/dt = -d*A + r*(1-A)  (attention dynamics)",
            "A* = r/(d+r)  (equilibrium khushoo)",
            "A_{t+1} = A_t*(1 - dt*(d+r)) + dt*r",
            "focus_quality = (1/T) Σ A_t",
            "khushoo_score = A* * focus_quality",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate attention dynamics during prayer.

        Parameters
        ----------
        inputs:
            prayer_segments  : int — number of prayer segments (rakaat)
            distraction_rate : float — rate d of attention loss
            recovery_rate    : float — rate r of attention recovery
            n_steps          : int — discrete time steps per segment

        Returns
        -------
        dict with keys:
            attention_history : list of float
            equilibrium       : float — A*
            focus_quality     : float — time-average attention
            khushoo_score     : float
        """
        prayer_segments: int = int(inputs.get("prayer_segments", 4))
        d: float = float(inputs.get("distraction_rate", 0.3))
        r: float = float(inputs.get("recovery_rate", 0.7))
        n_steps: int = int(inputs.get("n_steps", 20))

        prayer_segments = max(1, prayer_segments)
        d = max(0.0, d)
        r = max(0.0, r)
        n_steps = max(1, n_steps)
        dt = 1.0 / n_steps

        # Analytical equilibrium
        equilibrium = r / (d + r) if (d + r) > 0 else 0.5

        # Simulate discrete attention dynamics
        attention_history = []
        A = 1.0  # start fully attentive
        total_steps = prayer_segments * n_steps

        for _ in range(total_steps):
            dA = -d * A + r * (1.0 - A)
            A = A + dt * dA
            A = max(0.0, min(1.0, A))
            attention_history.append(A)

        focus_quality = sum(attention_history) / len(attention_history) if attention_history else 0.0
        khushoo_score = equilibrium * focus_quality
        khushoo_score = max(0.0, min(1.0, khushoo_score))

        return {
            "attention_history": attention_history,
            "equilibrium": equilibrium,
            "focus_quality": focus_quality,
            "khushoo_score": khushoo_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: high recovery, low distraction → high equilibrium
        r1 = self.compute({"distraction_rate": 0.1, "recovery_rate": 0.9, "n_steps": 50})
        checks.append({
            "name": "high_focus_equilibrium",
            "passed": r1["equilibrium"] > 0.8,
            "detail": "Low distraction + high recovery yields high equilibrium",
        })

        # Check 2: equilibrium formula A* = r/(d+r)
        d, r = 0.3, 0.7
        expected = r / (d + r)
        r2 = self.compute({"distraction_rate": d, "recovery_rate": r})
        checks.append({
            "name": "equilibrium_formula",
            "passed": abs(r2["equilibrium"] - expected) < 1e-9,
            "detail": "A* = r/(d+r) holds exactly",
        })

        # Check 3: khushoo_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r1["khushoo_score"] <= 1.0,
            "detail": "Khushoo score is in valid range",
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

#!/usr/bin/env python3
"""AlMulkSovereigntyControl: Control theory from Surah Al-Mulk.

Quran 67:1 declares Allah's absolute dominion over all things — perfect
sovereign control. This module models linear state feedback control:
x_{t+1} = A*x_t - B*K*x_t + w_t, analyzing stability and control effort.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlMulkSovereigntyControl:
    """Linear feedback control model grounded in Surah Al-Mulk.

    Islamic source: Quran 67:1 — 'Blessed is He in whose hand is dominion over all things.'
    """

    model_id = "QSM-367"
    islamic_source = "Quran 67:1 — dominion and sovereignty over all things"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Mulk Sovereignty Control"
        self.framework = "Control theory, linear state feedback, centralized vs distributed control"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "State equation: x_{t+1} = A*x_t + B*u_t + w_t",
            "Control law: u_t = -K*x_t",
            "Closed-loop: x_{t+1} = (A - B*K)*x_t + w_t",
            "Stability: |A - B*K| < 1 (scalar system)",
            "Stability margin: 1 - |A - B*K|",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "x_{t+1} = (A - B*K) * x_t + w_t",
            "stable if |A - B*K| < 1",
            "stability_margin = 1 - |A - B*K|",
            "control_effort = sum(|u_t|) / n_steps",
            "mulk_score = tanh(stability_margin)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate linear control system.

        Parameters
        ----------
        inputs:
            n_agents: int — (unused, for API compat) default 1.
            control_gain: float — feedback gain K (default 0.5).
            disturbance: float — noise amplitude (default 0.1).
            n_steps: int — simulation steps (default 50).
            A: float — system matrix (default 0.9).
            B: float — input matrix (default 1.0).
            x0: float — initial state (default 1.0).
            seed: int — random seed (default 42).

        Returns
        -------
        dict with keys: final_state, control_effort, stability_margin, mulk_score
        """
        K: float = float(inputs.get("control_gain", 0.5))
        disturbance: float = float(inputs.get("disturbance", 0.1))
        n_steps: int = int(inputs.get("n_steps", 50))
        A: float = float(inputs.get("A", 0.9))
        B: float = float(inputs.get("B", 1.0))
        x0: float = float(inputs.get("x0", 1.0))
        seed: int = int(inputs.get("seed", 42))

        rng = random.Random(seed)

        # Closed-loop eigenvalue (scalar)
        cl_eig = A - B * K
        stability_margin = 1.0 - abs(cl_eig)

        x = x0
        total_control = 0.0
        for _ in range(n_steps):
            u = -K * x
            total_control += abs(u)
            w = rng.gauss(0, disturbance)
            x = A * x + B * u + w

        control_effort = total_control / n_steps
        mulk_score = math.tanh(max(0.0, stability_margin))

        return {
            "final_state": x,
            "control_effort": control_effort,
            "stability_margin": stability_margin,
            "mulk_score": mulk_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Stable system: A=0.9, K=0.5, B=1.0 → cl_eig = 0.4 < 1
        r = self.compute({"control_gain": 0.5, "A": 0.9, "B": 1.0, "n_steps": 100, "disturbance": 0.0, "seed": 0})
        checks.append({
            "name": "stable_control",
            "passed": r["stability_margin"] > 0,
            "detail": "Closed-loop system is stable with K=0.5, A=0.9",
        })
        checks.append({
            "name": "mulk_score_range",
            "passed": 0.0 <= r["mulk_score"] <= 1.0,
            "detail": "Mulk score is in [0, 1]",
        })
        # Unstable: A=1.5, K=0 → cl_eig = 1.5 > 1
        r_unstable = self.compute({"control_gain": 0.0, "A": 1.5, "B": 1.0, "n_steps": 20, "disturbance": 0.0})
        checks.append({
            "name": "unstable_negative_margin",
            "passed": r_unstable["stability_margin"] < 0,
            "detail": "Uncontrolled system A=1.5 is unstable",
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

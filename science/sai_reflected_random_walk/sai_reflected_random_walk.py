#!/usr/bin/env python3
"""SaiReflectedRandomWalk: Hajar's search between Safa and Marwa as reflected Brownian motion.

Sa'i (سعي) commemorates Hajar's frantic search for water between the hills of
Safa and Marwa. This module models that search as a reflected random walk on
the interval [0, L], where reflections at the boundaries correspond to turning
back at each hill. Persistence and coverage are quantified probabilistically.
"""
from typing import Any, Dict, List, Optional
import math
import random


class SaiReflectedRandomWalk:
    """Reflected random walk model for the Sa'i ritual.

    Islamic source: Hajj ritual — Hajar's search for water between Safa
    and Marwa. Quran 2:158 declares Safa and Marwa among the symbols of Allah.
    """

    model_id = "QSM-202"
    islamic_source = "Hajj ritual — Hajar's search for water between Safa and Marwa (Quran 2:158)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sai Reflected Random Walk"
        self.framework = "Reflected Brownian motion on [0, L]"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Reflected random walk: X_{n+1} = reflect(X_n + ξ_n, 0, L)",
            "Reflection operator: reflect(x, 0, L) = |x mod 2L| if x mod 2L <= L else 2L - (x mod 2L)",
            "Persistence: fraction of steps moving away from starting boundary",
            "Mean position: (1/N) Σ X_i over all steps",
            "Sai score: 1 - final_position/L",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "X_{n+1} = reflect(X_n + ξ_n)  (reflected step)",
            "reversal: step where sign(X_{n+1} - X_n) ≠ sign(X_n - X_{n-1})",
            "mean_position = mean({X_i})",
            "persistence = (steps_forward) / n_steps",
            "sai_score = 1 - final_position / L",
        ]

    @staticmethod
    def _reflect(x: float, L: float) -> float:
        """Reflect x into [0, L] using folding."""
        if L <= 0:
            return 0.0
        x = x % (2.0 * L)
        if x < 0:
            x += 2.0 * L
        if x > L:
            x = 2.0 * L - x
        return x

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate reflected random walk (Sa'i model).

        Parameters
        ----------
        inputs:
            n_steps   : int   — number of steps (default 700)
            step_size : float — step magnitude (default 1.0)
            L         : float — corridor length in metres (default 420.0)
            seed      : int   — RNG seed (default 42)

        Returns
        -------
        dict with keys:
            n_reversals, final_position, mean_position, persistence, sai_score
        """
        n_steps: int = int(inputs.get("n_steps", 700))
        step_size: float = float(inputs.get("step_size", 1.0))
        L: float = float(inputs.get("L", 420.0))
        seed: int = int(inputs.get("seed", 42))

        if n_steps <= 0:
            n_steps = 1
        if L <= 0:
            L = 1.0
        if step_size <= 0:
            step_size = 1.0

        rng = random.Random(seed)
        positions = [0.0]
        for _ in range(n_steps):
            xi = rng.choice([-step_size, step_size])
            new_x = self._reflect(positions[-1] + xi, L)
            positions.append(new_x)

        # Count reversals (direction changes)
        n_reversals = 0
        for i in range(2, len(positions)):
            d_prev = positions[i - 1] - positions[i - 2]
            d_curr = positions[i] - positions[i - 1]
            if d_prev != 0 and d_curr != 0 and (d_prev * d_curr < 0):
                n_reversals += 1

        final_position = positions[-1]
        mean_position = sum(positions) / len(positions)

        # Persistence: fraction of steps going in the positive direction
        forward_steps = sum(1 for i in range(1, len(positions)) if positions[i] > positions[i - 1])
        persistence = forward_steps / n_steps if n_steps > 0 else 0.5

        sai_score = 1.0 - final_position / L if L > 0 else 0.0

        return {
            "n_reversals": n_reversals,
            "final_position": final_position,
            "mean_position": mean_position,
            "persistence": persistence,
            "sai_score": sai_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({"n_steps": 700, "step_size": 1.0, "L": 420.0, "seed": 42})

        # Check 1: final_position within [0, L]
        checks.append({
            "name": "final_position_in_bounds",
            "passed": 0.0 <= result["final_position"] <= 420.0,
            "detail": "Final position stays within corridor [0, L]",
        })

        # Check 2: n_reversals > 0 for 700 steps
        checks.append({
            "name": "reversals_occur",
            "passed": result["n_reversals"] > 0,
            "detail": "Reflected walk produces boundary reversals",
        })

        # Check 3: sai_score in [0, 1]
        checks.append({
            "name": "sai_score_range",
            "passed": 0.0 <= result["sai_score"] <= 1.0,
            "detail": "Sai score is in valid range",
        })

        # Check 4: mean_position within [0, L]
        checks.append({
            "name": "mean_position_in_bounds",
            "passed": 0.0 <= result["mean_position"] <= 420.0,
            "detail": "Mean position within corridor",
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

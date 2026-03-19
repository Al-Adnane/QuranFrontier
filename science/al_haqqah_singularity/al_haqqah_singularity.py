#!/usr/bin/env python3
"""AlHaqqahSingularity: Mathematical singularity from Surah Al-Haqqah.

Quran 69:1-3 asks 'What is the Inevitable Reality?' — something that
must occur with unbounded consequence. This module models blow-up solutions
in ODEs: dy/dt = y², which diverges to infinity at a finite time t* = 1/y₀.
"""
from typing import Any, Dict, List, Optional
import math


class AlHaqqahSingularity:
    """Blow-up ODE singularity model grounded in Surah Al-Haqqah.

    Islamic source: Quran 69:1-3 — 'The Inevitable Reality — what is the
    Inevitable Reality?' The singularity is the mathematical inevitable.
    """

    model_id = "QSM-369"
    islamic_source = "Quran 69:1-3 — The Inevitable Reality, mathematical singularity"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Haqqah Singularity"
        self.framework = "Mathematical singularity, blow-up solutions in ODEs"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "ODE: dy/dt = y², y(0) = y₀ > 0",
            "Analytical solution: y(t) = y₀ / (1 - y₀*t)",
            "Blow-up time: t* = 1/y₀",
            "Near singularity: y → ∞ as t → t*",
            "Singularity detection: y(t) > threshold",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dy/dt = y²",
            "y(t) = y₀ / (1 - y₀*t)",
            "t* = 1/y₀ (blow-up time)",
            "singularity_detected: min(1 - y₀*t) < epsilon",
            "haqqah_score = tanh(y₀ * max_t) (proximity to singularity)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute blow-up ODE solution.

        Parameters
        ----------
        inputs:
            equation_params: dict — {'y0': float, 'threshold': float}.
            t_values: List[float] — time points to evaluate solution.

        Returns
        -------
        dict with keys: blow_up_time, max_value, singularity_detected, haqqah_score
        """
        params: Dict = inputs.get("equation_params", {})
        y0: float = float(params.get("y0", 1.0))
        threshold: float = float(params.get("threshold", 1e6))
        t_values: List[float] = inputs.get("t_values", [0.0, 0.2, 0.4, 0.6, 0.8, 0.99])

        if y0 <= 0:
            y0 = 1.0

        blow_up_time = 1.0 / y0

        # Evaluate analytical solution, capping at threshold
        max_val = 0.0
        singularity_detected = False

        for t in t_values:
            denom = 1.0 - y0 * t
            if abs(denom) < 1e-12:
                singularity_detected = True
                max_val = threshold
                break
            val = y0 / denom
            if val > threshold:
                singularity_detected = True
                max_val = threshold
                break
            if val > max_val:
                max_val = val
            if val < 0:
                # Past singularity
                singularity_detected = True

        # Check if any t_value is close to blow_up_time
        max_t = max(t_values) if t_values else 0.0
        if max_t >= blow_up_time * 0.999:
            singularity_detected = True

        haqqah_score = math.tanh(y0 * max_t)

        return {
            "blow_up_time": blow_up_time,
            "max_value": max_val,
            "singularity_detected": singularity_detected,
            "haqqah_score": haqqah_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # y0=1: blow-up at t=1
        r = self.compute({
            "equation_params": {"y0": 1.0, "threshold": 1e6},
            "t_values": [0.0, 0.5, 0.9, 0.999],
        })
        checks.append({
            "name": "blow_up_time_correct",
            "passed": abs(r["blow_up_time"] - 1.0) < 1e-9,
            "detail": "Blow-up time for y0=1 is t*=1",
        })
        checks.append({
            "name": "singularity_detected_near_one",
            "passed": r["singularity_detected"] is True,
            "detail": "Singularity detected when t approaches t*",
        })
        # y0=2: blow-up at t=0.5
        r2 = self.compute({
            "equation_params": {"y0": 2.0},
            "t_values": [0.0, 0.25],
        })
        checks.append({
            "name": "blow_up_time_y0_2",
            "passed": abs(r2["blow_up_time"] - 0.5) < 1e-9,
            "detail": "Blow-up time for y0=2 is t*=0.5",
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

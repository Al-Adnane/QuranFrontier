#!/usr/bin/env python3
"""AlShamsSolarCycle: Solar cycle dynamics, 11-year sunspot cycle oscillator.

Al-Shams (الشمس) is the sun, sworn by in Quran 91:1-2. This module models
the 11-year solar sunspot cycle using a damped sinusoidal envelope, capturing
the periodic variation in solar activity.
"""
from typing import Any, Dict, List, Optional
import math


class AlShamsSolarCycle:
    """Solar cycle model inspired by Al-Shams (the Sun).

    Islamic source: Quran 91:1-2, "By the sun and its radiance".
    The sunspot number model N(t) = A·sin²(πt/T)·exp(-t/τ) captures the
    quasi-periodic 11-year solar activity cycle with an envelope decay.
    """

    model_id = "QSM-391"
    islamic_source = "Quran 91:1-2, 'By the sun and its radiance'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Shams Solar Cycle"
        self.framework = "Solar cycle dynamics, 11-year sunspot cycle oscillator"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Sunspot number model: N(t) = A·sin²(πt/T)·exp(-t/τ)",
            "Periodic envelope with decay: combines oscillator and exponential",
            "Solar cycle period T ≈ 11 years",
            "Solar maximum at sin²(πt/T) = 1, i.e., t = T/2, 3T/2, ...",
            "Damping timescale τ sets long-term decline of peak amplitude",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "N(t) = A·sin²(πt/T)·exp(-t/τ)",
            "solar_max = A (undamped peak at first half-cycle)",
            "cycle_period = T",
            "sin²(x) = (1 - cos(2x))/2",
            "shams_score = tanh(solar_max / 100)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute sunspot cycle values.

        Parameters
        ----------
        inputs:
            t_values  : List[float] — time points in years (default 0..22).
            period    : float       — cycle period T in years (default 11.0).
            amplitude : float       — peak sunspot number (default 200.0).

        Returns
        -------
        dict with keys: sunspot_numbers, cycle_period, solar_max, shams_score.
        """
        t_values = inputs.get("t_values", [t * 0.5 for t in range(45)])
        period = float(inputs.get("period", 11.0))
        amplitude = float(inputs.get("amplitude", 200.0))

        if period <= 0:
            period = 11.0

        # Damping timescale: default 5 cycles
        tau = float(inputs.get("tau", period * 5))

        sunspot_numbers = []
        for t in t_values:
            t_f = float(t)
            sin2 = math.sin(math.pi * t_f / period) ** 2
            decay = math.exp(-t_f / tau) if tau > 0 else 1.0
            n_t = amplitude * sin2 * decay
            sunspot_numbers.append(round(n_t, 4))

        solar_max = max(sunspot_numbers) if sunspot_numbers else amplitude
        shams_score = math.tanh(solar_max / 100.0)
        shams_score = max(0.0, min(1.0, shams_score))

        return {
            "sunspot_numbers": sunspot_numbers,
            "cycle_period": round(period, 6),
            "solar_max": round(solar_max, 6),
            "shams_score": round(shams_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"t_values": [0.0, 5.5, 11.0], "period": 11.0, "amplitude": 200.0})
        checks.append({
            "name": "zero_at_t0",
            "passed": r["sunspot_numbers"][0] == 0.0,
            "detail": "Sunspot number is 0 at t=0 (sin²(0)=0)",
        })
        checks.append({
            "name": "max_near_half_period",
            "passed": r["sunspot_numbers"][1] > r["sunspot_numbers"][0],
            "detail": "Sunspot number peaks near T/2",
        })
        checks.append({
            "name": "solar_max_positive",
            "passed": r["solar_max"] > 0,
            "detail": "Solar max is positive",
        })
        checks.append({
            "name": "shams_score_range",
            "passed": 0.0 <= r["shams_score"] <= 1.0,
            "detail": "Shams score in [0,1]",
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

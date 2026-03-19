#!/usr/bin/env python3
"""AlFajrDawnTransition: Phase transition at dawn via logistic sigmoid.

Al-Fajr (الفجر) is the dawn, the moment of transition from darkness to light
(Quran 89:1). This module models the light intensity transition at dawn as a
logistic (sigmoid) function — a smooth but rapid phase transition.
"""
from typing import Any, Dict, List, Optional
import math


class AlFajrDawnTransition:
    """Dawn light transition model using a sigmoid/logistic function.

    Islamic source: Quran 89:1, "By the dawn (Fajr)".
    The logistic sigmoid I(t) = 1/(1+exp(-k*(t-t₀))) captures the smooth,
    rapid brightening at dawn — a natural phase transition from night to day.
    """

    model_id = "QSM-389"
    islamic_source = "Quran 89:1, 'By the dawn (Fajr)'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Fajr Dawn Transition"
        self.framework = "Phase transition at dawn, logistic transition function"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Logistic sigmoid: I(t) = 1/(1 + exp(-k(t-t₀)))",
            "Transition rate: dI/dt|_{t=t₀} = k/4",
            "Inflection point at t = t₀ where I = 0.5",
            "Asymptotic limits: I→0 as t→-∞, I→1 as t→+∞",
            "Sharpness parameter k controls transition speed",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I(t) = 1/(1 + e^{-k(t-t₀)})",
            "t_50pct = t₀ (inflection/midpoint)",
            "transition_rate = k/4 (slope at inflection)",
            "fajr_score = max(dI/dt) = k/4",
            "I(t₀) = 0.5 exactly",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute sigmoid dawn transition intensities.

        Parameters
        ----------
        inputs:
            t_values   : List[float] — time points to evaluate.
            t_dawn     : float       — time of dawn (inflection point, default 6.0).
            sharpness  : float       — k parameter controlling slope (default 1.0).

        Returns
        -------
        dict with keys: intensities, transition_rate, t_50pct, fajr_score.
        """
        t_values = inputs.get("t_values", [i * 0.5 for i in range(24)])
        t_dawn = float(inputs.get("t_dawn", 6.0))
        k = float(inputs.get("sharpness", 1.0))

        if k <= 0:
            k = 1.0

        intensities = []
        for t in t_values:
            exponent = -k * (float(t) - t_dawn)
            # Clamp to avoid overflow
            exponent = max(-500.0, min(500.0, exponent))
            i_t = 1.0 / (1.0 + math.exp(exponent))
            intensities.append(round(i_t, 8))

        transition_rate = k / 4.0
        t_50pct = t_dawn
        fajr_score = min(1.0, transition_rate)  # normalized: rate normalized to [0,1]

        return {
            "intensities": intensities,
            "transition_rate": round(transition_rate, 6),
            "t_50pct": round(t_50pct, 6),
            "fajr_score": round(fajr_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"t_values": [5.0, 6.0, 7.0], "t_dawn": 6.0, "sharpness": 2.0})
        checks.append({
            "name": "inflection_at_t_dawn",
            "passed": abs(r["intensities"][1] - 0.5) < 0.001,
            "detail": "I(t_dawn) = 0.5 exactly at inflection point",
        })
        checks.append({
            "name": "monotone_increasing",
            "passed": r["intensities"][0] < r["intensities"][1] < r["intensities"][2],
            "detail": "Sigmoid is monotonically increasing",
        })
        checks.append({
            "name": "transition_rate_positive",
            "passed": r["transition_rate"] > 0,
            "detail": "Transition rate is positive",
        })
        checks.append({
            "name": "t_50pct_equals_t_dawn",
            "passed": r["t_50pct"] == 6.0,
            "detail": "50% intensity time equals dawn time",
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

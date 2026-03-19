#!/usr/bin/env python3
"""AlSharhPressureRelease: Pressure relief valve dynamics.

Al-Sharh (الشرح) means the expansion/opening of the chest (Quran 94:1),
representing relief from pressure and burden. This module models the
engineering dynamics of a pressure relief valve — pressure builds until
a threshold, then is actively relieved back toward ambient.
"""
from typing import Any, Dict, List, Optional
import math


class AlSharhPressureRelease:
    """Pressure relief model inspired by Al-Sharh (chest expansion/relief).

    Islamic source: Quran 94:1, "Did We not expand your chest for you?"
    The model captures how overwhelming pressure is relieved through a valve,
    mirroring spiritual relief (sharh al-sadr) granted through divine grace.
    """

    model_id = "QSM-394"
    islamic_source = "Quran 94:1, 'Did We not expand your chest for you?'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Sharh Pressure Release"
        self.framework = "Pressure relief valve dynamics, stress-strain relief"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Pressure ODE: dp/dt = -k(p - p_ref) for p > p_threshold",
            "Relief condition: active when p > relief_threshold",
            "Exponential decay toward ambient: p(t) = p_ref + (p_0-p_ref)·e^{-kt}",
            "Relief event: each time p crosses threshold from above",
            "Sharh score: 1 - final_pressure/initial_pressure (fractional relief)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dp/dt = -k(p - p_ref) for p > p_threshold",
            "p(t+dt) = p_ref + (p(t)-p_ref)·exp(-k·dt)",
            "relief_events = number of threshold crossings",
            "sharh_score = 1 - final_pressure/initial_pressure",
            "p_ref = 1.0 (ambient pressure, normalized)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate pressure relief dynamics.

        Parameters
        ----------
        inputs:
            pressure         : float — initial pressure (default 10.0).
            relief_threshold : float — pressure above which valve opens (default 5.0).
            relief_rate      : float — relief rate constant k (default 0.5).
            n_steps          : int   — number of simulation steps (default 50).

        Returns
        -------
        dict with keys: pressure_history, relief_events, final_pressure, sharh_score.
        """
        pressure = float(inputs.get("pressure", 10.0))
        threshold = float(inputs.get("relief_threshold", 5.0))
        k = float(inputs.get("relief_rate", 0.5))
        n_steps = int(inputs.get("n_steps", 50))

        p_ambient = 1.0
        dt = 0.1  # time step

        if k <= 0:
            k = 0.5
        if n_steps < 1:
            n_steps = 1

        p = pressure
        pressure_history = [round(p, 6)]
        relief_events = 0
        was_above = p > threshold

        for _ in range(n_steps):
            if p > threshold:
                # Exponential decay toward ambient
                p = p_ambient + (p - p_ambient) * math.exp(-k * dt)
            # Track relief events (threshold crossings from above)
            is_above = p > threshold
            if was_above and not is_above:
                relief_events += 1
            was_above = is_above
            pressure_history.append(round(p, 6))

        final_pressure = pressure_history[-1]
        # Sharh score: fraction of pressure relieved
        if pressure > p_ambient:
            sharh_score = 1.0 - (final_pressure - p_ambient) / (pressure - p_ambient)
        else:
            sharh_score = 1.0
        sharh_score = max(0.0, min(1.0, sharh_score))

        return {
            "pressure_history": pressure_history,
            "relief_events": relief_events,
            "final_pressure": round(final_pressure, 6),
            "sharh_score": round(sharh_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"pressure": 10.0, "relief_threshold": 2.0,
                          "relief_rate": 1.0, "n_steps": 100})
        checks.append({
            "name": "pressure_decreases",
            "passed": r["final_pressure"] < 10.0,
            "detail": "Pressure decreases from initial value",
        })
        checks.append({
            "name": "sharh_score_range",
            "passed": 0.0 <= r["sharh_score"] <= 1.0,
            "detail": "Sharh score in [0,1]",
        })
        checks.append({
            "name": "history_length_correct",
            "passed": len(r["pressure_history"]) == 101,
            "detail": "Pressure history has n_steps+1 entries",
        })
        r_below = self.compute({"pressure": 1.0, "relief_threshold": 5.0,
                                "relief_rate": 0.5, "n_steps": 20})
        checks.append({
            "name": "no_relief_below_threshold",
            "passed": r_below["relief_events"] == 0,
            "detail": "No relief events when pressure below threshold",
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

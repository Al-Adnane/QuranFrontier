#!/usr/bin/env python3
"""AlDuhaCircadianRhythm: Circadian oscillator model for the morning brightness.

Al-Duha (الضحى) is the morning brightness, when biological activity peaks after
the night's rest (Quran 93:1-2). This module models the circadian rhythm as a
cosine oscillator x(t) = A·cos(2πt/T + φ).
"""
from typing import Any, Dict, List, Optional
import math


class AlDuhaCircadianRhythm:
    """Circadian rhythm oscillator model inspired by Al-Duha.

    Islamic source: Quran 93:1-2, "By the morning brightness (Duha) and by the night
    when it stills". The circadian clock alternates between wakefulness (Duha)
    and rest (Layl) in a precise ~24-hour cycle.
    """

    model_id = "QSM-393"
    islamic_source = "Quran 93:1-2, 'By the morning brightness (Duha) and by the night when it stills'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Duha Circadian Rhythm"
        self.framework = "Circadian oscillator, coupled biochemical clock"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Cosine oscillator: x(t) = A·cos(2πt/T + φ)",
            "Period T ≈ 24 hours for circadian rhythms",
            "Phase φ sets timing of peak activity relative to t=0",
            "Peaks at t = (2πk - φ)·T/(2π) for integer k",
            "Troughs at t = ((2k+1)π - φ)·T/(2π)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "x(t) = A·cos(2πt/T + φ)",
            "peak_times: 2πt/T + φ = 2πk → t = (2πk-φ)T/(2π)",
            "trough_times: 2πt/T + φ = (2k+1)π → t = ((2k+1)π-φ)T/(2π)",
            "duha_score = A / (A + 1) — normalized amplitude measure",
            "angular_frequency ω = 2π/T",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute circadian rhythm cycle values.

        Parameters
        ----------
        inputs:
            period   : float — oscillation period in hours (default 24.0).
            amplitude: float — peak amplitude (default 1.0).
            phase    : float — phase offset in radians (default 0.0).
            n_cycles : int   — number of cycles to compute (default 2).

        Returns
        -------
        dict with keys: cycle_values, peak_times, trough_times, duha_score.
        """
        period = float(inputs.get("period", 24.0))
        amplitude = float(inputs.get("amplitude", 1.0))
        phase = float(inputs.get("phase", 0.0))
        n_cycles = int(inputs.get("n_cycles", 2))

        if period <= 0:
            period = 24.0
        if n_cycles < 1:
            n_cycles = 1

        # Sample 100 points per cycle
        n_points = 100 * n_cycles
        t_max = period * n_cycles
        dt = t_max / n_points
        t_values = [i * dt for i in range(n_points + 1)]

        cycle_values = []
        for t in t_values:
            x = amplitude * math.cos(2 * math.pi * t / period + phase)
            cycle_values.append(round(x, 6))

        # Find peak times: where cos argument = 2πk → t = (2πk - phase)*T/(2π)
        peak_times = []
        trough_times = []
        for k in range(n_cycles + 1):
            t_peak = (2 * math.pi * k - phase) * period / (2 * math.pi)
            if 0 <= t_peak <= t_max:
                peak_times.append(round(t_peak, 4))
            t_trough = ((2 * k + 1) * math.pi - phase) * period / (2 * math.pi)
            if 0 <= t_trough <= t_max:
                trough_times.append(round(t_trough, 4))

        duha_score = amplitude / (amplitude + 1.0)
        duha_score = max(0.0, min(1.0, duha_score))

        return {
            "cycle_values": cycle_values,
            "peak_times": peak_times,
            "trough_times": trough_times,
            "duha_score": round(duha_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"period": 24.0, "amplitude": 1.0, "phase": 0.0, "n_cycles": 1})
        checks.append({
            "name": "max_equals_amplitude",
            "passed": abs(max(r["cycle_values"]) - 1.0) < 0.01,
            "detail": "Maximum cycle value equals amplitude",
        })
        checks.append({
            "name": "min_equals_neg_amplitude",
            "passed": abs(min(r["cycle_values"]) + 1.0) < 0.01,
            "detail": "Minimum cycle value equals -amplitude",
        })
        checks.append({
            "name": "peak_times_present",
            "passed": len(r["peak_times"]) > 0,
            "detail": "At least one peak time is found",
        })
        checks.append({
            "name": "duha_score_range",
            "passed": 0.0 <= r["duha_score"] < 1.0,
            "detail": "Duha score in [0,1)",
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

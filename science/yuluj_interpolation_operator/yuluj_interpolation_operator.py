#!/usr/bin/env python3
"""YulujInterpolationOperator: Divine day-night transition as smooth sigmoid interpolation.

Yuluj (يولج) means 'causes to enter/merge'. Fatir:13 and Al-Hadid:6 describe
Allah causing the night to enter into the day and day into night. This model
formalises the transition as a smooth sigmoid interpolation operator alpha(t),
where twilight corresponds to the peak of the derivative df/dt.
"""
from typing import Any, Dict, List, Optional
import math


class YulujInterpolationOperator:
    """Smooth day-night interpolation model.

    Islamic source: Quran Fatir:13; Al-Hadid:6
    ('yuliju al-layla fi al-nahar wa yuliju al-nahar fi al-layl').
    """

    model_id = "QSM-573"
    islamic_source = "Quran Fatir:13; Al-Hadid:6 ('yuliju al-layla fi al-nahar wa yuliju al-nahar fi al-layl')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Yuluj Interpolation Operator"
        self.framework = "Sigmoid interpolation, smooth day-night transition, twilight derivative"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Interpolation: f(t) = (1 - alpha(t)) * day + alpha(t) * night",
            "Sigmoid: alpha(t) = 1 / (1 + exp(-k*(t - t0)))",
            "Twilight rate: df/dt = (night - day) * d_alpha/dt",
            "d_alpha/dt = k * alpha * (1 - alpha) — maximum at t = t0",
            "Twilight peak: t_twilight = t0 (inflection of sigmoid)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "alpha(t) = 1 / (1 + exp(-k*(t - t0)))",
            "f(t) = (1 - alpha(t)) * I_day + alpha(t) * I_night",
            "df/dt = (I_night - I_day) * k * alpha * (1 - alpha)",
            "max(df/dt) at t = t0  (twilight)",
            "k controls transition sharpness",
        ]

    def _sigmoid(self, t: float, k: float, t0: float) -> float:
        """Sigmoid function, numerically stable."""
        x = -k * (t - t0)
        if x > 500:
            return 0.0
        if x < -500:
            return 1.0
        return 1.0 / (1.0 + math.exp(x))

    def _d_sigmoid(self, t: float, k: float, t0: float) -> float:
        """Derivative of sigmoid."""
        a = self._sigmoid(t, k, t0)
        return k * a * (1.0 - a)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute day-night interpolation at time t.

        Parameters
        ----------
        inputs:
            t       : float — time (default 0.0).
            t0      : float — transition midpoint (default 0.0, e.g. sunset).
            k       : float — transition steepness (default 1.0).
            I_day   : float — daytime intensity (default 1.0).
            I_night : float — nighttime intensity (default 0.0).

        Returns
        -------
        dict with keys:
            alpha           : mixing coefficient (0=day, 1=night).
            f_t             : interpolated value at t.
            df_dt           : rate of change (twilight rate).
            twilight_peak_t : time of maximum transition rate = t0.
            is_twilight     : True if abs(t - t0) < 0.5/k.
        """
        t: float = float(inputs.get("t", 0.0))
        t0: float = float(inputs.get("t0", 0.0))
        k: float = float(inputs.get("k", 1.0))
        I_day: float = float(inputs.get("I_day", 1.0))
        I_night: float = float(inputs.get("I_night", 0.0))

        if k <= 0:
            k = 1.0

        alpha = self._sigmoid(t, k, t0)
        f_t = (1.0 - alpha) * I_day + alpha * I_night
        df_dt = (I_night - I_day) * self._d_sigmoid(t, k, t0)

        is_twilight = abs(t - t0) < 0.5 / k

        return {
            "alpha": alpha,
            "f_t": f_t,
            "df_dt": df_dt,
            "twilight_peak_t": t0,
            "is_twilight": is_twilight,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # At t=t0, alpha should be 0.5
        r_mid = self.compute({"t": 0.0, "t0": 0.0, "k": 2.0, "I_day": 1.0, "I_night": 0.0})
        checks.append({
            "name": "midpoint_alpha_half",
            "passed": abs(r_mid["alpha"] - 0.5) < 1e-9,
            "detail": "At transition midpoint, alpha = 0.5",
        })

        # Far before t0: alpha near 0 (daytime)
        r_day = self.compute({"t": -100.0, "t0": 0.0, "k": 1.0, "I_day": 1.0, "I_night": 0.0})
        checks.append({
            "name": "day_alpha_near_zero",
            "passed": r_day["alpha"] < 0.01,
            "detail": "Far before transition, alpha is near 0 (daytime)",
        })

        # Far after t0: alpha near 1 (nighttime)
        r_night = self.compute({"t": 100.0, "t0": 0.0, "k": 1.0, "I_day": 1.0, "I_night": 0.0})
        checks.append({
            "name": "night_alpha_near_one",
            "passed": r_night["alpha"] > 0.99,
            "detail": "Far after transition, alpha is near 1 (nighttime)",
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

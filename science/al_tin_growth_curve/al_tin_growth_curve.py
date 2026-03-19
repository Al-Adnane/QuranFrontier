#!/usr/bin/env python3
"""AlTinGrowthCurve: Gompertz growth curve for biological growth.

Al-Tin (التين) refers to the fig — a symbol of optimal biological form
(Quran 95:1-4). The Gompertz curve is a classic S-shaped model of biological
growth: N(t) = K·exp(-b·exp(-c·t)), capturing initial exponential growth
followed by deceleration toward a carrying capacity K.
"""
from typing import Any, Dict, List, Optional
import math


class AlTinGrowthCurve:
    """Biological growth model using the Gompertz equation.

    Islamic source: Quran 95:1-4, "By the fig and the olive — We created man in the best stature".
    The Gompertz curve describes the growth of living organisms from initial
    exponential phase to saturation — modeling the perfection of biological form.
    """

    model_id = "QSM-395"
    islamic_source = "Quran 95:1-4, 'By the fig and the olive — We created man in the best stature'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Tin Growth Curve"
        self.framework = "Gompertz growth curve (biological growth)"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Gompertz model: N(t) = K·exp(-b·exp(-c·t))",
            "Carrying capacity K: maximum attainable population/size",
            "Displacement parameter b: sets initial delay before rapid growth",
            "Growth rate c: controls speed of sigmoidal rise",
            "Inflection point: t* = ln(b)/c, maximum growth rate",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "N(t) = K·e^{-b·e^{-ct}}",
            "inflection_time t* = ln(b)/c",
            "max_growth_rate = K·c/e at t*",
            "tin_score = N(∞)/K = 1 (asymptotically reaches K)",
            "dN/dt = c·N·ln(K/N) — self-referential growth equation",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Gompertz growth curve values.

        Parameters
        ----------
        inputs:
            t_values : List[float] — time points (default 0..20).
            K        : float       — carrying capacity (default 1000.0).
            b        : float       — displacement parameter (default 3.0).
            c        : float       — growth rate constant (default 0.3).

        Returns
        -------
        dict with keys: populations, inflection_time, max_growth_rate, tin_score.
        """
        t_values = inputs.get("t_values", [t * 0.5 for t in range(41)])
        K = float(inputs.get("K", 1000.0))
        b = float(inputs.get("b", 3.0))
        c = float(inputs.get("c", 0.3))

        if K <= 0:
            K = 1000.0
        if b <= 0:
            b = 3.0
        if c <= 0:
            c = 0.3

        populations = []
        for t in t_values:
            t_f = float(t)
            inner = -b * math.exp(-c * t_f)
            n_t = K * math.exp(inner)
            populations.append(round(n_t, 4))

        # Inflection point: t* = ln(b)/c
        inflection_time = math.log(b) / c if b > 0 and c > 0 else 0.0

        # Maximum growth rate = K*c/e at inflection
        max_growth_rate = K * c / math.e

        # Tin score: how close the peak population is to K (normalized)
        final_pop = populations[-1] if populations else 0.0
        tin_score = final_pop / K if K > 0 else 0.0
        tin_score = max(0.0, min(1.0, tin_score))

        return {
            "populations": populations,
            "inflection_time": round(inflection_time, 6),
            "max_growth_rate": round(max_growth_rate, 6),
            "tin_score": round(tin_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"t_values": [0.0, 5.0, 100.0], "K": 1000.0, "b": 3.0, "c": 0.3})
        checks.append({
            "name": "starts_below_K",
            "passed": r["populations"][0] < 1000.0,
            "detail": "Population starts below carrying capacity",
        })
        checks.append({
            "name": "monotone_increasing",
            "passed": r["populations"][0] < r["populations"][1] < r["populations"][2],
            "detail": "Gompertz curve is monotonically increasing",
        })
        checks.append({
            "name": "approaches_K",
            "passed": r["populations"][2] > 999.0,
            "detail": "Population approaches K asymptotically",
        })
        checks.append({
            "name": "inflection_time_positive",
            "passed": r["inflection_time"] > 0,
            "detail": "Inflection time is positive for b > 1",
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

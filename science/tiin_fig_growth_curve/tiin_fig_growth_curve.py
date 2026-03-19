#!/usr/bin/env python3
"""TiinFigGrowthCurve: Tin (fig) as sigmoid growth model.

Tin (التين) — fig — is modelled as a logistic (sigmoid) growth curve for
Ficus carica fruit development: W(t) = W_max / (1 + exp(-k*(t-t0))),
capturing the characteristic S-shaped phenological growth trajectory.
"""
from typing import Any, Dict, List, Optional
import math


class TiinFigGrowthCurve:
    """Sigmoid growth model grounded in At-Tin.

    Islamic source: At-Tin 95:1
    ('By the fig and the olive.')
    """

    model_id = "QSM-624"
    islamic_source = "Quran 95:1 (At-Tin)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tiin Fig Growth Curve"
        self.framework = (
            "Logistic sigmoid: W(t) = W_max/(1+exp(-k*(t-t0))); "
            "Ficus carica phenology; fitted to fig fruit development"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Sigmoid growth: W(t) = W_max / (1 + exp(-k*(t - t_0)))",
            "Growth rate: dW/dt = k * W * (1 - W/W_max)",
            "Inflection point: t = t_0, W = W_max/2",
            "Asymptote: W(t) -> W_max as t -> infinity",
            "Half-time: t_{1/2} = t_0 (time to reach half maximum weight)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "W(t) = W_max / (1 + exp(-k * (t - t_0)))",
            "dW/dt = k * W(t) * (1 - W(t)/W_max)",
            "W(t_0) = W_max / 2",
            "max growth rate at t_0: dW/dt|_{t0} = k * W_max / 4",
            "k = growth steepness parameter [days^{-1}]",
        ]

    def sigmoid(self, t: float, W_max: float, k: float, t0: float) -> float:
        """Evaluate sigmoid growth at time t."""
        exponent = -k * (t - t0)
        # Clamp to avoid overflow
        if exponent > 500:
            return 0.0
        if exponent < -500:
            return W_max
        return W_max / (1.0 + math.exp(exponent))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute fig growth trajectory.

        Parameters
        ----------
        inputs:
            W_max    : float      — maximum fruit weight in grams (default 40.0).
            k        : float      — growth rate constant in days^-1 (default 0.15).
            t0       : float      — inflection time in days (default 30.0).
            t_values : List[float]— time points to evaluate (default 0..60).

        Returns
        -------
        dict with keys:
            weights        : W(t) at each time point.
            inflection_weight: W_max/2.
            max_growth_rate: k*W_max/4 at inflection.
            t_values       : time points used.
            W_max          : maximum weight.
            k              : growth rate.
            t0             : inflection time.
        """
        W_max = float(inputs.get("W_max", 40.0))
        k = float(inputs.get("k", 0.15))
        t0 = float(inputs.get("t0", 30.0))
        t_values: List[float] = inputs.get("t_values", list(range(0, 61, 5)))

        if W_max <= 0:
            W_max = 40.0
        if k <= 0:
            k = 0.15

        weights = [self.sigmoid(t, W_max, k, t0) for t in t_values]
        inflection_w = W_max / 2.0
        max_growth_rate = k * W_max / 4.0

        return {
            "weights": weights,
            "inflection_weight": inflection_w,
            "max_growth_rate": max_growth_rate,
            "t_values": t_values,
            "W_max": W_max,
            "k": k,
            "t0": t0,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({})
        # At t=t0, W should equal W_max/2
        W_at_t0 = self.sigmoid(30.0, 40.0, 0.15, 30.0)
        checks.append({
            "name": "inflection_at_half_max",
            "passed": abs(W_at_t0 - 20.0) < 1e-9,
            "detail": "W(t0) = W_max/2 = 20 g at inflection",
        })

        # Weights are monotonically increasing
        w = r1["weights"]
        checks.append({
            "name": "monotone_growth",
            "passed": all(w[i] <= w[i + 1] for i in range(len(w) - 1)),
            "detail": "Fig weight increases monotonically",
        })

        checks.append({
            "name": "asymptote_near_W_max",
            "passed": abs(w[-1] - 40.0) < 5.0,
            "detail": "Weight approaches W_max at long times",
        })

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

#!/usr/bin/env python3
"""NuhFloodExtremeValue: Extreme value theory from Noah's Flood.

Quran 71:25-26 describes Noah's flood — the ultimate extreme event.
This module applies Extreme Value Theory (Gumbel distribution) to
model maximum flood levels and estimate return periods.
"""
from typing import Any, Dict, List, Optional
import math


class NuhFloodExtremeValue:
    """Gumbel extreme value model grounded in Surah Nuh.

    Islamic source: Quran 71:25-26 — Noah's flood, the ultimate extreme event.
    """

    model_id = "QSM-371"
    islamic_source = "Quran 71:25-26 — Noah's flood, extreme hydrological event"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nuh Flood Extreme Value"
        self.framework = "Extreme value theory, Gumbel distribution for flood events"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Gumbel (Type I GEV) CDF: F(x) = exp(-exp(-(x-μ)/β))",
            "Method of moments: μ = mean - 0.5772*β, β = std*sqrt(6)/π",
            "Return period T: F(x_T) = 1 - 1/T",
            "T-year level: x_T = μ - β * ln(-ln(1 - 1/T))",
            "Extreme score: x_100 / mean (ratio of 100yr flood to mean)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F(x) = exp(-exp(-(x-μ)/β))",
            "β = σ * sqrt(6) / π",
            "μ = mean(x) - γ * β  (γ = 0.5772, Euler-Mascheroni)",
            "x_T = μ - β * ln(-ln(1 - 1/T))",
            "nuh_score = tanh(x_100 / (mean + 1e-9))",
        ]

    def _fit_gumbel(self, data: List[float]):
        """Fit Gumbel distribution by method of moments."""
        n = len(data)
        mean = sum(data) / n
        var = sum((x - mean) ** 2 for x in data) / (n - 1) if n > 1 else 1.0
        std = math.sqrt(var)

        beta = std * math.sqrt(6) / math.pi
        gamma_em = 0.5772156649015328
        mu = mean - gamma_em * beta
        return mu, beta

    def _gumbel_quantile(self, mu: float, beta: float, T: float) -> float:
        """T-year return level from Gumbel distribution."""
        # F(x_T) = 1 - 1/T  → -exp(-(x-μ)/β) = ln(1-1/T)
        # x_T = μ - β * ln(-ln(1-1/T))
        p = 1.0 - 1.0 / T
        if p <= 0:
            return mu
        inner = -math.log(p)
        if inner <= 0:
            return mu
        return mu - beta * math.log(inner)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Fit Gumbel distribution to flood levels and estimate return period.

        Parameters
        ----------
        inputs:
            flood_levels: List[float] — annual maximum flood levels.

        Returns
        -------
        dict with keys: gumbel_mu, gumbel_beta, 100yr_level, extreme_score, nuh_score
        """
        flood_levels: List[float] = inputs.get("flood_levels", [
            1.2, 1.5, 2.0, 1.8, 2.5, 1.3, 1.7, 2.2, 1.9, 2.8
        ])

        if len(flood_levels) < 2:
            flood_levels = flood_levels + [flood_levels[0] + 0.1]

        mu, beta = self._fit_gumbel(flood_levels)
        level_100 = self._gumbel_quantile(mu, beta, 100.0)

        mean_fl = sum(flood_levels) / len(flood_levels)
        extreme_score = level_100 / (mean_fl + 1e-9)
        nuh_score = math.tanh(extreme_score / 2.0)

        return {
            "gumbel_mu": mu,
            "gumbel_beta": beta,
            "100yr_level": level_100,
            "extreme_score": extreme_score,
            "nuh_score": nuh_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"flood_levels": [1.0, 1.5, 2.0, 1.8, 2.5, 3.0, 1.3, 1.7, 2.2, 1.9]})
        checks.append({
            "name": "beta_positive",
            "passed": r["gumbel_beta"] > 0,
            "detail": "Gumbel beta (scale) must be positive",
        })
        checks.append({
            "name": "100yr_exceeds_mean",
            "passed": r["100yr_level"] > sum([1.0, 1.5, 2.0, 1.8, 2.5, 3.0, 1.3, 1.7, 2.2, 1.9]) / 10,
            "detail": "100-year level should exceed mean flood",
        })
        checks.append({
            "name": "nuh_score_range",
            "passed": 0.0 <= r["nuh_score"] <= 1.0,
            "detail": "Nuh score is in [0, 1]",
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

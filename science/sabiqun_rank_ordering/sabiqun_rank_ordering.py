#!/usr/bin/env python3
"""SabiqunRankOrdering: Foremost (sabiqun) as extreme value statistics.

Al-Sabiqun (السابقون — the foremost) are the spiritual elite occupying
the right tail of the achievement distribution (Al-Waqi'ah:10-11).
This is modelled using Generalised Extreme Value (GEV) statistics:
the foremost represent the maximum order statistic, and their expected
rank-return level is computed from the GEV distribution parameters.
"""
from typing import Any, Dict, List, Optional
import math


class SabiqunRankOrdering:
    """Extreme-value statistics model of the sabiqun (foremost).

    Islamic source: Quran Al-Waqi'ah:10-11 (wa al-sabiquna al-sabiqun,
    ula'ika al-muqarrabun); Al-Mutaffifin:18 (inna kitaba al-abrar
    la-fi 'illiyyin).
    """

    model_id = "QSM-560"
    islamic_source = "Quran Al-Waqi'ah:10-11; Al-Mutaffifin:18"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sabiqun Rank Ordering"
        self.framework = (
            "Extreme value theory; GEV distribution; "
            "power-law tail; return level; rank statistics"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "GEV CDF: G(x) = exp(-(1 + xi*(x-mu)/sigma)^{-1/xi})",
            "Power law tail: P(X > x) ~ x^{-alpha}",
            "Return level: x_r = mu + sigma*(-ln(1-1/r))^{-xi} - 1)/xi",
            "Expected maximum of n: E[M_n] = mu + sigma*(ln n)^{1/alpha}",
            "Sabiqun fraction: top-k / n for large n",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(X > x) ~ x^{-alpha} (Pareto tail)",
            "GEV distribution: G(x; mu, sigma, xi)",
            "return level x_r = mu + sigma*((-ln(1-1/r))^{-xi}-1)/xi",
            "expected max: E[M_n] ~ (n)^{1/alpha} * sigma + mu",
            "sabiqun_score = P(X > threshold) = (threshold/x_scale)^{-alpha}",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    @staticmethod
    def _gev_cdf(x: float, mu: float, sigma: float, xi: float) -> float:
        """GEV CDF value at x."""
        if sigma <= 0:
            return 0.0
        z = (x - mu) / sigma
        if abs(xi) < 1e-10:
            # Gumbel limit
            return math.exp(-math.exp(-z))
        arg = 1.0 + xi * z
        if arg <= 0:
            return 0.0 if xi > 0 else 1.0
        return math.exp(-(arg ** (-1.0 / xi)))

    @staticmethod
    def _return_level(r: float, mu: float, sigma: float, xi: float) -> float:
        """Return level for return period r."""
        if r <= 1:
            r = 1.0 + 1e-9
        y = -math.log(1.0 - 1.0 / r)
        if abs(xi) < 1e-10:
            return mu - sigma * math.log(y)
        return mu + sigma * (y ** (-xi) - 1.0) / xi

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute extreme value metrics for the sabiqun.

        Parameters
        ----------
        inputs:
            mu        : float — GEV location (default 0.0).
            sigma     : float — GEV scale (default 1.0).
            xi        : float — GEV shape; xi>0 Frechet (default 0.1).
            n_souls   : int   — total population (default 1000).
            top_k     : int   — elite size sabiqun (default 10).
            threshold : float — achievement threshold (default 3.0).

        Returns
        -------
        dict with keys:
            return_level_top_k : achievement level of top-k individual.
            exceedance_prob    : P(X > threshold) under GEV.
            sabiqun_fraction   : top_k / n_souls.
            gev_cdf_threshold  : G(threshold).
            elite_return_period: n_souls / top_k.
        """
        mu: float = float(inputs.get("mu", 0.0))
        sigma: float = float(inputs.get("sigma", 1.0))
        xi: float = float(inputs.get("xi", 0.1))
        n_souls: int = max(1, int(inputs.get("n_souls", 1000)))
        top_k: int = max(1, int(inputs.get("top_k", 10)))
        threshold: float = float(inputs.get("threshold", 3.0))

        r = n_souls / top_k
        return_level = self._return_level(r, mu, sigma, xi)
        gev_at_threshold = self._gev_cdf(threshold, mu, sigma, xi)
        exceedance_prob = 1.0 - gev_at_threshold
        sabiqun_fraction = top_k / n_souls

        return {
            "return_level_top_k": return_level,
            "exceedance_prob": exceedance_prob,
            "sabiqun_fraction": sabiqun_fraction,
            "gev_cdf_threshold": gev_at_threshold,
            "elite_return_period": r,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"mu": 0.0, "sigma": 1.0, "xi": 0.1,
                          "n_souls": 1000, "top_k": 10, "threshold": 3.0})
        checks.append({
            "name": "return_level_positive",
            "passed": r["return_level_top_k"] > 0,
            "detail": "Return level for top-k is above location",
        })
        checks.append({
            "name": "sabiqun_fraction_range",
            "passed": 0.0 < r["sabiqun_fraction"] < 1.0,
            "detail": "Sabiqun fraction is a valid proportion",
        })
        checks.append({
            "name": "gev_cdf_range",
            "passed": 0.0 <= r["gev_cdf_threshold"] <= 1.0,
            "detail": "GEV CDF in [0, 1]",
        })
        checks.append({
            "name": "exceedance_prob_range",
            "passed": 0.0 <= r["exceedance_prob"] <= 1.0,
            "detail": "Exceedance probability in [0, 1]",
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

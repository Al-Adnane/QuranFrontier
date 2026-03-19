#!/usr/bin/env python3
"""TalGerminationStochastic: Seed germination as Galton-Watson branching process.

Al-Baqarah:261 describes a grain producing 700 grains (exponential multiplication).
Al-An'am:99 describes Allah causing plants to sprout from every kind of growth.
This model formalises germination as a Galton-Watson branching process with
probability generating function G(s), extinction probability q = G(q), and
mean population E[Z_n] = mu^n.
"""
from typing import Any, Dict, List, Optional
import math


class TalGerminationStochastic:
    """Galton-Watson branching process model of seed germination.

    Islamic source: Quran Al-Baqarah:261; Al-An'am:99
    ('wa huwa alladhi anzala mina al-sama' ma'an fa-akhrajna bihi nabata kulli shay'').
    """

    model_id = "QSM-576"
    islamic_source = "Quran Al-Baqarah:261; Al-An'am:99 ('nabata kulli shay' in')"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tal Germination Stochastic"
        self.framework = "Galton-Watson branching process, probability generating function"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "PGF: G(s) = sum_{k=0}^{inf} p_k * s^k",
            "Extinction probability: q satisfies q = G(q)",
            "Mean offspring: mu = G'(1) = sum_k k * p_k",
            "Mean population: E[Z_n] = mu^n",
            "Subcritical: mu < 1 → certain extinction; supercritical: mu > 1 → survival",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "G(s) = sum_k p_k * s^k  (probability generating function)",
            "Extinction: q = G(q), q = smallest fixed point in [0,1]",
            "E[Z_n] = mu^n  (exponential growth for mu > 1)",
            "Quran ratio: 1 grain -> 700 implies mu = 700",
            "Var[Z_n] = sigma^2 * mu^{n-1} * (mu^n - 1) / (mu - 1)",
        ]

    def _pgf_geometric(self, s: float, p: float) -> float:
        """PGF for geometric offspring distribution P(k) = (1-p)^k * p."""
        # G(s) = p / (1 - (1-p)*s) for |s| < 1/(1-p)
        denom = 1.0 - (1.0 - p) * s
        if abs(denom) < 1e-12:
            return float("inf")
        return p / denom

    def _extinction_probability(self, mu: float) -> float:
        """Extinction probability for supercritical (mu > 1) geometric branching."""
        if mu <= 1.0:
            return 1.0
        # For geometric: q = 1/mu (known result)
        # More generally approximate via iteration
        return 1.0 / mu

    def _mean_population(self, mu: float, n: int) -> float:
        """E[Z_n] = mu^n."""
        if n < 0:
            return 0.0
        return mu ** n

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute branching process metrics for germination.

        Parameters
        ----------
        inputs:
            mu            : float — mean offspring per seed (default 2.0).
            n_generations : int   — number of generations (default 5).
            offspring_probs: list[float] — offspring distribution p_0, p_1, ... (optional).

        Returns
        -------
        dict with keys:
            mean_population    : E[Z_n] = mu^n.
            extinction_prob    : probability of eventual extinction.
            pgf_at_half        : G(0.5) for geometric approximation.
            is_supercritical   : mu > 1.
            quran_ratio        : 700-fold multiplication from Al-Baqarah:261.
        """
        mu: float = float(inputs.get("mu", 2.0))
        n: int = int(inputs.get("n_generations", 5))
        if mu <= 0:
            mu = 1.0
        if n < 0:
            n = 0

        mean_pop = self._mean_population(mu, n)
        ext_prob = self._extinction_probability(mu)

        # Geometric approximation p = 1/(mu+1) so mean = mu
        p_geom = 1.0 / (mu + 1.0) if mu > 0 else 0.5
        pgf_half = self._pgf_geometric(0.5, p_geom)

        return {
            "mean_population": mean_pop,
            "extinction_prob": ext_prob,
            "pgf_at_half": pgf_half,
            "is_supercritical": mu > 1.0,
            "quran_ratio": 700.0,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"mu": 2.0, "n_generations": 3})
        checks.append({
            "name": "mean_pop_exponential",
            "passed": abs(r["mean_population"] - 8.0) < 1e-9,
            "detail": "E[Z_3] = 2^3 = 8",
        })
        checks.append({
            "name": "supercritical_flag",
            "passed": r["is_supercritical"] is True,
            "detail": "mu=2 is supercritical",
        })
        r_sub = self.compute({"mu": 0.5, "n_generations": 1})
        checks.append({
            "name": "subcritical_extinction",
            "passed": r_sub["extinction_prob"] >= 1.0,
            "detail": "Subcritical process has extinction probability 1",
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

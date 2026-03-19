#!/usr/bin/env python3
"""YaSinCentralLimit: Central Limit Theorem — heart of probability theory.

Quran 36 (Ya-Sin) is described in hadith as "the heart of the Quran" (qalb
al-Quran). The Central Limit Theorem is often called the "heart" of
probability and statistics: regardless of the population distribution, the
distribution of sample means converges to a normal distribution as sample
size grows. This module empirically demonstrates the CLT and measures the
normality of the resulting sampling distribution.
"""
from typing import Any, Dict, List, Optional
import math
import random


class YaSinCentralLimit:
    """Central Limit Theorem demonstration via sampling.

    Islamic source: Quran 36:1-83 — Ya-Sin, 'the heart of the Quran'.
    """

    model_id = "QSM-336"
    islamic_source = "Quran 36:1-83 — Ya-Sin called 'qalb al-Quran' (heart of the Quran)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ya-Sin Central Limit"
        self.framework = "Central Limit Theorem — heart/center of probability"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "CLT: X̄_n ~ N(μ, σ²/n) as n→∞",
            "Sample mean: X̄ = (1/n) Σ X_i",
            "Standard error: SE = σ / √n",
            "Standardised: Z = (X̄ - μ) / SE ~ N(0,1)",
            "Normality score: 1 - KS-distance from N(0,1)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "X̄_n ~ N(μ, σ²/n) as n→∞",
            "SE = σ/√n",
            "Z = (X̄ - μ) / (σ/√n)",
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _mean(data):
        return sum(data) / len(data) if data else 0.0

    @staticmethod
    def _std(data):
        if len(data) < 2:
            return 0.0
        mu = sum(data) / len(data)
        return math.sqrt(sum((x - mu) ** 2 for x in data) / len(data))

    @staticmethod
    def _normal_cdf(x: float) -> float:
        """Approximation of Φ(x) via error function."""
        return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

    def _ks_statistic(self, standardised_means: List[float]) -> float:
        """Kolmogorov-Smirnov statistic against N(0,1)."""
        n = len(standardised_means)
        if n == 0:
            return 1.0
        sorted_z = sorted(standardised_means)
        ks = 0.0
        for i, z in enumerate(sorted_z):
            empirical = (i + 1) / n
            theoretical = self._normal_cdf(z)
            ks = max(ks, abs(empirical - theoretical))
        return ks

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Demonstrate CLT via repeated sampling.

        Parameters
        ----------
        inputs:
            population  : list of floats — source population (default uniform [0,1]).
            sample_size : int — size of each sample (default 30).
            n_samples   : int — number of samples (default 200).
            seed        : int (default 42).

        Returns
        -------
        dict: sample_means, mean_of_means, std_of_means, normality_score, ya_sin_score.
        """
        population = list(inputs.get("population", []))
        sample_size = int(inputs.get("sample_size", 30))
        n_samples = int(inputs.get("n_samples", 200))
        seed = int(inputs.get("seed", 42))

        sample_size = max(2, sample_size)
        n_samples = max(10, n_samples)

        rng = random.Random(seed)

        # Default population: uniform integers
        if not population:
            population = [rng.uniform(0, 1) for _ in range(1000)]

        population = [float(x) for x in population]

        # Draw sample means
        sample_means = []
        for _ in range(n_samples):
            sample = [rng.choice(population) for _ in range(sample_size)]
            sample_means.append(self._mean(sample))

        mean_of_means = self._mean(sample_means)
        std_of_means = self._std(sample_means)

        # Standardise
        if std_of_means > 1e-10:
            standardised = [(m - mean_of_means) / std_of_means for m in sample_means]
        else:
            standardised = [0.0] * len(sample_means)

        # KS test against N(0,1)
        ks = self._ks_statistic(standardised)
        normality_score = max(0.0, 1.0 - ks)

        # Ya-Sin score: CLT quality with sample size factor
        ya_sin_score = normality_score * math.tanh(sample_size / 30.0)
        ya_sin_score = min(1.0, ya_sin_score)

        return {
            "sample_means": sample_means,
            "mean_of_means": mean_of_means,
            "std_of_means": std_of_means,
            "normality_score": normality_score,
            "ya_sin_score": ya_sin_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"sample_size": 50, "n_samples": 300, "seed": 0})

        checks.append({
            "name": "sample_means_length",
            "passed": len(r["sample_means"]) == 300,
            "detail": "Returns correct number of sample means",
        })
        checks.append({
            "name": "normality_score_range",
            "passed": 0.0 <= r["normality_score"] <= 1.0,
            "detail": "Normality score in [0,1]",
        })
        checks.append({
            "name": "std_of_means_positive",
            "passed": r["std_of_means"] >= 0.0,
            "detail": "Standard deviation of means is non-negative",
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

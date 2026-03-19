#!/usr/bin/env python3
"""AlImranLineageBranching: Galton-Watson branching process for lineage continuation.

The lineage of Imran — through Maryam and Isa (peace be upon them) — represents
a divine continuation against probabilistic odds. This model uses the Galton-Watson
branching process to compute extinction probability and expected population size
across generations.
"""
from typing import Any, Dict, List, Optional
import math


class AlImranLineageBranching:
    """Galton-Watson branching process for genealogical analysis.

    Islamic source: Quran 3:33-37, lineage of Imran, Maryam, Isa.
    """

    model_id = "QSM-303"
    islamic_source = "Quran 3:33-37, lineage of Imran, Maryam, Isa"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Imran Lineage Branching"
        self.framework = "Galton-Watson branching process, genealogical tree"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Offspring distribution: {p_k} where p_k = P(offspring = k)",
            "Probability generating function: G(s) = sum_k p_k * s^k",
            "Extinction probability: smallest non-negative root of G(p) = p",
            "Mean offspring: μ = G'(1) = sum_k k*p_k",
            "Expected size at generation n: E[Z_n] = μ^n",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "G(s) = sum_{k=0}^{inf} p_k * s^k  (probability generating function)",
            "p_ext = G(p_ext)  (fixed-point equation for extinction)",
            "E[Z_n] = mu^n  (expected population at generation n)",
            "lineage_score = 1 - p_ext if mu > 1 else mu / (1 + mu)",
        ]

    def _pgf(self, s: float, probs: List[float]) -> float:
        """Evaluate probability generating function G(s) = sum_k p_k * s^k."""
        result = 0.0
        for k, p in enumerate(probs):
            result += p * (s ** k)
        return result

    def _extinction_probability(self, probs: List[float]) -> float:
        """Find smallest non-negative fixed point of G(s) = s by iteration."""
        mean = sum(k * p for k, p in enumerate(probs))
        if mean <= 1.0:
            # Subcritical or critical: extinction certain (or near 1)
            return 1.0

        # Supercritical: iterate s_{n+1} = G(s_n) starting from s=0
        s = 0.0
        for _ in range(1000):
            s_new = self._pgf(s, probs)
            if abs(s_new - s) < 1e-12:
                break
            s = s_new
        return min(1.0, max(0.0, s))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute branching process statistics.

        Parameters
        ----------
        inputs:
            generations   : int        — number of generations to project (default 5).
            offspring_probs: list[float] — probability of 0,1,2,... offspring (default [0.1,0.4,0.3,0.2]).

        Returns
        -------
        dict with keys:
            extinction_prob    : float — probability lineage goes extinct.
            mean_offspring     : float — mean number of offspring per individual.
            expected_size_gen_n: float — expected population at generation n.
            lineage_score      : float — survival/continuation measure [0,1].
        """
        generations: int = int(inputs.get("generations", 5))
        offspring_probs: List[float] = inputs.get("offspring_probs", [0.1, 0.4, 0.3, 0.2])

        # Normalise
        total = sum(offspring_probs)
        if total <= 0:
            offspring_probs = [0.3, 0.4, 0.3]
            total = 1.0
        offspring_probs = [p / total for p in offspring_probs]

        mean_offspring = sum(k * p for k, p in enumerate(offspring_probs))
        extinction_prob = self._extinction_probability(offspring_probs)

        expected_size = mean_offspring ** generations if generations >= 0 else 1.0

        # Lineage score: higher when lineage likely survives
        if mean_offspring > 1.0:
            lineage_score = min(1.0, (1.0 - extinction_prob) * math.log1p(mean_offspring))
        else:
            lineage_score = mean_offspring / (1.0 + mean_offspring)

        return {
            "extinction_prob": extinction_prob,
            "mean_offspring": mean_offspring,
            "expected_size_gen_n": expected_size,
            "lineage_score": lineage_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_super = self.compute({"generations": 5, "offspring_probs": [0.1, 0.2, 0.7]})
        r_sub = self.compute({"generations": 5, "offspring_probs": [0.7, 0.2, 0.1]})

        checks.append({
            "name": "supercritical_lower_extinction",
            "passed": r_super["extinction_prob"] < r_sub["extinction_prob"],
            "detail": "Supercritical process has lower extinction probability",
        })
        checks.append({
            "name": "mean_offspring_positive",
            "passed": r_super["mean_offspring"] > 0,
            "detail": "Mean offspring is positive",
        })
        checks.append({
            "name": "lineage_score_range",
            "passed": 0.0 <= r_super["lineage_score"] <= 1.0,
            "detail": "Lineage score is in [0,1]",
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

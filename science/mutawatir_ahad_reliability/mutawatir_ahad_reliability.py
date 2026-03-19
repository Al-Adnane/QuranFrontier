#!/usr/bin/env python3
"""MutawatirAhadReliability: Hadith transmission reliability via Byzantine fault tolerance.

Mutawatir (متواتر) — mass-transmitted hadith reported by so many chains it
cannot be fabricated — corresponds to Byzantine fault-tolerant consensus.
Ahad (آحاد) — single-chain narration — corresponds to a single point of
failure. The reliability threshold is 2/3+1 of chains being correct.
"""
import math
from typing import Any, Dict, List, Optional


def _binomial_coeff(n: int, k: int) -> int:
    """Compute C(n,k) iteratively."""
    if k < 0 or k > n:
        return 0
    if k == 0 or k == n:
        return 1
    k = min(k, n - k)
    result = 1
    for i in range(k):
        result = result * (n - i) // (i + 1)
    return result


def _binomial_prob(n: int, k: int, p: float) -> float:
    """P(X=k) for X ~ Binomial(n,p)."""
    return _binomial_coeff(n, k) * (p ** k) * ((1 - p) ** (n - k))


class MutawatirAhadReliability:
    """Byzantine fault tolerance model of hadith transmission reliability.

    Islamic source: Hadith sciences — mutawatir (mass transmission with
    impossibility of fabrication) vs ahad (single chain, requires evaluation
    of narrator reliability).
    """

    model_id = "QSM-447"
    islamic_source = (
        "Hadith sciences — mutawatir (mass transmission) vs ahad "
        "(single chain): information redundancy and Byzantine fault tolerance"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    MUTAWATIR_THRESHOLD = 2.0 / 3.0  # Byzantine: 2/3 must be correct

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mutawatir Ahad Reliability"
        self.framework = "Information redundancy, Byzantine fault tolerance"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Binomial reliability: P(k correct of n) = C(n,k)*p^k*(1-p)^{n-k}",
            "Mutawatir threshold: at least ⌈2n/3⌉ + 1 correct chains",
            "Byzantine fault tolerance: f < n/3 faulty narrators",
            "Reliability: R(n,p) = P(X ≥ 2n/3)",
            "Min mutawatir chains: smallest n such that R(n,p) > 0.999",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(k of n correct) = C(n,k)*p^k*(1-p)^{n-k}",
            "R(n,p) = Σ_{k=⌈2n/3⌉}^{n} C(n,k)*p^k*(1-p)^{n-k}",
            "mutawatir threshold: R(n,p) > 0.999",
            "min_chains: min n such that R(n,p) > 0.999",
            "mutawatir_score = R(n_chains, p)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute mutawatir reliability via Byzantine fault tolerance.

        Parameters
        ----------
        inputs:
            n_chains             : int — number of transmission chains
            individual_reliability: float — probability each chain is correct

        Returns
        -------
        dict with keys:
            mutawatir_probability   : float — P(≥ 2/3 chains correct)
            min_chains_for_mutawatir: int — min n for P > 0.999
            reliability             : float — same as mutawatir_probability
            mutawatir_score         : float
        """
        n_chains: int = int(inputs.get("n_chains", 10))
        p: float = float(inputs.get("individual_reliability", 0.9))

        n_chains = max(1, n_chains)
        p = max(0.0, min(1.0, p))

        # Threshold: need at least ceil(2n/3) correct
        threshold_k = math.ceil(2 * n_chains / 3)

        # P(X >= threshold_k) where X ~ Binomial(n_chains, p)
        mutawatir_prob = sum(
            _binomial_prob(n_chains, k, p)
            for k in range(threshold_k, n_chains + 1)
        )

        # Find minimum n for mutawatir (P > 0.999)
        min_n = n_chains
        for n in range(1, 50):
            tk = math.ceil(2 * n / 3)
            prob_n = sum(_binomial_prob(n, k, p) for k in range(tk, n + 1))
            if prob_n > 0.999:
                min_n = n
                break

        mutawatir_score = mutawatir_prob

        return {
            "mutawatir_probability": mutawatir_prob,
            "min_chains_for_mutawatir": min_n,
            "reliability": mutawatir_prob,
            "mutawatir_score": mutawatir_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: more chains → higher reliability
        r1 = self.compute({"n_chains": 3, "individual_reliability": 0.8})
        r2 = self.compute({"n_chains": 20, "individual_reliability": 0.8})
        checks.append({
            "name": "more_chains_higher_reliability",
            "passed": r2["mutawatir_probability"] >= r1["mutawatir_probability"],
            "detail": "More transmission chains yield higher reliability",
        })

        # Check 2: perfect reliability → probability = 1
        r3 = self.compute({"n_chains": 5, "individual_reliability": 1.0})
        checks.append({
            "name": "perfect_reliability",
            "passed": abs(r3["mutawatir_probability"] - 1.0) < 1e-9,
            "detail": "Perfect narrators yield P=1",
        })

        # Check 3: score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r1["mutawatir_score"] <= 1.0,
            "detail": "Mutawatir score in valid range",
        })

        # Check 4: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Hadith" in self.islamic_source,
            "detail": "Hadith sciences grounding declared",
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

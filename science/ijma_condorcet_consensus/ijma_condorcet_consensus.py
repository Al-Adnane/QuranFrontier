#!/usr/bin/env python3
"""IjmaCondorcetConsensus: Scholarly consensus accuracy via Condorcet jury theorem.

Ijma (إجماع) is the unanimous agreement of Islamic scholars on a ruling. This
module formalises the epistemic power of consensus using the Condorcet Jury
Theorem: when individual scholars are more likely than not to be correct, the
probability that the majority reaches the correct decision increases toward
certainty as the number of scholars grows.
"""
from typing import Any, Dict, List, Optional
import math


class IjmaCondorcetConsensus:
    """Collective decision accuracy model based on Condorcet jury theorem.

    Islamic source: Hadith — "My ummah will never agree on an error."
    (Ibn Majah 3950, widely cited as foundation of ijma)
    """

    model_id = "QSM-242"
    islamic_source = (
        "Hadith — 'My ummah will never agree on an error' "
        "(Ibn Majah 3950; scholarly consensus — ijma)"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ijma Condorcet Consensus"
        self.framework = (
            "Condorcet jury theorem, majority voting accuracy, "
            "binomial probability aggregation"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Condorcet majority probability: P = Σ_{k>n/2} C(n,k)·p^k·(1-p)^{n-k}",
            "Binomial coefficient: C(n,k) = n! / (k! · (n-k)!)",
            "Unanimity probability: P_u = p^n",
            "Consensus threshold: ceil((n+1)/2) votes needed for majority",
            "Ijma score: tanh(group_accuracy)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(majority correct) = Σ_{k=ceil(n/2+0.5)}^{n} C(n,k)·p^k·(1-p)^{n-k}",
            "unanimity_prob = p^n",
            "consensus_threshold = ceil((n + 1) / 2)",
            "group_accuracy approaches 1 as n→∞ when p > 0.5",
            "ijma_score = tanh(group_accuracy)",
        ]

    @staticmethod
    def _comb(n: int, k: int) -> int:
        """Binomial coefficient C(n, k) using stdlib math."""
        return math.comb(n, k)

    def _condorcet_probability(self, n: int, p: float) -> float:
        """P(strict majority correct) = Σ_{k > n/2} C(n,k)·p^k·(1-p)^{n-k}."""
        q = 1.0 - p
        threshold = n // 2 + 1  # smallest k that constitutes a majority
        total = 0.0
        for k in range(threshold, n + 1):
            total += self._comb(n, k) * (p ** k) * (q ** (n - k))
        return total

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute group decision accuracy via Condorcet jury theorem.

        Parameters
        ----------
        inputs:
            n_scholars          : int   — number of independent scholars.
            individual_accuracy : float — probability each scholar is correct (0–1).
            n_opinions          : int   — number of distinct opinions considered.

        Returns
        -------
        dict with keys:
            group_accuracy       : P(majority correct).
            condorcet_probability: same as group_accuracy (alias).
            consensus_threshold  : minimum votes needed for majority.
            unanimity_prob       : probability all scholars agree correctly.
            ijma_score           : tanh(group_accuracy).
        """
        n_scholars: int = max(1, int(inputs.get("n_scholars", 10)))
        individual_accuracy: float = float(inputs.get("individual_accuracy", 0.7))
        n_opinions: int = max(1, int(inputs.get("n_opinions", 2)))

        # Clamp accuracy to valid probability range
        individual_accuracy = max(0.0, min(1.0, individual_accuracy))

        group_accuracy = self._condorcet_probability(n_scholars, individual_accuracy)
        condorcet_probability = group_accuracy
        consensus_threshold = n_scholars // 2 + 1
        unanimity_prob = individual_accuracy ** n_scholars

        ijma_score = math.tanh(group_accuracy)

        return {
            "group_accuracy": group_accuracy,
            "condorcet_probability": condorcet_probability,
            "consensus_threshold": consensus_threshold,
            "unanimity_prob": unanimity_prob,
            "ijma_score": ijma_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: group_accuracy > individual_accuracy when p > 0.5 and n > 1
        r1 = self.compute({"n_scholars": 11, "individual_accuracy": 0.7, "n_opinions": 2})
        checks.append({
            "name": "group_beats_individual",
            "passed": r1["group_accuracy"] > 0.7,
            "detail": "Group accuracy exceeds individual accuracy when p > 0.5",
        })

        # Check 2: larger group → higher accuracy (Condorcet monotonicity)
        r_small = self.compute({"n_scholars": 5, "individual_accuracy": 0.7})
        r_large = self.compute({"n_scholars": 21, "individual_accuracy": 0.7})
        checks.append({
            "name": "condorcet_monotone",
            "passed": r_large["group_accuracy"] > r_small["group_accuracy"],
            "detail": "More scholars increases collective accuracy",
        })

        # Check 3: p=0.5 gives group_accuracy ≈ 0.5
        r_half = self.compute({"n_scholars": 11, "individual_accuracy": 0.5})
        checks.append({
            "name": "random_chance_half",
            "passed": abs(r_half["group_accuracy"] - 0.5) < 0.05,
            "detail": "Random individual accuracy yields ~0.5 group accuracy",
        })

        # Check 4: ijma_score in [0, 1)
        checks.append({
            "name": "ijma_score_range",
            "passed": 0.0 <= r1["ijma_score"] < 1.0,
            "detail": "ijma_score is a valid tanh-bounded measure",
        })

        # Check 5: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "ummah" in self.islamic_source,
            "detail": "Hadith grounding is declared",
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

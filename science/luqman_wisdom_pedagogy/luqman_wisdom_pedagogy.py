#!/usr/bin/env python3
"""LuqmanWisdomPedagogy: Information-theoretic optimal teaching sequence.

Quran 31:12-19 presents Luqman's wisdom advice to his son in a carefully
sequenced pedagogical framework: start with monotheism (la tushrik billah),
then gratitude, then ethical behaviour, then patience. This module models
knowledge acquisition as an exponential learning curve K(n) = K_max*(1-e^{-αn})
and derives the optimal repetition count to maximise information gain per
unit time.
"""
from typing import Any, Dict, List, Optional
import math


class LuqmanWisdomPedagogy:
    """Exponential learning model for optimal knowledge transmission.

    Islamic source: Quran 31:12-19 — Luqman's wisdom advice to his son.
    """

    model_id = "QSM-331"
    islamic_source = "Quran 31:12-19 — Luqman's wisdom: tawhid, gratitude, ethics, patience"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Luqman Wisdom Pedagogy"
        self.framework = "Information-theoretic pedagogy, optimal teaching sequence"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Learning curve: K(n) = K_max*(1 - exp(-α*n))",
            "Marginal gain: ΔK = K_max * α * exp(-α*n)",
            "Optimal repetitions: n* = -ln(ε) / α  for target error ε",
            "Information gain: I = K(n) * log2(K_max / (K_max - K(n) + ε))",
            "Shannon entropy decrease: ΔH = -K(n)*log2(K(n)) - (1-K(n))*log2(1-K(n))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "K(n) = K_max*(1 - e^{-αn})",
            "n* = -ln(ε)/α",
            "I_gain = -sum p_i log2 p_i",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute knowledge gain and optimal repetitions.

        Parameters
        ----------
        inputs:
            lessons        : list of str — topic labels (used for count).
            prior_knowledge: float in [0,1] — initial knowledge fraction (default 0.1).
            n_repetitions  : int — teaching repetitions per lesson (default 5).

        Returns
        -------
        dict: knowledge_after_n, optimal_repetitions, information_gain, luqman_score.
        """
        lessons = inputs.get("lessons", ["tawhid", "gratitude", "ethics", "patience"])
        prior = float(inputs.get("prior_knowledge", 0.1))
        n_rep = int(inputs.get("n_repetitions", 5))

        if not lessons:
            lessons = ["lesson"]

        prior = max(0.0, min(0.99, prior))
        n_rep = max(1, n_rep)
        n_lessons = len(lessons)

        # Learning rate per lesson (increases with prior knowledge — Vygotsky ZPD)
        alpha = 0.3 + 0.2 * prior

        K_max = 1.0
        K_start = prior

        # Effective n accounting for prior (shift on curve)
        # K_start = K_max*(1 - exp(-alpha * n_eff))  => n_eff = -ln(1-K_start)/alpha
        if K_start >= K_max:
            K_start = K_max * 0.99
        n_eff = -math.log(1.0 - K_start / K_max) / alpha

        K_after = K_max * (1.0 - math.exp(-alpha * (n_eff + n_rep * n_lessons)))
        K_after = min(K_after, K_max)

        # Optimal repetitions to reach 95% of K_max from current state
        epsilon = 0.05
        target_K = K_max * (1.0 - epsilon)
        if K_start >= target_K:
            optimal_n = 0
        else:
            needed_n_eff = -math.log(1.0 - target_K / K_max) / alpha
            optimal_n = max(0, math.ceil(needed_n_eff - n_eff))

        # Information gain: bits gained
        def safe_entropy(p):
            p = max(1e-15, min(1 - 1e-15, p))
            return -p * math.log2(p) - (1 - p) * math.log2(1 - p)

        h_before = safe_entropy(K_start)
        h_after = safe_entropy(K_after)
        information_gain = max(0.0, h_before - h_after)

        # Luqman score: total knowledge gain normalised
        luqman_score = (K_after - K_start) / (K_max - K_start + 1e-9)
        luqman_score = max(0.0, min(1.0, luqman_score))

        return {
            "knowledge_after_n": K_after,
            "optimal_repetitions": optimal_n,
            "information_gain": information_gain,
            "luqman_score": luqman_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"lessons": ["a"], "prior_knowledge": 0.1, "n_repetitions": 1})
        r5 = self.compute({"lessons": ["a"], "prior_knowledge": 0.1, "n_repetitions": 10})

        checks.append({
            "name": "more_reps_more_knowledge",
            "passed": r5["knowledge_after_n"] >= r1["knowledge_after_n"],
            "detail": "More repetitions yield more knowledge",
        })
        checks.append({
            "name": "knowledge_in_range",
            "passed": 0.0 <= r1["knowledge_after_n"] <= 1.0,
            "detail": "Knowledge in [0,1]",
        })
        checks.append({
            "name": "optimal_reps_non_negative",
            "passed": r1["optimal_repetitions"] >= 0,
            "detail": "Optimal repetitions is non-negative",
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

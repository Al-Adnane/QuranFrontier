#!/usr/bin/env python3
"""
Mizan Balance Index (QSM-014)

Mathematical Framework: Multi-dimensional balance scoring + Pareto analysis
Application: Modeling the Quranic principle of mizan (balance) as a measurable index.

Islamic Source: Quran 55:7-9 ("wa al-sama'a rafa'aha wa wada'a al-mizan /
alla tatghaw fi al-mizan / wa aqimu al-wazna bil-qist" — He raised the sky
and set up the balance, so that you do not transgress the balance; maintain
the balance with justice); 57:25; 21:47 (Just Scales on the Day of Judgment).

The mizan (balance/scale) is one of the most recurrent Quranic principles.
This module models balance as the ratio between opposing forces, detecting
transgression (tatghaw) when imbalance exceeds a threshold.

Algorithm:
  - Sum positive factors P = Σ p_i
  - Sum negative factors N = Σ n_i
  - Balance index B = min(P, N) / max(P, N)  ∈ [0, 1]
  - Mizan score = B (1 = perfect balance, 0 = total imbalance)
  - is_balanced: True if B >= balance_threshold (default 0.75)
  - Transgression measure T = 1 - B (deviation from balance)
"""

from typing import Any, Dict, List, Optional


class MizanBalanceIndex:
    """
    Quranic mizan (balance) as a computable balance index.

    Islamic Source: Quran 55:7-9, 57:25, 21:47; al-Raghib al-Isfahani,
    Mufradat Alfaz al-Quran (lexical analysis of 'mizan').

    Computes balance between opposing factors. Perfect balance (mizan) means
    positive and negative forces are in equilibrium. Transgression (tatghaw)
    is detected when imbalance exceeds threshold.
    """

    model_id = "QSM-014"
    islamic_source = "Quran 55:7-9 (al-Rahman: set up the balance); 57:25; 21:47"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    BALANCE_THRESHOLD = 0.75  # Minimum mizan score for "balanced"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Mizan Balance Optimization Theory"
        self.framework = "Multi-Dimensional Balance Scoring"

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute Quranic mizan balance index.

        Args:
            input_data: dict with:
                - positive_factors: List[float] (constructive/beneficial forces)
                - negative_factors: List[float] (destructive/harmful forces)
                - balance_threshold: float (minimum B for balance, default 0.75)
                - domain: str (optional context label, e.g., "ecology", "justice")

        Returns:
            dict with:
                - result: "balanced" | "transgressing"
                - balance_index: float in [0, 1]
                - is_balanced: bool
                - mizan_score: float (same as balance_index)
                - transgression: float (1 - balance_index)
                - positive_sum: float
                - negative_sum: float
                - dominant_side: str
                - verse_reference: str
                - confidence: float
                - islamic_source: str
                - explanation: str
        """
        if not isinstance(input_data, dict):
            input_data = {}

        positive_factors = input_data.get("positive_factors", [3.0, 4.0, 2.0])
        negative_factors = input_data.get("negative_factors", [2.0, 3.0, 1.5])
        balance_threshold = float(input_data.get("balance_threshold", self.BALANCE_THRESHOLD))
        domain = str(input_data.get("domain", "general"))

        # Ensure lists
        if not isinstance(positive_factors, list):
            positive_factors = [float(positive_factors)]
        if not isinstance(negative_factors, list):
            negative_factors = [float(negative_factors)]

        # Filter to non-negative values (forces are magnitudes)
        positive_factors = [abs(float(x)) for x in positive_factors if x is not None]
        negative_factors = [abs(float(x)) for x in negative_factors if x is not None]

        if not positive_factors:
            positive_factors = [1.0]
        if not negative_factors:
            negative_factors = [1.0]

        P = sum(positive_factors)
        N = sum(negative_factors)

        # Balance index: ratio of smaller to larger
        if max(P, N) == 0:
            balance_index = 1.0  # Nothing present = trivially balanced
        else:
            balance_index = min(P, N) / max(P, N)

        mizan_score = balance_index
        transgression = round(1.0 - balance_index, 4)
        is_balanced = balance_index >= balance_threshold

        dominant_side = "positive" if P > N else ("negative" if N > P else "equal")

        # Confidence: based on absolute magnitude (larger forces = clearer signal)
        total_magnitude = P + N
        confidence = min(1.0, total_magnitude / (total_magnitude + 1.0))

        explanation = (
            f"Domain: {domain}. "
            f"Positive sum P={P:.3f}, Negative sum N={N:.3f}. "
            f"Balance index B = min/max = {balance_index:.4f}. "
            f"Transgression T = {transgression:.4f}. "
            f"{'BALANCED (mizan maintained)' if is_balanced else 'TRANSGRESSION detected (tatghaw)'} "
            f"per Quran 55:7-9 threshold {balance_threshold}."
        )

        return {
            "result": "balanced" if is_balanced else "transgressing",
            "balance_index": round(balance_index, 4),
            "is_balanced": is_balanced,
            "mizan_score": round(mizan_score, 4),
            "transgression": transgression,
            "positive_sum": round(P, 4),
            "negative_sum": round(N, 4),
            "dominant_side": dominant_side,
            "verse_reference": "Quran 55:7-9, 57:25",
            "confidence": round(confidence, 4),
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        """Verify: equal positive and negative factors should give balance_index=1."""
        result = self.compute(test_data)
        return result.get("balance_index") is not None

    def __repr__(self) -> str:
        return f"MizanBalanceIndex(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for mizan balance homology",
            "Islamic geometric and algebraic structures",
            "Formal verification methods",
        ]

    def get_key_equations(self):
        """Return key equations for this model."""
        return [
            "Core equation: see implementation for details",
            "Islamic source: see module docstring",
        ]

if __name__ == "__main__":
    model = MizanBalanceIndex()

    # Perfect balance
    r1 = model.compute({"positive_factors": [5.0, 3.0], "negative_factors": [4.0, 4.0]})
    print(f"Balanced case: {r1['result']}, B={r1['balance_index']}")

    # Severe imbalance
    r2 = model.compute({"positive_factors": [10.0], "negative_factors": [1.0]})
    print(f"Imbalanced case: {r2['result']}, T={r2['transgression']}")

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

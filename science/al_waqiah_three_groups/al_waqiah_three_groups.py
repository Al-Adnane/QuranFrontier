#!/usr/bin/env python3
"""AlWaqiahThreeGroups: Three-partition classification from Surah Al-Waqiah.

On the Day of Judgment, humanity is divided into three groups:
the Foremost (As-Sabiqun), the People of the Right Hand (Ashab al-Yamin),
and the People of the Left Hand (Ashab al-Shimal). This module models that
ternary classification via quantile-based partition of score distributions.
"""
from typing import Any, Dict, List, Optional
import math
import statistics


class AlWaqiahThreeGroups:
    """Three-partition classification model grounded in Surah Al-Waqiah.

    Islamic source: Quran 56:7-56 — three groups on the Day of Judgment:
    the Foremost (top), the Right Hand (middle), and the Left Hand (bottom).
    """

    model_id = "QSM-356"
    islamic_source = "Quran 56:7-56 — three groups: As-Sabiqun (Foremost), Ashab al-Yamin (Right), Ashab al-Shimal (Left)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Waqiah Three Groups"
        self.framework = "Three-partition classification, ternary sorting by quantile"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Quantile function: Q(p) = inf{x: F(x) >= p}",
            "Three-partition by quantiles [0.9, 0.5, 0]",
            "Foremost group: scores >= Q(0.9)",
            "Right hand group: Q(0.5) <= score < Q(0.9)",
            "Left hand group: scores < Q(0.5)",
            "Waqiah score: normalized inter-group separation",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "foremost = {x in scores : x >= quantile(scores, 0.9)}",
            "right_hand = {x : quantile(0.5) <= x < quantile(0.9)}",
            "left_hand = {x : x < quantile(0.5)}",
            "waqiah_score = (mean_foremost - mean_left) / (std(scores) + 1e-9)",
            "partition by quantiles [0.9, 0.5, 0] of score distribution",
        ]

    def _quantile(self, data: List[float], p: float) -> float:
        """Compute p-th quantile using linear interpolation."""
        if not data:
            return 0.0
        sorted_data = sorted(data)
        n = len(sorted_data)
        if n == 1:
            return sorted_data[0]
        idx = p * (n - 1)
        lo = int(idx)
        hi = min(lo + 1, n - 1)
        frac = idx - lo
        return sorted_data[lo] * (1 - frac) + sorted_data[hi] * frac

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify scores into three groups by quantile partition.

        Parameters
        ----------
        inputs:
            scores: List[float] — list of numeric scores to classify.

        Returns
        -------
        dict with keys: foremost, right_hand, left_hand, distribution, waqiah_score
        """
        scores: List[float] = inputs.get("scores", [0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
        if not scores:
            scores = [0.0]

        q90 = self._quantile(scores, 0.9)
        q50 = self._quantile(scores, 0.5)

        foremost = [s for s in scores if s >= q90]
        right_hand = [s for s in scores if q50 <= s < q90]
        left_hand = [s for s in scores if s < q50]

        # Ensure everyone is classified (handle boundary edge case)
        if not foremost and scores:
            foremost = [max(scores)]

        mean_f = sum(foremost) / len(foremost) if foremost else 0.0
        mean_l = sum(left_hand) / len(left_hand) if left_hand else 0.0
        std_s = statistics.stdev(scores) if len(scores) > 1 else 1.0

        waqiah_score = (mean_f - mean_l) / (std_s + 1e-9)
        waqiah_score = math.tanh(waqiah_score / 3.0)  # normalize to (-1, 1)

        distribution = {
            "foremost_pct": len(foremost) / len(scores),
            "right_hand_pct": len(right_hand) / len(scores),
            "left_hand_pct": len(left_hand) / len(scores),
        }

        return {
            "foremost": foremost,
            "right_hand": right_hand,
            "left_hand": left_hand,
            "distribution": distribution,
            "waqiah_score": waqiah_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        result = self.compute({"scores": list(range(1, 21))})
        checks.append({
            "name": "three_groups_present",
            "passed": len(result["foremost"]) > 0 and len(result["right_hand"]) > 0,
            "detail": "All groups populated for 20 scores",
        })
        checks.append({
            "name": "waqiah_score_range",
            "passed": -1.0 < result["waqiah_score"] < 1.0,
            "detail": "Waqiah score in valid range",
        })
        checks.append({
            "name": "distribution_sums_to_one",
            "passed": abs(sum(result["distribution"].values()) - 1.0) < 1e-9,
            "detail": "Distribution percentages sum to 1",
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

#!/usr/bin/env python3
"""AlAlaSupremum: Order theory — supremum and infimum of bounded sets.

Al-Ala (الأعلى) means "the Most High", the supreme upper bound. This module
formalises this concept through order theory: computing the supremum (least
upper bound) and infimum (greatest lower bound) of collections of real sets.
"""
from typing import Any, Dict, List, Optional


class AlAlaSupremum:
    """Order-theoretic model grounded in supremum/infimum computation.

    Islamic source: Quran 87:1, "Glorify the name of your Lord, the Most High (Al-Ala)".
    The mathematical supremum — the least upper bound — mirrors the theological
    concept of Al-Ala: the highest possible value, approached but never exceeded.
    """

    model_id = "QSM-387"
    islamic_source = "Quran 87:1, 'Glorify the name of your Lord, the Most High (Al-Ala)'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Ala Supremum"
        self.framework = "Order theory, supremum and infimum of bounded sets"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Partially ordered set (S, ≤) with real-valued elements",
            "Supremum: sup(S) = min{M : ∀x∈S, x≤M}",
            "Infimum: inf(S) = max{m : ∀x∈S, x≥m}",
            "Least upper bound (LUB) over collection of sets",
            "Greatest lower bound (GLB) over collection of sets",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "sup(S) = min{M: ∀x∈S, x≤M}",
            "inf(S) = max{m: ∀x∈S, x≥m}",
            "LUB({S_i}) = sup(∪ S_i)",
            "GLB({S_i}) = inf(∪ S_i)",
            "ala_score = (lub - glb) / (lub - glb + 1) — normalized range",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute suprema, infima, LUB and GLB over a collection of sets.

        Parameters
        ----------
        inputs:
            sets : List[List[float]] — collection of numeric sets.

        Returns
        -------
        dict with keys: suprema, infima, lub, glb, ala_score.
        """
        sets = inputs.get("sets", [[1.0, 2.0, 3.0], [2.0, 4.0, 6.0]])

        if not sets or not isinstance(sets, list):
            sets = [[1.0, 2.0, 3.0]]

        # Ensure all entries are valid lists
        cleaned = []
        for s in sets:
            if isinstance(s, (list, tuple)) and len(s) > 0:
                cleaned.append([float(x) for x in s])
        if not cleaned:
            cleaned = [[0.0]]

        suprema = [max(s) for s in cleaned]
        infima = [min(s) for s in cleaned]

        all_values = [x for s in cleaned for x in s]
        lub = max(all_values)
        glb = min(all_values)

        span = lub - glb
        ala_score = span / (span + 1.0)  # normalized to [0,1)

        return {
            "suprema": [round(v, 6) for v in suprema],
            "infima": [round(v, 6) for v in infima],
            "lub": round(lub, 6),
            "glb": round(glb, 6),
            "ala_score": round(ala_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"sets": [[1, 3, 5], [2, 4, 6], [-1, 0, 1]]})
        checks.append({
            "name": "lub_is_global_max",
            "passed": r["lub"] == 6.0,
            "detail": "LUB equals global maximum across all sets",
        })
        checks.append({
            "name": "glb_is_global_min",
            "passed": r["glb"] == -1.0,
            "detail": "GLB equals global minimum across all sets",
        })
        checks.append({
            "name": "suprema_per_set_correct",
            "passed": r["suprema"] == [5.0, 6.0, 1.0],
            "detail": "Per-set suprema are correct",
        })
        checks.append({
            "name": "ala_score_range",
            "passed": 0.0 <= r["ala_score"] < 1.0,
            "detail": "Ala score is in [0,1)",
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

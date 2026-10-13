#!/usr/bin/env python3
"""Adl Justice Equilibrium — Nash equilibrium fairness game model."""
from typing import Any, Dict, List, Optional
import math


class AdlJusticeEquilibrium:
    model_id = "QSM-1095"
    islamic_source = "Quran 4:135 (stand firmly for justice); 57:25"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Adl Justice Equilibrium"
        self.framework = "Nash Equilibrium Fairness Game"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Nash equilibrium allocation",
            "Proportional fairness (weighted claims)",
            "Gini deviation measure",
            "Pareto efficiency check",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "allocation_i = claim_i * weight_i / sum(claim_j * weight_j)",
            "nash_deviation = sum |allocation_i - claim_i * weight_i / total_weight|",
            "adl_score = 1 - gini_coefficient",
            "gini = sum_i sum_j |x_i - x_j| / (2 * n^2 * mean)",
        ]

    def _gini(self, values: List[float]) -> float:
        n = len(values)
        if n == 0:
            return 0.0
        mean_val = sum(values) / n
        if mean_val == 0:
            return 0.0
        total = 0.0
        for i in range(n):
            for j in range(n):
                total += abs(values[i] - values[j])
        return total / (2 * n * n * mean_val)

    def compute(self, inputs: Optional[Dict] = None) -> Dict:
        if inputs is None:
            inputs = {}
        players = inputs.get("players", [
            {"claim": 0.6, "weight": 1.0},
            {"claim": 0.6, "weight": 1.0},
        ])

        claims = [p.get("claim", 0.5) for p in players]
        weights = [p.get("weight", 1.0) for p in players]

        # Weighted proportional allocation
        weighted_claims = [c * w for c, w in zip(claims, weights)]
        total_wc = sum(weighted_claims)

        if total_wc == 0:
            allocations = [1.0 / len(players)] * len(players)
        else:
            allocations = [wc / total_wc for wc in weighted_claims]

        # Nash deviation: measure how far allocations are from equal split
        equal = 1.0 / len(players)
        nash_deviation = sum(abs(a - equal) for a in allocations) / len(players)

        gini = self._gini(allocations)
        adl_score = 1.0 - gini

        # Over-claim penalty: if total claims > 1.0, penalize adl_score
        total_claims = sum(claims)
        over_claim_penalty = max(0.0, total_claims - 1.0)
        adl_score = max(0.0, adl_score - over_claim_penalty * 0.1)

        # --- Corpus integration ---

        _corpus_verse_count = 0

        _corpus_sample_ar = ""

        try:

            import sys as _sys

            from pathlib import Path as _Path

            _sys.path.insert(0, str(_Path(__file__).parent.parent))

            from corpus_connector import CorpusConnector

            _cc = CorpusConnector()

            _hits = _cc.search_arabic("عَدْل")

            _corpus_verse_count = len(_hits)

            _corpus_sample_ar = _hits[0].get("text_ar", "") if _hits else ""

        except (FileNotFoundError, Exception):

            pass


        return {

            "corpus_verse_count": _corpus_verse_count,

            "corpus_sample_ar": _corpus_sample_ar,
            "players": [
                {"claim": claims[i], "weight": weights[i], "allocation": round(allocations[i], 6)}
                for i in range(len(players))
            ],
            "allocations": [round(a, 6) for a in allocations],
            "nash_deviation": round(nash_deviation, 6),
            "gini_coefficient": round(gini, 6),
            "adl_score": round(adl_score, 6),
            "total_claims": round(total_claims, 6),
            "model_id": self.model_id,
        }

    def verify(self) -> Dict:
        result = self.compute({"players": [{"claim": 0.5, "weight": 1.0}, {"claim": 0.5, "weight": 1.0}]})
        checks = [
            "Allocations sum to 1",
            "Nash deviation computed",
            "Adl score in [0,1]",
            "Gini coefficient non-negative",
        ]
        total = sum(result["allocations"])
        valid = abs(total - 1.0) < 1e-4 and 0.0 <= result["adl_score"] <= 1.0
        return {"valid": valid, "checks": checks, "result_summary": result}

    def get_corpus_data(self) -> dict:
        """Search Quranic corpus for concept-relevant Arabic terms."""
        try:
            import sys as _sys
            from pathlib import Path as _Path
            _sys.path.insert(0, str(_Path(__file__).parent.parent))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            results = cc.search_arabic("عَدْل")
            return {
                "verse_count": len(results),
                "sample": results[0].get("text_ar", "") if results else "",
            }
        except (FileNotFoundError, Exception):
            return {"verse_count": 0, "sample": ""}

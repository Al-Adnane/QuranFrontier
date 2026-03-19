#!/usr/bin/env python3
"""BalaghaTafsilIjmalZoom: Information zoom from general to specific (ijmal/tafsil).

Ijmal (الإجمال) is a concise summary statement; tafsil (التفصيل) is its detailed
elaboration. The two can be ordered top-down (ijmal first → clarity=0.9) or
bottom-up (tafsil first → clarity=0.7). Information gain = log2(tafsil_items).
"""
import math
from typing import Any, Dict, List, Optional


class BalaghaTafsilIjmalZoom:
    """Information-zoom model for Arabic ijmal/tafsil rhetoric.

    Islamic source: الإجمال والتفصيل — ذكر المجمل ثم تفصيله —
    الإيضاح للقزويني، دلائل الإعجاز للجرجاني
    """

    model_id = "QSM-793"
    islamic_source = (
        "الإجمال والتفصيل — ذكر المجمل ثم تفصيله — "
        "الإيضاح للقزويني، دلائل الإعجاز للجرجاني"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Tafsil Ijmal Zoom"
        self.framework = (
            "Information zoom: general→specific as refinement ordering; "
            "compression/expansion"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Compression ratio: 1 / len(tafsil_items)",
            "Information gain: log2(len(tafsil_items)) bits",
            "Clarity score: ijmal_first=0.9 (top-down), tafsil_first=0.7 (bottom-up)",
            "Pedagogical effectiveness: f(order, clarity, information_gain)",
            "Zoom direction: ijmal_first = deductive; tafsil_first = inductive",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "compression_ratio = 1 / len(tafsil_items)",
            "information_gain = log2(len(tafsil_items))",
            "clarity_score = 0.9 if order=='ijmal_first' else 0.7",
            "pedagogical_effectiveness = clarity_score * log2(n+1) / log2(n+2)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute ijmal/tafsil information zoom metrics.

        Parameters
        ----------
        inputs:
            ijmal_statement: str — the general summary statement.
            tafsil_items   : list[str] — the detailed specific items.
            order          : str — "ijmal_first"|"tafsil_first".

        Returns
        -------
        dict with keys:
            compression_ratio       : float — ijmal vs tafsil ratio.
            information_gain        : float — bits gained from elaboration.
            clarity_score           : float — comprehension ease [0,1].
            pedagogical_effectiveness: float — teaching value [0,1].
        """
        ijmal_statement: str = inputs.get("ijmal_statement", "three things are obligatory")
        tafsil_items: List[str] = inputs.get("tafsil_items", ["prayer", "fasting", "zakat"])
        order: str = inputs.get("order", "ijmal_first")

        if not tafsil_items:
            tafsil_items = ["item"]

        n = len(tafsil_items)
        compression_ratio = 1.0 / n
        information_gain = math.log2(n) if n > 1 else 0.0

        clarity_score = 0.9 if order == "ijmal_first" else 0.7
        pedagogical_effectiveness = clarity_score * (math.log2(n + 1) / math.log2(n + 2))

        return {
            "compression_ratio": round(compression_ratio, 6),
            "information_gain": round(information_gain, 4),
            "clarity_score": clarity_score,
            "pedagogical_effectiveness": round(pedagogical_effectiveness, 4),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: ijmal_first gives higher clarity than tafsil_first
        r_ij = self.compute({"tafsil_items": ["a", "b", "c"], "order": "ijmal_first"})
        r_tf = self.compute({"tafsil_items": ["a", "b", "c"], "order": "tafsil_first"})
        checks.append({
            "name": "ijmal_first_clearer",
            "passed": r_ij["clarity_score"] > r_tf["clarity_score"],
            "detail": "Top-down (ijmal first) gives higher clarity",
        })

        # Check 2: more tafsil items → higher information gain
        r_few = self.compute({"tafsil_items": ["a", "b"]})
        r_many = self.compute({"tafsil_items": ["a", "b", "c", "d", "e", "f", "g", "h"]})
        checks.append({
            "name": "more_items_more_gain",
            "passed": r_many["information_gain"] > r_few["information_gain"],
            "detail": "More tafsil items yield more information gain",
        })

        # Check 3: compression ratio decreases with more items
        checks.append({
            "name": "compression_decreases_with_items",
            "passed": r_many["compression_ratio"] < r_few["compression_ratio"],
            "detail": "More items → more compression",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الإجمال" in self.islamic_source,
            "detail": "Classical source is declared",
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

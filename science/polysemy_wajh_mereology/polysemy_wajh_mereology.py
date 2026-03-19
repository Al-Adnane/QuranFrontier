#!/usr/bin/env python3
"""PolysemyWajhMereology: Mereological essence extraction for Quranic wajh.

Wajh (وجه) in Lisan al-Arab: face (الوجه), essence/self (الذات), direction (الجهة),
intention (القصد), status/station (المنزلة). In Quranic usage, especially in divine
contexts (Surah Al-Qasas 28:88), wajh functions as a synecdoche for the divine
essence — a part-for-whole relationship at maximum metaphysical significance.
"""
from typing import Any, Dict, List, Optional


class PolysemyWajhMereology:
    """Mereological essence extraction for wajh with part-whole analysis.

    Islamic source: كُلُّ شَيْءٍ هَالِكٌ إِلَّا وَجْهَهُ (القصص:٨٨) — لسان العرب: وجه: الوجه، الذات، الجهة، القصد، المنزلة
    """

    model_id = "QSM-734"
    islamic_source = "كُلُّ شَيْءٍ هَالِكٌ إِلَّا وَجْهَهُ (القصص:٨٨) — لسان العرب: وجه: الوجه، الذات، الجهة، القصد، المنزلة"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    CONTEXT_MAP = {
        "divine": {
            "wajh_sense":       "essence_self",
            "part_whole_relation": "proper_part_for_essence (synecdoche)",
            "essence_score":    1.0,
            "theological_weight": 1.0,
        },
        "directional": {
            "wajh_sense":       "direction_face",
            "part_whole_relation": "face_as_leading_part",
            "essence_score":    0.3,
            "theological_weight": 0.2,
        },
        "intentional": {
            "wajh_sense":       "intention_purpose",
            "part_whole_relation": "face_as_indicator_of_intent",
            "essence_score":    0.5,
            "theological_weight": 0.4,
        },
        "social": {
            "wajh_sense":       "social_standing",
            "part_whole_relation": "face_as_social_identity",
            "essence_score":    0.4,
            "theological_weight": 0.1,
        },
    }

    # Preposition effects on essence_score
    PREPOSITION_BOOST = {
        "ila":   0.1,   # toward → directional
        "li":    0.2,   # for → intentional
        "fi":    0.0,   # in → neutral
        "none":  0.0,
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Wajh Mereology"
        self.framework = "Mereological essence extraction: part-for-whole with essence function"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Mereology: proper_part(x, y) iff x ≤ y ∧ x ≠ y",
            "Synecdoche: pars pro toto — face stands for the whole divine essence",
            "Essence function: ε(wajh) → divine_self in theological context",
            "Part-whole hierarchy: face ≤ head ≤ person ≤ essence",
            "Theological weight: 1.0 iff wajh = divine essence (maximum sacrality)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "wajh_sense = CONTEXT_MAP[context].wajh_sense",
            "essence_score ∈ [0,1]: 1.0 = full essence synecdoche",
            "theological_weight = 1.0 for divine contexts",
            "part_whole_relation = type of mereological connection",
            "divine context: wajh ≡ self/essence (pars pro toto at maximum)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute mereological analysis for wajh.

        Parameters
        ----------
        inputs:
            context     : str — 'divine', 'directional', 'intentional', 'social'.
            preposition : str — preposition preceding wajh (ila/li/fi/none).

        Returns
        -------
        dict with keys:
            wajh_sense        : str   — specific meaning.
            part_whole_relation: str  — type of mereological relation.
            essence_score     : float — how completely wajh = essence [0,1].
            theological_weight: float — theological significance [0,1].
        """
        context: str = inputs.get("context", "divine")
        preposition: str = inputs.get("preposition", "none")

        context_data = self.CONTEXT_MAP.get(context, self.CONTEXT_MAP["divine"])

        essence_score = context_data["essence_score"]
        preposition_boost = self.PREPOSITION_BOOST.get(preposition, 0.0)
        # Boost only applies to non-divine contexts
        if context != "divine":
            essence_score = min(1.0, essence_score + preposition_boost)

        return {
            "wajh_sense": context_data["wajh_sense"],
            "part_whole_relation": context_data["part_whole_relation"],
            "essence_score": essence_score,
            "theological_weight": context_data["theological_weight"],
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: divine context → essence_score=1.0
        r = self.compute({"context": "divine"})
        checks.append({
            "name": "divine_essence_one",
            "passed": r["essence_score"] == 1.0,
            "detail": "Divine context should yield essence_score=1.0",
        })

        # Check 2: divine → theological_weight=1.0
        checks.append({
            "name": "divine_theological_weight_one",
            "passed": r["theological_weight"] == 1.0,
            "detail": "Divine context should yield theological_weight=1.0",
        })

        # Check 3: directional → lower essence_score than divine
        r2 = self.compute({"context": "directional"})
        checks.append({
            "name": "directional_less_essence",
            "passed": r2["essence_score"] < r["essence_score"],
            "detail": "Directional context should have lower essence_score than divine",
        })

        # Check 4: essence_score in [0,1]
        checks.append({
            "name": "essence_score_range",
            "passed": all(
                0.0 <= self.compute({"context": c})["essence_score"] <= 1.0
                for c in ["divine", "directional", "intentional", "social"]
            ),
            "detail": "Essence score must be in [0,1] for all contexts",
        })

        # Check 5: wajh_sense for divine is essence_self
        checks.append({
            "name": "divine_sense_essence",
            "passed": r["wajh_sense"] == "essence_self",
            "detail": "Divine context should yield essence_self sense",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "القصص" in self.islamic_source,
            "detail": "Surah Al-Qasas reference is declared",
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
            src = getattr(self, 'islamic_source', '')
            root = getattr(self, 'root_trilateral', getattr(self, 'root_code', ''))
            results = cc.search_arabic(root) if root else cc.search_arabic(src[:10])
            return {'search_results': results, 'root': root}
        except Exception:
            return {}

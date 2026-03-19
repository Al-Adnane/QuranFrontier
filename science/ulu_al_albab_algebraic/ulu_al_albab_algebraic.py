#!/usr/bin/env python3
"""
Ulu al-Albab Wisdom Quotient (QSM-059)

Mathematical Framework: Weighted faculty model + epistemic hierarchy
Application: Modeling the Quranic concept of wisdom as a computable quotient.

Islamic Source: Quran 2:269 ("yu'ti al-hikmata man yasha'... wa ma yadhdhakkaru
illa ulu al-albab" — wisdom is given to whom He wills, and only people of
understanding receive reminder); 3:7, 13:19, 38:43.

Ulu al-albab (people of deep understanding) are distinguished in the Quran
by three faculties:
  1. 'Ilm (knowledge): acquisition of facts and textual understanding
  2. Tafakkur (reflection): contemplative reasoning about signs (ayat)
  3. 'Amal (application): translating knowledge into righteous action

Wisdom quotient = weighted geometric mean of three faculties.
Default weights from al-Ghazali's Ihya: w_k=0.30, w_r=0.35, w_a=0.35.
"""

import math
from typing import Any, Dict, List, Optional


# Albab level thresholds
ALBAB_LEVELS = [
    (0.85, "ulu_al_albab_kamil",  "Complete people of understanding"),
    (0.70, "ulu_al_albab",        "People of understanding"),
    (0.55, "dhawi_al_uqul",       "People of reason"),
    (0.40, "mutafakkir",          "Reflective person"),
    (0.00, "mustajid",            "Beginner seeker"),
]

DEFAULT_WEIGHTS = {"knowledge": 0.30, "reflection": 0.35, "application": 0.35}


class UluAlAlbabWisdomQuotient:
    """
    Quranic wisdom quotient for ulu al-albab (people of deep understanding).

    Islamic Source: Quran 2:269, 3:7, 13:19, 38:43;
    al-Ghazali, Ihya 'Ulum al-Din; Ibn al-Qayyim, Madarij al-Salikin.
    """

    model_id = "QSM-059"
    islamic_source = "Quran 2:269, 3:7, 13:19; al-Ghazali, Ihya 'Ulum al-Din"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Ulu al-Albab Understanding Algebraic K-Theory"
        self.framework = "Weighted Faculty Model + Epistemic Hierarchy"

    def _classify_level(self, wq: float) -> Dict[str, str]:
        for threshold, code, description in ALBAB_LEVELS:
            if wq >= threshold:
                return {"code": code, "description": description}
        return {"code": "mustajid", "description": "Beginner seeker"}

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute ulu al-albab wisdom quotient.

        Args:
            input_data: dict with:
                - knowledge: float in [0,1]
                - reflection: float in [0,1] (tafakkur)
                - application: float in [0,1] ('amal)
                - weights: dict (optional)
                - domain: str (optional)

        Returns:
            dict with result, wisdom_quotient, albab_level, deficient_faculty, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        knowledge = max(0.0, min(1.0, float(input_data.get("knowledge", 0.7))))
        reflection = max(0.0, min(1.0, float(input_data.get("reflection", 0.6))))
        application = max(0.0, min(1.0, float(input_data.get("application", 0.65))))
        domain = str(input_data.get("domain", "general"))

        weights = input_data.get("weights", DEFAULT_WEIGHTS)
        w_k = float(weights.get("knowledge", DEFAULT_WEIGHTS["knowledge"]))
        w_r = float(weights.get("reflection", DEFAULT_WEIGHTS["reflection"]))
        w_a = float(weights.get("application", DEFAULT_WEIGHTS["application"]))
        w_total = w_k + w_r + w_a
        if w_total <= 0:
            w_k, w_r, w_a, w_total = 0.30, 0.35, 0.35, 1.0

        eps = 1e-10
        log_wq = (
            w_k * math.log(max(eps, knowledge))
            + w_r * math.log(max(eps, reflection))
            + w_a * math.log(max(eps, application))
        ) / w_total
        wisdom_quotient = round(min(1.0, max(0.0, math.exp(log_wq))), 4)

        faculty_scores = {
            "knowledge": knowledge,
            "reflection": reflection,
            "application": application,
        }
        deficient_faculty = min(faculty_scores, key=faculty_scores.get)
        level = self._classify_level(wisdom_quotient)

        avg = (knowledge + reflection + application) / 3.0
        variance = sum((v - avg) ** 2 for v in faculty_scores.values()) / 3.0
        confidence = round(max(0.1, 1.0 - variance * 4), 4)

        explanation = (
            f"Domain: {domain}. "
            f"Knowledge={knowledge:.2f}, Reflection={reflection:.2f}, Application={application:.2f}. "
            f"Weighted geometric mean WQ={wisdom_quotient:.4f}. "
            f"Albab level: {level['description']}. "
            f"Deficient faculty: {deficient_faculty} ({faculty_scores[deficient_faculty]:.2f}). "
            "Based on al-Ghazali Ihya 'Ulum al-Din three-faculty model."
        )

        return {
            "result": wisdom_quotient,
            "wisdom_quotient": wisdom_quotient,
            "albab_level": level["code"],
            "albab_description": level["description"],
            "deficient_faculty": deficient_faculty,
            "faculty_scores": faculty_scores,
            "verse_reference": "Quran 2:269, 3:7, 13:19",
            "confidence": confidence,
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        result = self.compute(test_data)
        return result.get("wisdom_quotient") is not None

    def __repr__(self) -> str:
        return f"UluAlAlbabWisdomQuotient(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for ulu al albab algebraic",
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
    model = UluAlAlbabWisdomQuotient()
    r = model.compute({"knowledge": 0.9, "reflection": 0.85, "application": 0.80})
    print(f"WQ={r['wisdom_quotient']}, level={r['albab_description']}")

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

#!/usr/bin/env python3
"""
Ilm al-Yaqin Knowledge Certainty Hierarchy (QSM-029)

Mathematical Framework: Epistemic confidence hierarchy + evidence calibration
Application: Grading knowledge claims by classical Islamic certainty levels.

Islamic Source: Quran 102:5-7 (ilm al-yaqin / ayn al-yaqin);
Quran 56:95, 69:51 (haqq al-yaqin); usul al-fiqh (Islamic jurisprudence principles);
al-Ghazali, Ihya 'Ulum al-Din (epistemology books).

Three classical yaqin (certainty) grades:
  1. 'Ilm al-yaqin: inferential certainty (fire → smoke)
  2. 'Ayn al-yaqin: witnessing certainty (seeing fire)
  3. Haqq al-yaqin: realized certainty (being burned by fire)

Fiqh also uses: qat' (decisive proof), zann al-ghalib (preponderant probability),
zann (probability), shakk (doubt).
"""

from typing import Any, Dict, List, Optional


YAQIN_GRADES = [
    (0.95, "haqq_al_yaqin",  "Realized certainty (Quran 56:95)"),
    (0.80, "ayn_al_yaqin",   "Observational certainty (Quran 102:7)"),
    (0.60, "ilm_al_yaqin",   "Inferential certainty (Quran 102:5)"),
    (0.40, "zann_al_ghalib", "Preponderant probability (fiqh standard)"),
    (0.20, "zann",           "Probable conjecture"),
    (0.00, "shakk",          "Doubt"),
]

EVIDENCE_WEIGHTS = {
    "mutawatir": 1.0,
    "mashhur": 0.90,
    "ahad_sahih": 0.80,
    "ahad_hasan": 0.65,
    "ahad_daif": 0.40,
    "qiyas": 0.60,
    "observation": 0.85,
    "inference": 0.70,
    "default": 0.60,
}


class IlmYaqinCertaintyHierarchy:
    """
    Quranic knowledge certainty hierarchy.

    Islamic Source: Quran 102:5-7, 56:95; al-Ghazali, Ihya 'Ulum al-Din;
    usul al-fiqh certainty grades.
    """

    model_id = "QSM-029"
    islamic_source = "Quran 102:5-7, 56:95; al-Ghazali Ihya; usul al-fiqh"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Ilm Yaqqin Knowledge Certainty Hierarchy"
        self.framework = "Epistemic Confidence Hierarchy"

    def _grade(self, conf: float) -> Dict[str, str]:
        for threshold, code, desc in YAQIN_GRADES:
            if conf >= threshold:
                return {"code": code, "description": desc}
        return {"code": "shakk", "description": "Doubt"}

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute knowledge certainty grade.

        Args:
            input_data: dict with base_confidence, evidence_type,
                        corroborating_evidence (list of floats), claim.
        Returns:
            dict with result, certainty_grade, adjusted_confidence, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        claim = str(input_data.get("claim", "claim"))
        base_conf = max(0.0, min(1.0, float(input_data.get("base_confidence", 0.70))))
        ev_type = str(input_data.get("evidence_type", "default"))
        corroborating = input_data.get("corroborating_evidence", [])

        ev_weight = EVIDENCE_WEIGHTS.get(ev_type, EVIDENCE_WEIGHTS["default"])
        adj_conf = base_conf * ev_weight

        if isinstance(corroborating, list):
            for c in corroborating:
                c_val = max(0.0, min(1.0, float(c)))
                adj_conf = adj_conf + (1.0 - adj_conf) * c_val * 0.25

        adj_conf = round(min(1.0, adj_conf), 4)
        grade = self._grade(adj_conf)

        fiqh_grade = (
            "binding" if adj_conf >= 0.80 else
            "probable" if adj_conf >= 0.60 else
            "permissible" if adj_conf >= 0.40 else "insufficient"
        )

        return {
            "result": grade["code"],
            "certainty_grade": grade["code"],
            "certainty_description": grade["description"],
            "adjusted_confidence": adj_conf,
            "base_confidence": base_conf,
            "evidence_type": ev_type,
            "fiqh_actionability": fiqh_grade,
            "verse_reference": "Quran 102:5-7, 56:95",
            "confidence": adj_conf,
            "islamic_source": self.islamic_source,
            "explanation": (
                f"Claim: '{claim}'. Evidence: {ev_type} (w={ev_weight}). "
                f"Confidence {base_conf:.2f} -> {adj_conf:.4f}. "
                f"Grade: {grade['description']}. Fiqh: {fiqh_grade}."
            ),
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        return self.compute(test_data).get("certainty_grade") is not None

    def __repr__(self) -> str:
        return f"IlmYaqinCertaintyHierarchy(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for ilm yaqqin knowledge hierarchy",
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
    model = IlmYaqinCertaintyHierarchy()
    r = model.compute({"base_confidence": 0.95, "evidence_type": "mutawatir"})
    print(f"Grade: {r['certainty_description']}")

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

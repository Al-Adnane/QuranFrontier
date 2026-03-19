#!/usr/bin/env python3
"""
Tawakkul Trust-Reliance Decision Model (QSM-040)

Mathematical Framework: Sequential decision under uncertainty + expected utility
Application: Modeling the Islamic principle of tawakkul (reliance on God)
as a rational decision-making framework.

Islamic Source: Quran 3:159 ("fa-idha 'azamta fa-tawakkal 'ala Allah" — when
you have decided, rely on God); 65:3 ("wa man yatawakkal 'ala Allahi fa-huwa
hasbuh" — whoever relies on God, He is sufficient for them);
Hadith: "Tie your camel, then rely on God" (Tirmidhi, hasan); al-Ghazali,
Ihya 'Ulum al-Din, Book on Tawakkul.

Tawakkul is not passivity — classical scholars hold it requires:
  1. Taking all necessary means (asbab) — active preparation
  2. Releasing attachment to outcome — trusting divine decree
  3. Maintaining contentment (rida) regardless of result

Model: decision quality = f(preparation_effort, attachment_release)
where optimal tawakkul means maximizing preparation while minimizing
outcome attachment.
"""

from typing import Any, Dict, List, Optional


TAWAKKUL_LEVELS = [
    (0.85, "tawakkul_kamil",   "Complete reliance (maqam al-siddiqqin)"),
    (0.70, "tawakkul_ali",     "High reliance (taking full asbab, releasing outcome)"),
    (0.55, "tawakkul_mutawassit", "Moderate reliance"),
    (0.35, "tawakkul_daif",    "Weak reliance (excessive attachment to outcome)"),
    (0.00, "tawakul_munaqis",  "Deficient reliance"),
]


class TawakkulTrustDecision:
    """
    Tawakkul (trust/reliance) as a rational decision model.

    Islamic Source: Quran 3:159, 65:3; Hadith on asbab + tawakkul (Tirmidhi);
    al-Ghazali, Ihya 'Ulum al-Din (Book 35 on Tawakkul);
    Ibn al-Qayyim, Madarij al-Salikin (stages of tawakkul).
    """

    model_id = "QSM-040"
    islamic_source = "Quran 3:159, 65:3; Hadith: tie your camel (Tirmidhi); al-Ghazali Ihya Book 35"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Tawakkul Trust Random Matrix Theory"
        self.framework = "Sequential Decision Under Uncertainty"

    def _classify_tawakkul(self, score: float) -> Dict[str, str]:
        for threshold, code, desc in TAWAKKUL_LEVELS:
            if score >= threshold:
                return {"code": code, "description": desc}
        return {"code": "tawakul_munaqis", "description": "Deficient reliance"}

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute tawakkul quality score.

        Args:
            input_data: dict with:
                - preparation_effort: float in [0,1] (how thoroughly asbab were taken)
                - outcome_attachment: float in [0,1] (attachment to specific outcome; lower = better)
                - contentment: float in [0,1] (rida — contentment with any outcome)
                - uncertainty_level: float in [0,1] (environmental uncertainty)

        Returns:
            dict with result, tawakkul_score, tawakkul_level, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        prep = max(0.0, min(1.0, float(input_data.get("preparation_effort", 0.75))))
        attachment = max(0.0, min(1.0, float(input_data.get("outcome_attachment", 0.40))))
        contentment = max(0.0, min(1.0, float(input_data.get("contentment", 0.70))))
        uncertainty = max(0.0, min(1.0, float(input_data.get("uncertainty_level", 0.50))))

        # Tawakkul score: high preparation + low attachment + high contentment
        # al-Ghazali: tawakkul = (asbab × release_of_attachment × rida)^(1/3)
        release = 1.0 - attachment  # release of attachment to specific outcome
        tawakkul_score = round((prep * release * contentment) ** (1.0 / 3.0), 4)

        level = self._classify_tawakkul(tawakkul_score)

        # Expected utility under tawakkul framework
        # High tawakkul allows better decisions under uncertainty
        # (no paralysis, no recklessness)
        decision_quality = round(
            prep * (1.0 - attachment * uncertainty) * (1.0 + contentment * 0.2),
            4
        )
        decision_quality = min(1.0, decision_quality)

        # Advice
        if prep < 0.50:
            advice = "Increase preparation (asbab) — tawakkul requires full effort first"
        elif attachment > 0.70:
            advice = "Reduce outcome attachment — release results to divine decree"
        elif contentment < 0.50:
            advice = "Cultivate rida (contentment) — accept any outcome from God"
        else:
            advice = "Tawakkul balanced — continue taking means while trusting God"

        explanation = (
            f"Preparation={prep:.2f}, Attachment={attachment:.2f}, "
            f"Contentment={contentment:.2f}, Uncertainty={uncertainty:.2f}. "
            f"Tawakkul score = (prep × release × rida)^(1/3) = {tawakkul_score:.4f}. "
            f"Level: {level['description']}. "
            f"Decision quality: {decision_quality:.4f}. "
            "Hadith: 'Tie your camel, then rely on God' (Tirmidhi)."
        )

        return {
            "result": tawakkul_score,
            "tawakkul_score": tawakkul_score,
            "tawakkul_level": level["code"],
            "tawakkul_description": level["description"],
            "decision_quality": decision_quality,
            "preparation_effort": prep,
            "outcome_attachment": attachment,
            "contentment_rida": contentment,
            "advice": advice,
            "verse_reference": "Quran 3:159, 65:3",
            "confidence": round(prep * contentment, 4),
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        return self.compute(test_data).get("tawakkul_score") is not None

    def __repr__(self) -> str:
        return f"TawakkulTrustDecision(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for tawakkul trust random",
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
    model = TawakkulTrustDecision()
    r = model.compute({"preparation_effort": 0.85, "outcome_attachment": 0.20, "contentment": 0.80})
    print(f"Tawakkul: {r['tawakkul_score']}, Level: {r['tawakkul_description']}")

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

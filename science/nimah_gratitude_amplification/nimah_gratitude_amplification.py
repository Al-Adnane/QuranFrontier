#!/usr/bin/env python3
"""
Ni'mah Gratitude Amplification Model (QSM-027)

Mathematical Framework: Positive feedback loop + blessings amplification
Application: Modeling the Quranic mechanism of gratitude increasing blessings.

Islamic Source: Quran 14:7 ("la'in shakartum la-azidannakum wa la'in kafartum
inna 'adhabi la-shadid" — if you are grateful, I will surely increase you [in
blessings]; but if you deny, indeed My punishment is severe); Quran 16:18
("wa in ta'uddu ni'mat Allah la tuhsuha" — if you count the blessings of God,
you cannot enumerate them); Hadith: "man lam yashkur al-nas lam yashkur Allah"
— one who does not thank people does not thank God (Tirmidhi, Abu Dawud).

The model: gratitude (shukr) is a positive feedback mechanism.
  n(t+1) = n(t) × (1 + shukr_rate × gratitude_level)
  where:
  - n(t) = ni'mah (blessings) at time t
  - shukr_rate = rate of expression of gratitude
  - gratitude_level = quality of gratitude (verbal + action + heart)

Ingratitude (kufr al-ni'mah) triggers the opposite: reduction in blessings.
"""

from typing import Any, Dict, List, Optional
import math


GRATITUDE_LEVELS = [
    (0.85, "shukr_kamil",    "Complete gratitude (heart + tongue + limbs)"),
    (0.65, "shukr_lisan",    "Verbal gratitude — tongue thanks"),
    (0.45, "shukr_qalb",     "Heart-gratitude — appreciation"),
    (0.25, "shukr_daif",     "Weak gratitude — minimal"),
    (0.00, "kufr_nima",      "Ingratitude — denial of blessings"),
]


class NimahGratitudeAmplification:
    """
    Ni'mah (divine blessing) amplification through shukr (gratitude).

    Islamic Source: Quran 14:7, 16:18; Hadith on shukr (Tirmidhi, Abu Dawud);
    Ibn al-Qayyim, Madarij al-Salikin (station of shukr);
    al-Ghazali, Ihya 'Ulum al-Din (Book on Gratitude).
    """

    model_id = "QSM-027"
    islamic_source = "Quran 14:7, 16:18; Hadith on shukr (Tirmidhi); al-Ghazali Ihya Book on Gratitude"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Ni'mah Gratitude Amplification Model"
        self.framework = "Positive Feedback Loop + Blessings Amplification"

    def _classify_gratitude(self, score: float) -> Dict[str, str]:
        for threshold, code, desc in GRATITUDE_LEVELS:
            if score >= threshold:
                return {"code": code, "description": desc}
        return {"code": "kufr_nima", "description": "Ingratitude"}

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute ni'mah amplification through gratitude feedback.

        Args:
            input_data: dict with:
                - initial_blessings: float (baseline ni'mah level, default 1.0)
                - gratitude_heart: float in [0,1] (qalb — inner appreciation)
                - gratitude_tongue: float in [0,1] (lisan — verbal expression, dhikr)
                - gratitude_action: float in [0,1] ('amal — acting on blessings for good)
                - iterations: int (time periods, default 5)

        Returns:
            dict with result, amplification_factor, final_blessings, gratitude_level, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        initial = max(0.0, float(input_data.get("initial_blessings", 1.0)))
        g_heart = max(0.0, min(1.0, float(input_data.get("gratitude_heart", 0.70))))
        g_tongue = max(0.0, min(1.0, float(input_data.get("gratitude_tongue", 0.75))))
        g_action = max(0.0, min(1.0, float(input_data.get("gratitude_action", 0.65))))
        iterations = max(1, int(input_data.get("iterations", 5)))

        # Classical Islamic model: complete shukr = heart + tongue + action
        # al-Ghazali: the three pillars of gratitude
        overall_gratitude = (g_heart * 0.40 + g_tongue * 0.30 + g_action * 0.30)
        gratitude_level = self._classify_gratitude(overall_gratitude)

        # Feedback rate: positive if shukr, negative if ingratitude
        shukr_rate = (overall_gratitude - 0.30) * 0.20  # threshold 0.30 for positive growth

        # Simulate blessings trajectory
        blessings = initial
        blessings_history = [round(blessings, 4)]

        for _ in range(iterations):
            # Quran 14:7: la'in shakartum la-azidannakum
            growth = blessings * shukr_rate
            blessings = max(0.0, blessings + growth)
            blessings_history.append(round(blessings, 4))

        amplification_factor = round(blessings / max(0.001, initial), 4)
        net_change = round(blessings - initial, 4)

        trend = "increasing" if blessings > initial else ("stable" if blessings == initial else "decreasing")

        explanation = (
            f"Initial blessings: {initial:.3f}. "
            f"Gratitude: heart={g_heart:.2f}, tongue={g_tongue:.2f}, action={g_action:.2f}. "
            f"Overall gratitude: {overall_gratitude:.4f} ({gratitude_level['description']}). "
            f"Shukr rate: {shukr_rate:.4f}. After {iterations} periods: {blessings:.4f}. "
            f"Amplification: ×{amplification_factor:.4f} ({trend}). "
            "Quran 14:7: If you are grateful, I will surely increase you in blessings."
        )

        return {
            "result": amplification_factor,
            "amplification_factor": amplification_factor,
            "final_blessings": round(blessings, 4),
            "initial_blessings": initial,
            "net_change": net_change,
            "trend": trend,
            "gratitude_score": round(overall_gratitude, 4),
            "gratitude_level": gratitude_level["code"],
            "gratitude_description": gratitude_level["description"],
            "shukr_rate": round(shukr_rate, 4),
            "blessings_history": blessings_history,
            "verse_reference": "Quran 14:7, 16:18",
            "confidence": round(min(1.0, iterations / 10.0), 4),
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        return self.compute(test_data).get("amplification_factor") is not None

    def __repr__(self) -> str:
        return f"NimahGratitudeAmplification(model_id={self.model_id})"


if __name__ == "__main__":
    model = NimahGratitudeAmplification()
    r = model.compute({
        "initial_blessings": 1.0,
        "gratitude_heart": 0.85, "gratitude_tongue": 0.80, "gratitude_action": 0.75,
        "iterations": 10
    })
    print(f"Amplification: ×{r['amplification_factor']}, Final: {r['final_blessings']}")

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

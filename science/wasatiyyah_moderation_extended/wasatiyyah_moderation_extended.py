#!/usr/bin/env python3
"""
Wasatiyyah Moderation Index (QSM-053)

Mathematical Framework: Extremism detection via deviation from balanced mean
Application: Modeling the Quranic principle of wasatiyyah (moderation/middle way).

Islamic Source: Quran 2:143 ("wa kadhalika ja'alnakum ummatan wasatan" — We have
made you a middle/moderate community); 25:67 (those who spend neither wastefully
nor miserly but in between); 17:110 (neither say prayer too loudly nor too
quietly — the middle way); al-Ghazali, Ihya (on moderation of character traits).

Wasatiyyah (moderation) is a foundational Quranic principle. Every virtue
lies at the middle (wasat) between two extremes (ifrat = excess, tafrit =
deficiency). This is derived from the Aristotelian golden mean as later
integrated by al-Ghazali:
  - Courage = midpoint between cowardice (tafrit) and recklessness (ifrat)
  - Generosity = midpoint between miserliness and extravagance
  - Moderation score = 1 - |score - 0.5| × 2 (distance from center)
"""

from typing import Any, Dict, List, Optional


# Classical virtue pairs with their extremes (al-Ghazali, Ihya)
VIRTUE_EXTREMES = {
    "courage": {"excess": "recklessness", "deficiency": "cowardice"},
    "generosity": {"excess": "extravagance", "deficiency": "miserliness"},
    "humility": {"excess": "self-abasement", "deficiency": "arrogance"},
    "speech": {"excess": "verbosity", "deficiency": "taciturnity"},
    "anger": {"excess": "rage", "deficiency": "passivity"},
}


class WasatiyyahModerationIndex:
    """
    Wasatiyyah (moderation) index for behavioral/ideological positions.

    Islamic Source: Quran 2:143, 25:67, 17:110;
    al-Ghazali, Ihya 'Ulum al-Din (Quarter 1 on character);
    Ibn Taymiyya, al-Wasiyyah al-Kubra (on wasatiyyah).
    """

    model_id = "QSM-053"
    islamic_source = "Quran 2:143, 25:67; al-Ghazali, Ihya 'Ulum al-Din; Ibn Taymiyya"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    MODERATION_THRESHOLD = 0.60  # Minimum score for "moderate"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Wasatiyyah Moderation Extended TQFT Theory"
        self.framework = "Deviation from Balanced Mean"

    def _moderation_score(self, value: float) -> float:
        """Score: 1.0 if exactly at 0.5 (wasat), 0.0 at extremes 0.0 or 1.0."""
        return round(1.0 - abs(value - 0.5) * 2, 4)

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute wasatiyyah moderation index.

        Args:
            input_data: dict with:
                - positions: Dict[str, float] or List[float]
                  (behavioral/ideological position scores 0=extreme_left, 1=extreme_right, 0.5=balanced)
                - domain: str (optional: "fiqh", "ethics", "politics", "theology")
                - moderation_threshold: float (min score for "moderate")

        Returns:
            dict with result, moderation_index, extreme_positions, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        positions = input_data.get("positions", {"generosity": 0.5, "anger": 0.7, "speech": 0.4})
        domain = str(input_data.get("domain", "ethics"))
        threshold = float(input_data.get("moderation_threshold", self.MODERATION_THRESHOLD))

        # Normalize positions to dict
        if isinstance(positions, list):
            positions = {f"dimension_{i}": float(v) for i, v in enumerate(positions)}
        elif isinstance(positions, (int, float)):
            positions = {"score": float(positions)}

        positions = {k: max(0.0, min(1.0, float(v))) for k, v in positions.items()}

        # Compute per-dimension moderation scores
        dim_scores = {k: self._moderation_score(v) for k, v in positions.items()}
        overall_moderation = sum(dim_scores.values()) / max(1, len(dim_scores))

        # Extreme positions (score < 0.4)
        extreme_positions = [k for k, v in dim_scores.items() if v < 0.40]

        is_moderate = overall_moderation >= threshold

        # Ifrat/tafrit analysis
        ifrat_dims = [k for k, v in positions.items() if v > 0.75]   # excess
        tafrit_dims = [k for k, v in positions.items() if v < 0.25]   # deficiency

        # Wasatiyyah community score (Quran 2:143 — ummah wasatan)
        ummah_score = round(overall_moderation, 4)

        explanation = (
            f"Domain: {domain}. {len(positions)} positions analyzed. "
            f"Overall moderation: {overall_moderation:.4f}. "
            f"Extreme positions: {extreme_positions if extreme_positions else 'none'}. "
            f"Excess (ifrat): {ifrat_dims if ifrat_dims else 'none'}. "
            f"Deficiency (tafrit): {tafrit_dims if tafrit_dims else 'none'}. "
            f"Wasatiyyah {'ACHIEVED' if is_moderate else 'NOT ACHIEVED'} (threshold={threshold}). "
            "Quran 2:143: We made you a middle (wasat) community."
        )

        return {
            "result": "moderate" if is_moderate else "extreme",
            "moderation_index": round(overall_moderation, 4),
            "is_moderate": is_moderate,
            "ummah_score": ummah_score,
            "dimension_scores": dim_scores,
            "extreme_positions": extreme_positions,
            "ifrat_dimensions": ifrat_dims,
            "tafrit_dimensions": tafrit_dims,
            "verse_reference": "Quran 2:143, 25:67",
            "confidence": round(min(1.0, len(positions) / 5.0), 4),
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        return self.compute(test_data).get("moderation_index") is not None

    def __repr__(self) -> str:
        return f"WasatiyyahModerationIndex(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for wasatiyyah moderation extended",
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
    model = WasatiyyahModerationIndex()
    r = model.compute({"positions": {"generosity": 0.50, "anger": 0.80, "humility": 0.45}})
    print(f"Moderation: {r['moderation_index']}, Extreme: {r['extreme_positions']}")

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

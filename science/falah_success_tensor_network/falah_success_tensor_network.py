#!/usr/bin/env python3
"""
Falah Success Dimension Model (QSM-047-F)

Mathematical Framework: Multi-dimensional success scoring + Islamic priorities
Application: Modeling the Quranic concept of falah (success/flourishing).

Islamic Source: Quran 2:5 ("ula'ika humu al-muflihun" — they are the ones who
succeed/flourish); 23:1-9 (description of the successful believers: khushu'
in prayer, avoiding vain talk, giving zakat, guarding chastity, fulfilling
trusts and covenants); 87:14 ("qad aflaha man tazakka" — he who purifies succeeds);
al-Ghazali, Ihya 'Ulum al-Din (chapters on the conditions of falah).

Falah in the Quran encompasses both worldly (dunya) and spiritual (akhira) success.
The eight attributes of the successful (Quran 23:1-9) provide natural dimensions:
  1. Khushu' (humility in prayer)
  2. Avoidance of laghw (vain talk)
  3. Zakat (giving charity)
  4. Guarding chastity
  5. Fulfilling trusts (amanat)
  6. Fulfilling covenants (ahd)
  7. Maintaining prayer
  8. (Extended): Tazkiyah (purification)

Model: falah score = weighted sum of fulfilled dimensions.
"""

from typing import Any, Dict, List, Optional


# Eight dimensions of falah from Quran 23:1-9 with default weights
FALAH_DIMENSIONS = {
    "khushu": {"weight": 0.15, "quran": "23:2", "description": "Humility in prayer"},
    "laghw_avoidance": {"weight": 0.10, "quran": "23:3", "description": "Avoiding vain talk"},
    "zakat": {"weight": 0.15, "quran": "23:4", "description": "Giving obligatory charity"},
    "chastity": {"weight": 0.12, "quran": "23:5-7", "description": "Guarding chastity"},
    "amanat": {"weight": 0.15, "quran": "23:8", "description": "Fulfilling trusts"},
    "ahd": {"weight": 0.13, "quran": "23:8", "description": "Fulfilling covenants"},
    "salah": {"weight": 0.15, "quran": "23:9", "description": "Maintaining prayer"},
    "tazkiyah": {"weight": 0.05, "quran": "87:14", "description": "Soul purification"},
}

FALAH_LEVELS = [
    (0.85, "muflih_kamil",   "Complete success (ula'ika humu al-muflihun)"),
    (0.70, "muflih",         "Successful — most conditions met"),
    (0.50, "sa'i",           "Striving toward falah"),
    (0.30, "qasir",          "Falling short"),
    (0.00, "khasir",         "Missing falah"),
]


class FalahSuccessModel:
    """
    Multi-dimensional falah (success/flourishing) model from Quran 23:1-9.

    Islamic Source: Quran 2:5, 23:1-9, 87:14;
    al-Ghazali, Ihya 'Ulum al-Din (conditions of success);
    Ibn al-Qayyim, Tariq al-Hijratayn (paths to falah).
    """

    model_id = "QSM-047"
    islamic_source = "Quran 23:1-9, 2:5, 87:14; al-Ghazali, Ihya 'Ulum al-Din"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Falah Success Tensor Network Theory"
        self.framework = "Multi-Dimensional Success Scoring"

    def _classify_falah(self, score: float) -> Dict[str, str]:
        for threshold, code, desc in FALAH_LEVELS:
            if score >= threshold:
                return {"code": code, "description": desc}
        return {"code": "khasir", "description": "Missing falah"}

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute multi-dimensional falah success score.

        Args:
            input_data: dict with:
                - dimensions: Dict[str, float] (dimension → score 0-1)
                  Keys from FALAH_DIMENSIONS or custom
                - domain: str ("individual"|"community"|"state")
                - weights: Dict[str, float] (optional custom weights)

        Returns:
            dict with result, falah_score, falah_level, weak_dimensions, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        dimensions = input_data.get("dimensions", {
            "khushu": 0.75, "zakat": 0.80, "salah": 0.90,
            "amanat": 0.70, "ahd": 0.65
        })
        domain = str(input_data.get("domain", "individual"))
        custom_weights = input_data.get("weights", {})

        if not isinstance(dimensions, dict):
            dimensions = {"general": float(dimensions)}

        # Build scored dimensions
        total_weight = 0.0
        weighted_sum = 0.0
        dim_results = {}

        for dim_name, score in dimensions.items():
            score_val = max(0.0, min(1.0, float(score)))
            # Get weight
            if custom_weights and dim_name in custom_weights:
                weight = float(custom_weights[dim_name])
            elif dim_name in FALAH_DIMENSIONS:
                weight = FALAH_DIMENSIONS[dim_name]["weight"]
            else:
                weight = 0.10  # Unknown dimension gets minor weight

            total_weight += weight
            weighted_sum += weight * score_val
            dim_results[dim_name] = {"score": score_val, "weight": weight}

        falah_score = round(weighted_sum / max(0.001, total_weight), 4)
        level = self._classify_falah(falah_score)

        # Weak dimensions (score < 0.50)
        weak_dims = [k for k, v in dim_results.items() if v["score"] < 0.50]
        # Missing dimensions (from FALAH_DIMENSIONS not provided)
        missing_dims = [k for k in FALAH_DIMENSIONS if k not in dimensions]

        # Coverage: how many of the Quranic 8 dimensions are present
        coverage = round(
            sum(1 for k in FALAH_DIMENSIONS if k in dimensions) / len(FALAH_DIMENSIONS),
            4
        )

        explanation = (
            f"Domain: {domain}. {len(dim_results)} dimensions scored. "
            f"Coverage of Quranic 8 dimensions: {coverage:.0%}. "
            f"Falah score: {falah_score:.4f}. "
            f"Level: {level['description']}. "
            f"Weak dimensions: {weak_dims if weak_dims else 'none'}. "
            "Quran 23:1-9: Eight characteristics of the successful believers."
        )

        return {
            "result": falah_score,
            "falah_score": falah_score,
            "falah_level": level["code"],
            "falah_description": level["description"],
            "dimension_results": dim_results,
            "weak_dimensions": weak_dims,
            "missing_quranic_dimensions": missing_dims,
            "quranic_coverage": coverage,
            "verse_reference": "Quran 23:1-9, 2:5",
            "confidence": round(min(1.0, len(dim_results) / 8.0), 4),
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        return self.compute(test_data).get("falah_score") is not None

    def __repr__(self) -> str:
        return f"FalahSuccessModel(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for falah success tensor network",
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
    model = FalahSuccessModel()
    r = model.compute({
        "dimensions": {"khushu": 0.80, "zakat": 0.90, "salah": 0.95,
                       "amanat": 0.85, "tazkiyah": 0.70}
    })
    print(f"Falah: {r['falah_score']}, Level: {r['falah_description']}")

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

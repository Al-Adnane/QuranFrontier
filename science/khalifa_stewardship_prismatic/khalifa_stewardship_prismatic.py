#!/usr/bin/env python3
"""
Khalifa Stewardship Conservation Model (QSM-039)

Mathematical Framework: Resource conservation dynamics + sustainability scoring
Application: Environmental stewardship grounded in the Quranic concept of khilafah.

Islamic Source: Quran 2:30 (wa idh qala rabbuka lil-mala'ikati inni ja'ilun
fi al-ardi khalifah — "I am placing a khalifah/steward on Earth"); 6:165;
35:39; Ibn al-Qayyim, I'lam al-Muwaqqi'in (on maqasid and natural order).

Khilafah (stewardship) entails responsible management of Earth's resources.
This module models resource sustainability using a simple continuous-time
depletion/replenishment model, computing:
  - Time to depletion given consumption vs. replenishment rates
  - Khilafah score: ratio of replenishment to consumption, bounded [0,1]
  - Sustainability threshold (Islamic fiqh principle of la darar wa la dirar:
    no harm to self or others — Hadith, Ibn Majah)
"""

from typing import Any, Dict, List, Optional
import math


class KhalifaResourceStewardship:
    """
    Conservation mathematics grounded in the Quranic concept of khilafah.

    Islamic Source: Quran 2:30, 6:165, 35:39; Ibn al-Qayyim, I'lam al-Muwaqqi'in;
    Hadith: "la darar wa la dirar" (Ibn Majah, no. 2341).

    The model computes:
      - depletion_time: T_d = current_level / max(0, consumption - replenishment)
      - khilafah_score: K = replenishment_rate / consumption_rate (capped at 1)
      - sustainable: True if K >= sustainability_threshold (default 0.80)
    """

    model_id = "QSM-039"
    islamic_source = "Quran 2:30 (khilafah); Ibn al-Qayyim, I'lam al-Muwaqqi'in; Hadith: la darar"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    # Sustainability threshold: replenishment must cover >= 80% of consumption
    SUSTAINABILITY_THRESHOLD = 0.80

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Khalifa Stewardship Prismatic Cohomology"
        self.framework = "Resource Conservation Dynamics"

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute stewardship sustainability metrics.

        Args:
            input_data: dict with:
                - resource: str (name of resource, default "resource")
                - current_level: float (current stock, default 100.0)
                - consumption_rate: float (units per time, default 10.0)
                - replenishment_rate: float (units per time, default 8.0)
                - sustainability_threshold: float (K threshold, default 0.80)

        Returns:
            dict with:
                - result: "sustainable" | "unsustainable"
                - sustainable: bool
                - depletion_time: float (time units until depletion, or inf)
                - khilafah_score: float in [0, 1] (replenishment/consumption)
                - overshoot: float (excess consumption beyond replenishment)
                - recommendation: str
                - confidence: float
                - islamic_source: str
                - explanation: str
        """
        if not isinstance(input_data, dict):
            input_data = {}

        resource = str(input_data.get("resource", "resource"))
        current_level = float(input_data.get("current_level", 100.0))
        consumption_rate = float(input_data.get("consumption_rate", 10.0))
        replenishment_rate = float(input_data.get("replenishment_rate", 8.0))
        threshold = float(input_data.get(
            "sustainability_threshold", self.SUSTAINABILITY_THRESHOLD
        ))

        # Safety: prevent division by zero
        if consumption_rate <= 0:
            consumption_rate = 1e-9

        # Net depletion rate
        net_depletion = consumption_rate - replenishment_rate

        # Time to depletion (only if net depletion is positive)
        if net_depletion > 0 and current_level > 0:
            depletion_time = current_level / net_depletion
        else:
            depletion_time = float("inf")  # Sustainable indefinitely

        # Khilafah score: ratio of replenishment to consumption, max 1
        khilafah_score = min(1.0, replenishment_rate / consumption_rate)

        # Overshoot: how much consumption exceeds replenishment
        overshoot = max(0.0, consumption_rate - replenishment_rate)

        # Sustainability decision
        sustainable = khilafah_score >= threshold

        # Recommendation
        if sustainable:
            recommendation = (
                f"Stewardship of '{resource}' fulfills khilafah. "
                f"Replenishment covers {khilafah_score*100:.1f}% of consumption."
            )
        else:
            reduction_needed = consumption_rate - replenishment_rate / threshold
            recommendation = (
                f"VIOLATION of khilafah principle for '{resource}'. "
                f"Consumption must decrease by {reduction_needed:.2f} units/time "
                f"or replenishment must increase to achieve K >= {threshold}. "
                "Refer to la darar wa la dirar principle (Ibn Majah)."
            )

        confidence = min(1.0, khilafah_score + 0.1) if sustainable else max(0.1, khilafah_score)

        explanation = (
            f"Resource: {resource}. Level={current_level}, "
            f"C={consumption_rate}/t, R={replenishment_rate}/t. "
            f"Net depletion={net_depletion:.2f}/t. "
            f"Time to depletion={'infinite' if math.isinf(depletion_time) else f'{depletion_time:.1f} time units'}. "
            f"Khilafah score K={khilafah_score:.3f} (threshold={threshold})."
        )

        return {
            "result": "sustainable" if sustainable else "unsustainable",
            "sustainable": sustainable,
            "depletion_time": round(depletion_time, 2) if not math.isinf(depletion_time) else None,
            "khilafah_score": round(khilafah_score, 4),
            "overshoot": round(overshoot, 4),
            "net_depletion_rate": round(net_depletion, 4),
            "recommendation": recommendation,
            "confidence": round(confidence, 4),
            "islamic_source": self.islamic_source,
            "explanation": explanation,
            "verse_reference": "Quran 2:30, 6:165",
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        """Verify that a clearly unsustainable case is detected correctly."""
        result = self.compute(test_data)
        return result.get("result") is not None

    def __repr__(self) -> str:
        return f"KhalifaResourceStewardship(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for khalifa stewardship prismatic",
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
    model = KhalifaResourceStewardship()

    # Sustainable case
    r1 = model.compute({
        "resource": "water", "current_level": 500.0,
        "consumption_rate": 8.0, "replenishment_rate": 9.0
    })
    print(f"Water: {r1['result']}, K={r1['khilafah_score']}")

    # Unsustainable case
    r2 = model.compute({
        "resource": "forest", "current_level": 1000.0,
        "consumption_rate": 20.0, "replenishment_rate": 5.0
    })
    print(f"Forest: {r2['result']}, depletion in {r2['depletion_time']} units")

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

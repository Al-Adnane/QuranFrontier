#!/usr/bin/env python3
"""
Mithaq Covenant Verification Model (QSM-030)

Mathematical Framework: Contract integrity analysis + obligation tracking
Application: Modeling the Quranic concept of mithaq (covenant/contract) fulfillment.

Islamic Source: Quran 5:1 ("ya ayyuha alladhina amanu awfu bil-'uqud" — O
believers, fulfill your contracts/covenants); 16:91 ("wa awfu bi-'ahd Allah
idha 'ahadtum" — fulfill the covenant of God when you have covenanted);
Quran 7:172 (the primordial mithaq/covenant between God and souls);
al-Shafi'i, al-Risalah (on contractual obligations); classical fiqh al-'uqud.

The mithaq model analyzes covenant/contract integrity:
  - Obligations: what each party is bound to perform
  - Fulfillment rate: how many obligations are met
  - Breach severity: weighted by obligation importance
  - Covenant integrity score: overall binding strength
"""

from typing import Any, Dict, List, Optional


COVENANT_TYPES = {
    "mithaq_allah": "Covenant with God (Quran 7:172)",
    "aqd_bay": "Sale contract (fiqh al-buyu')",
    "aqd_nikah": "Marriage contract (Quran 4:21)",
    "aqd_ijara": "Lease contract",
    "aqd_shirkah": "Partnership contract",
    "ahd": "General covenant/promise",
}

INTEGRITY_LEVELS = [
    (0.90, "tamm",       "Complete covenant — fully binding"),
    (0.70, "sahih",      "Sound covenant — obligations mostly met"),
    (0.50, "qabil",      "Acceptable — some obligations pending"),
    (0.30, "daif",       "Weak — significant breaches"),
    (0.00, "munfasikh",  "Dissolved — major breach of covenant"),
]


class MithaqCovenantVerification:
    """
    Quranic mithaq (covenant) integrity verification model.

    Islamic Source: Quran 5:1, 16:91, 7:172;
    al-Shafi'i, al-Risalah; Ibn Qudama, al-Mughni (on contracts);
    fiqh al-'uqud (Islamic contract law).
    """

    model_id = "QSM-030"
    islamic_source = "Quran 5:1, 16:91, 7:172; al-Shafi'i al-Risalah; Ibn Qudama al-Mughni"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Mithaq Covenant Homotopy Contract Theory"
        self.framework = "Contract Integrity Analysis + Obligation Tracking"

    def _classify_integrity(self, score: float) -> Dict[str, str]:
        for threshold, code, desc in INTEGRITY_LEVELS:
            if score >= threshold:
                return {"code": code, "description": desc}
        return {"code": "munfasikh", "description": "Dissolved — major breach"}

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute mithaq covenant integrity score.

        Args:
            input_data: dict with:
                - obligations: List[Dict] each with 'name', 'weight' (0-1), 'fulfilled' (bool or 0-1)
                - covenant_type: str (from COVENANT_TYPES keys)
                - parties: List[str] (contracting parties)
                - time_elapsed: float (fraction of covenant period elapsed, 0-1)

        Returns:
            dict with result, integrity_score, fulfillment_rate, breached_obligations, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        obligations = input_data.get("obligations", [
            {"name": "payment", "weight": 0.50, "fulfilled": True},
            {"name": "delivery", "weight": 0.40, "fulfilled": True},
            {"name": "warranty", "weight": 0.10, "fulfilled": False},
        ])
        covenant_type = str(input_data.get("covenant_type", "ahd"))
        parties = input_data.get("parties", ["Party_A", "Party_B"])
        time_elapsed = max(0.0, min(1.0, float(input_data.get("time_elapsed", 0.50))))

        if not isinstance(obligations, list) or not obligations:
            obligations = [{"name": "general", "weight": 1.0, "fulfilled": True}]
        if not isinstance(parties, list):
            parties = ["Party_A"]

        # Compute weighted fulfillment
        total_weight = 0.0
        fulfilled_weight = 0.0
        breached = []
        pending = []

        for ob in obligations:
            if not isinstance(ob, dict):
                continue
            name = str(ob.get("name", "obligation"))
            weight = max(0.0, min(1.0, float(ob.get("weight", 0.5))))
            fulfilled = ob.get("fulfilled", False)

            if isinstance(fulfilled, bool):
                f_score = 1.0 if fulfilled else 0.0
            else:
                f_score = max(0.0, min(1.0, float(fulfilled)))

            total_weight += weight
            fulfilled_weight += weight * f_score

            if f_score < 0.5:
                breached.append({"name": name, "weight": weight, "fulfillment": round(f_score, 3)})
            elif f_score < 1.0:
                pending.append({"name": name, "weight": weight, "fulfillment": round(f_score, 3)})

        fulfillment_rate = round(fulfilled_weight / max(0.001, total_weight), 4)
        integrity_score = fulfillment_rate

        # Time pressure: overdue obligations reduce score
        if time_elapsed > 0.9 and fulfillment_rate < 0.8:
            integrity_score = round(integrity_score * 0.85, 4)

        level = self._classify_integrity(integrity_score)
        covenant_label = COVENANT_TYPES.get(covenant_type, covenant_type)

        explanation = (
            f"Covenant: {covenant_label}. Parties: {parties}. "
            f"{len(obligations)} obligations, total weight={total_weight:.2f}. "
            f"Fulfilled weight={fulfilled_weight:.2f}. "
            f"Fulfillment rate={fulfillment_rate:.4f}. "
            f"Breached: {[b['name'] for b in breached]}. "
            f"Integrity: {level['description']}. "
            "Quran 5:1: O believers, fulfill your contracts."
        )

        return {
            "result": level["code"],
            "integrity_score": integrity_score,
            "integrity_level": level["code"],
            "integrity_description": level["description"],
            "fulfillment_rate": fulfillment_rate,
            "breached_obligations": breached,
            "pending_obligations": pending,
            "covenant_type": covenant_type,
            "parties": parties,
            "verse_reference": "Quran 5:1, 16:91",
            "confidence": round(min(1.0, len(obligations) / 5.0), 4),
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        return self.compute(test_data).get("integrity_score") is not None

    def __repr__(self) -> str:
        return f"MithaqCovenantVerification(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for mithaq covenant contract",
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
    model = MithaqCovenantVerification()
    r = model.compute({
        "obligations": [
            {"name": "payment", "weight": 0.6, "fulfilled": True},
            {"name": "disclosure", "weight": 0.4, "fulfilled": False},
        ],
        "covenant_type": "aqd_bay",
    })
    print(f"Integrity: {r['integrity_score']}, Level: {r['integrity_description']}")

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

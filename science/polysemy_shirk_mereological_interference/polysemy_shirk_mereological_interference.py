#!/usr/bin/env python3
"""PolysemyShirkMereologicalInterference: Mereological interference for Quranic shirk.

Shirk (شرك) in Lisan al-Arab: association/partnership (المشاركة), making something a
partner (جعل شريكًا), trap/snare (الفخ), net (الحبالة). In theology, shirk is the
improper partitioning of divine attributes — treating creation as co-participants
in divinity, which creates improper mereological overlap.
"""
from typing import Any, Dict, List, Optional


class PolysemyShirkMereologicalInterference:
    """Mereological interference model for shirk.

    Islamic source: إِنَّ اللَّهَ لَا يَغْفِرُ أَن يُشْرَكَ بِهِ (النساء:٤٨) — لسان العرب: شرك: المشاركة، جعل شريكًا، الفخ، الحبالة
    """

    model_id = "QSM-739"
    islamic_source = "إِنَّ اللَّهَ لَا يَغْفِرُ أَن يُشْرَكَ بِهِ (النساء:٤٨) — لسان العرب: شرك: المشاركة، جعل شريكًا، الفخ، الحبالة"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    CONTEXT_MAP = {
        "theological": {
            "shirk_sense":      "association_with_allah",
            "interference_type": "improper_overlap_of_divinity",
            "tawhid_violation":  True,
        },
        "commercial": {
            "shirk_sense":      "business_partnership",
            "interference_type": "proper_partition_agreement",
            "tawhid_violation":  False,
        },
        "hunting": {
            "shirk_sense":      "trap_snare",
            "interference_type": "physical_entanglement",
            "tawhid_violation":  False,
        },
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Shirk Mereological Interference"
        self.framework = "Mereological interference: proper partition vs improper overlap of divinity attributes"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Mereology: proper_part(x,y) vs overlap(x,y)",
            "Tawhid: divine attributes form a closed partitionless whole",
            "Shirk interference: overlap_coefficient = partners/(partners+1)",
            "Proper partition: commercial partnership — non-interfering division",
            "Improper overlap: theological shirk — creating false co-participants",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "overlap_coefficient = partners / (partners + 1) for theological shirk",
            "tawhid_violation = True iff context=theological AND partners > 0",
            "overlap_coefficient = 0 iff partners=0 (no shirk)",
            "commercial/hunting: tawhid_violation=False, no improper overlap",
            "theological limit: overlap → 1 as partners → ∞",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute mereological interference analysis for shirk.

        Parameters
        ----------
        inputs:
            context  : str — 'theological', 'commercial', 'hunting'.
            partners : int — number of associated partners (used in theological).

        Returns
        -------
        dict with keys:
            shirk_sense         : str   — specific meaning.
            interference_type   : str   — type of mereological interference.
            tawhid_violation    : bool  — True if this constitutes shirk in theology.
            overlap_coefficient : float — degree of improper overlap [0,1].
        """
        context: str = inputs.get("context", "theological")
        partners: int = int(inputs.get("partners", 1))

        context_data = self.CONTEXT_MAP.get(context, self.CONTEXT_MAP["theological"])

        # Overlap coefficient only meaningful for theological shirk
        if context == "theological" and partners > 0:
            overlap_coefficient = partners / (partners + 1)
            tawhid_violation = True
        elif context == "theological" and partners == 0:
            overlap_coefficient = 0.0
            tawhid_violation = False
        else:
            overlap_coefficient = 0.0
            tawhid_violation = context_data["tawhid_violation"]

        return {
            "shirk_sense": context_data["shirk_sense"],
            "interference_type": context_data["interference_type"],
            "tawhid_violation": tawhid_violation,
            "overlap_coefficient": overlap_coefficient,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: theological+partners=1 → tawhid_violation=True
        r = self.compute({"context": "theological", "partners": 1})
        checks.append({
            "name": "theological_partners_violation",
            "passed": r["tawhid_violation"] is True,
            "detail": "Theological shirk with partners should violate tawhid",
        })

        # Check 2: commercial → tawhid_violation=False
        r2 = self.compute({"context": "commercial", "partners": 2})
        checks.append({
            "name": "commercial_no_violation",
            "passed": r2["tawhid_violation"] is False,
            "detail": "Commercial partnership should not violate tawhid",
        })

        # Check 3: hunting → tawhid_violation=False
        r3 = self.compute({"context": "hunting"})
        checks.append({
            "name": "hunting_no_violation",
            "passed": r3["tawhid_violation"] is False,
            "detail": "Hunting (trap/snare) should not violate tawhid",
        })

        # Check 4: overlap_coefficient in [0,1]
        checks.append({
            "name": "overlap_range",
            "passed": 0.0 <= r["overlap_coefficient"] <= 1.0,
            "detail": "Overlap coefficient must be in [0,1]",
        })

        # Check 5: more partners → higher overlap_coefficient
        r4 = self.compute({"context": "theological", "partners": 3})
        checks.append({
            "name": "more_partners_more_overlap",
            "passed": r4["overlap_coefficient"] > r["overlap_coefficient"],
            "detail": "More partners should increase overlap_coefficient",
        })

        # Check 6: theological+partners=0 → no violation
        r5 = self.compute({"context": "theological", "partners": 0})
        checks.append({
            "name": "zero_partners_no_violation",
            "passed": r5["tawhid_violation"] is False and r5["overlap_coefficient"] == 0.0,
            "detail": "Zero partners means no shirk (no tawhid violation)",
        })

        # Check 7: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "النساء" in self.islamic_source,
            "detail": "Surah Al-Nisa reference is declared",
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

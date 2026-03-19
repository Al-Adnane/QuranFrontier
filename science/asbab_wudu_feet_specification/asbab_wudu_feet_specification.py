#!/usr/bin/env python3
"""AsbabWuduFeetSpecification: Ritual action specification for wudu feet ruling (QSM-747).

Occasion of Revelation: Al-Maidah 5:6. The Companions differed on whether
the feet in wudu should be washed (ghasl) or wiped (mash). The grammatical
dual reading of the verse (nasb vs jarr) determines the ruling. Modelled as
a binary decision with fiqh precedence where grammatical case is primary and
wearing khuff (leather socks) creates an exception.
"""
from typing import Any, Dict, List, Optional


class AsbabWuduFeetSpecification:
    """Ritual action specification for wudu: wash vs wipe feet.

    Islamic source: أسباب نزول المائدة:٦ — اختلاف في غسل الأرجل ومسحها
    — أسباب النزول للواحدي.
    """

    model_id = "QSM-747"
    islamic_source = (
        "أسباب نزول المائدة:٦ — اختلاف في غسل الأرجل ومسحها "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    WASH_WATER_ML = 300.0
    WIPE_WATER_ML = 10.0

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Wudu Feet Specification"
        self.framework = "Ritual action specification: binary wash/wipe with fiqh precedence"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Decision function: f(grammatical_reading, khuff) → {wash, wipe}",
            "Primary rule: nasb ∧ ¬khuff → wash (300 ml)",
            "Exception rule: jarr ∨ khuff → wipe (10 ml)",
            "Water economy: Δwater = wash_ml - wipe_ml = 290 ml saved by wiping",
            "Madhab modulates interpretation within grammatical constraint",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "action = 'wash' if (nasb and not khuff) else 'wipe'",
            "water_amount_ml = 300.0 if action == 'wash' else 10.0",
            "covering_detail = khuff (bool flag for khuff allowance)",
            "ruling = grammatical_reading + '_reading_' + madhab",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute the wudu feet action based on grammatical reading and context.

        Parameters
        ----------
        inputs:
            grammatical_reading : str  — 'nasb' (accusative) or 'jarr' (genitive).
            madhab              : str  — school of jurisprudence (informational).
            wearing_khuff       : bool — whether leather socks are being worn.

        Returns
        -------
        dict with keys:
            action          : str   — 'wash' or 'wipe'.
            water_amount_ml : float — water used in ml.
            covering_detail : bool  — whether khuff ruling applies.
            ruling          : str   — summary ruling string.
        """
        grammatical_reading: str = str(inputs.get("grammatical_reading", "nasb")).lower()
        madhab: str = str(inputs.get("madhab", "shafii"))
        wearing_khuff: bool = bool(inputs.get("wearing_khuff", False))

        if grammatical_reading not in ("nasb", "jarr"):
            grammatical_reading = "nasb"

        # Primary: nasb without khuff → wash; jarr or khuff → wipe
        if grammatical_reading == "nasb" and not wearing_khuff:
            action = "wash"
            water_amount_ml = self.WASH_WATER_ML
        else:
            action = "wipe"
            water_amount_ml = self.WIPE_WATER_ML

        covering_detail = wearing_khuff
        ruling = f"{grammatical_reading}_reading_{madhab}"

        return {
            "action": action,
            "water_amount_ml": water_amount_ml,
            "covering_detail": covering_detail,
            "ruling": ruling,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_wash = self.compute({"grammatical_reading": "nasb", "wearing_khuff": False})
        r_wipe_jarr = self.compute({"grammatical_reading": "jarr", "wearing_khuff": False})
        r_wipe_khuff = self.compute({"grammatical_reading": "nasb", "wearing_khuff": True})

        # Check 1: nasb without khuff → wash
        checks.append({
            "name": "nasb_no_khuff_wash",
            "passed": r_wash["action"] == "wash",
            "detail": "Nasb reading without khuff requires washing feet",
        })

        # Check 2: jarr → wipe
        checks.append({
            "name": "jarr_wipe",
            "passed": r_wipe_jarr["action"] == "wipe",
            "detail": "Jarr reading requires wiping",
        })

        # Check 3: khuff overrides to wipe
        checks.append({
            "name": "khuff_wipe",
            "passed": r_wipe_khuff["action"] == "wipe",
            "detail": "Wearing khuff allows wiping regardless of reading",
        })

        # Check 4: wash uses more water than wipe
        checks.append({
            "name": "water_economy",
            "passed": r_wash["water_amount_ml"] > r_wipe_jarr["water_amount_ml"],
            "detail": "Washing uses more water than wiping",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                verse_key = f"{m.group(1)}:{m.group(2)}"
                return {'asbab': cc.get_asbab(verse_key)}
            return {'asbab': {}}
        except Exception:
            return {}

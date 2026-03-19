#!/usr/bin/env python3
"""QiraatArjulakumArjulikumMaida: Morphosyntactic case governance for ritual action.

Surah Al-Maida 5:6 (wudu verse) has two readings:
  - Nasb (accusative): وَأَرْجُلَكُمْ — governed by اغسلوا (wash), requiring ghusl (full washing)
  - Jarr (genitive): وَأَرْجُلِكُمْ — governed by امسحوا (wipe), requiring mash (wiping)

The case ending (tashkeel) directly determines the syntactic governor
and thus the fiqh ruling for the ritual treatment of the feet.
"""
from typing import Any, Dict, List, Optional


class QiraatArjulakumArjulikumMaida:
    """Morphosyntactic case governance model for arjulakum/arjulikum in Al-Maida 5:6.

    Islamic source: سورة المائدة:٦ — وَأَرْجُلَكُمْ (حفص: نصب، يقتضي الغسل) vs وَأَرْجُلِكُمْ (ورش/كسر)
    — النشر في القراءات العشر
    """

    model_id = "QSM-704"
    islamic_source = (
        "سورة المائدة:٦ — وَأَرْجُلَكُمْ (حفص: نصب، يقتضي الغسل) vs وَأَرْجُلِكُمْ (ورش/كسر: جر، يقتضي المسح) "
        "— النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Arjulakum Arjulikum Maida"
        self.framework = "Morphosyntactic case governance: accusative (nasb) vs genitive (jarr) determines ritual action"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Case grammar: N -> {nominative, accusative, genitive}",
            "Government: accusative -> governed by transitive wash verb",
            "Government: genitive -> governed by wipe verb via conjunction",
            "Water quantity: ghusl ~0.5L, mash ~0.05L",
            "Ritual action mapping: case -> governor -> action -> water_volume",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Case(acc) => Gov(wash) => action=ghusl",
            "Case(gen) => Gov(wipe) => action=mash",
            "Gov: N -> {nominative, accusative, genitive}",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute ritual ruling based on morphosyntactic case.

        Parameters
        ----------
        inputs:
            case     : str — "nasb" (accusative) or "jarr" (genitive)
            body_part: str — the body part being governed (default "feet")

        Returns
        -------
        dict with keys:
            ritual_action  : str   — "wash" or "wipe"
            water_used_liters: float — estimated water volume
            governing_verb : str   — Arabic verb governing the case
            fiqh_ruling    : str   — "ghusl" or "mash"
        """
        case: str = inputs.get("case", "nasb")
        body_part: str = inputs.get("body_part", "feet")

        if case == "nasb":
            ritual_action = "wash"
            water_used_liters = 0.5
            governing_verb = "ighsilu"
            fiqh_ruling = "ghusl"
        else:  # jarr
            ritual_action = "wipe"
            water_used_liters = 0.05
            governing_verb = "imsha"
            fiqh_ruling = "mash"

        return {
            "ritual_action": ritual_action,
            "water_used_liters": water_used_liters,
            "governing_verb": governing_verb,
            "fiqh_ruling": fiqh_ruling,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_nasb = self.compute({"case": "nasb", "body_part": "feet"})
        r_jarr = self.compute({"case": "jarr", "body_part": "feet"})

        # Check 1: nasb → ghusl
        checks.append({
            "name": "nasb_ghusl",
            "passed": r_nasb["fiqh_ruling"] == "ghusl" and r_nasb["ritual_action"] == "wash",
            "detail": "Accusative case yields ghusl (washing) ruling",
        })

        # Check 2: jarr → mash
        checks.append({
            "name": "jarr_mash",
            "passed": r_jarr["fiqh_ruling"] == "mash" and r_jarr["ritual_action"] == "wipe",
            "detail": "Genitive case yields mash (wiping) ruling",
        })

        # Check 3: ghusl uses more water than mash
        checks.append({
            "name": "ghusl_more_water",
            "passed": r_nasb["water_used_liters"] > r_jarr["water_used_liters"],
            "detail": "Washing uses more water than wiping",
        })

        # Check 4: water volumes are positive
        checks.append({
            "name": "water_positive",
            "passed": r_nasb["water_used_liters"] > 0 and r_jarr["water_used_liters"] > 0,
            "detail": "Water volumes are positive",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "المائدة" in self.islamic_source,
            "detail": "Islamic source references Al-Maida",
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
                return {'qiraat_variants': cc.get_qiraat_variants(verse_key)}
            return {'qiraat_variants': cc.get_qiraat_variants('1:1')}
        except Exception:
            return {}

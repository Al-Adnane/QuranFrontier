#!/usr/bin/env python3
"""PolysemyQalbEmbodiedCognition: Embodied cognition model for Quranic qalb.

Qalb (قلب) in Lisan al-Arab: the organ/heart (العضو), intellect/reason (العقل),
conscience (الضمير), turning/transformation (الانقلاب). The Quran uses qalb as
the seat of cognition and spiritual receptivity. The metonymy HEART→MIND is
a cross-cultural primary metaphor grounded in embodied experience.
"""
from typing import Any, Dict, List, Optional


class PolysemyQalbEmbodiedCognition:
    """Embodied cognition model for qalb with container schema and metonymy.

    Islamic source: أَفَلَا يَتَدَبَّرُونَ الْقُرْآنَ أَمْ عَلَىٰ قُلُوبٍ أَقْفَالُهَا (محمد:٢٤) — لسان العرب: قلب: العضو، العقل، الضمير، الانقلاب
    """

    model_id = "QSM-732"
    islamic_source = "أَفَلَا يَتَدَبَّرُونَ الْقُرْآنَ أَمْ عَلَىٰ قُلُوبٍ أَقْفَالُهَا (محمد:٢٤) — لسان العرب: قلب: العضو، العقل، الضمير، الانقلاب"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    CONTEXT_MAP = {
        "physical":       ("heart_organ",    "ORGAN→COGNITIVE_SEAT",  0.9),
        "cognitive":      ("intellect",      "ORGAN→MIND",            0.8),
        "spiritual":      ("conscience",     "ORGAN→SPIRITUAL_CENTRE", 0.85),
        "transformative": ("turning",        "CONTAINER→TRANSFORMATION", 0.7),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Polysemy Qalb Embodied Cognition"
        self.framework = "Embodied cognition: organ → psychological state via metonymy; container schema"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Metonymy: HEART (organ) stands for MIND (function) — PART→WHOLE",
            "Container schema: qalb as container for understanding/meaning",
            "Sealing (qafala): lock on container → cognitive_access = 0",
            "cognitive_access = 1.0 - sealing_index",
            "Embodied grounding: heartbeat/pumping experience → metaphor for cognitive activity",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "sealing_index = 1.0 if locked else 0.0",
            "cognitive_access = 1.0 - sealing_index",
            "qalb_sense = CONTEXT_MAP[usage_context].sense",
            "metonymy_type = CONTEXT_MAP[usage_context].metonymy",
            "transformative context → turning/change sense (inqilab)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute embodied cognition analysis for qalb.

        Parameters
        ----------
        inputs:
            usage_context : str  — physical/cognitive/spiritual/transformative.
            locked        : bool — whether qafala (lock/seal) is present in verse.

        Returns
        -------
        dict with keys:
            qalb_sense      : str   — specific meaning in this context.
            metonymy_type   : str   — type of metonymic extension.
            cognitive_access: float — degree of cognitive openness [0,1].
            sealing_index   : float — degree of sealing [0,1].
        """
        usage_context: str = inputs.get("usage_context", "cognitive")
        locked: bool = bool(inputs.get("locked", False))

        context_data = self.CONTEXT_MAP.get(usage_context, self.CONTEXT_MAP["cognitive"])
        qalb_sense, metonymy_type, base_access = context_data

        sealing_index = 1.0 if locked else 0.0
        cognitive_access = 1.0 - sealing_index

        return {
            "qalb_sense": qalb_sense,
            "metonymy_type": metonymy_type,
            "cognitive_access": cognitive_access,
            "sealing_index": sealing_index,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: locked=True → sealing_index=1.0
        r = self.compute({"usage_context": "cognitive", "locked": True})
        checks.append({
            "name": "locked_sealing_one",
            "passed": r["sealing_index"] == 1.0,
            "detail": "Locked qalb (qafala) should have sealing_index=1.0",
        })

        # Check 2: locked=True → cognitive_access=0.0
        checks.append({
            "name": "locked_access_zero",
            "passed": r["cognitive_access"] == 0.0,
            "detail": "Locked qalb should have cognitive_access=0.0",
        })

        # Check 3: locked=False → cognitive_access=1.0
        r2 = self.compute({"usage_context": "cognitive", "locked": False})
        checks.append({
            "name": "unlocked_access_one",
            "passed": r2["cognitive_access"] == 1.0,
            "detail": "Unlocked qalb should have cognitive_access=1.0",
        })

        # Check 4: transformative → turning sense
        r3 = self.compute({"usage_context": "transformative"})
        checks.append({
            "name": "transformative_turning",
            "passed": r3["qalb_sense"] == "turning",
            "detail": "Transformative context should yield turning/change sense",
        })

        # Check 5: cognitive_access = 1 - sealing_index always
        checks.append({
            "name": "access_complement",
            "passed": abs(r["cognitive_access"] + r["sealing_index"] - 1.0) < 1e-9,
            "detail": "cognitive_access + sealing_index must equal 1.0",
        })

        # Check 6: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "محمد" in self.islamic_source,
            "detail": "Surah Muhammad reference is declared",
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

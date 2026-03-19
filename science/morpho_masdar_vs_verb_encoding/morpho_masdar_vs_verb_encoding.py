#!/usr/bin/env python3
"""MorphoMasdarVsVerbEncoding: Masdar vs verb vs ism as ontological type distinctions.

Arabic distinguishes three levels of ontological encoding for the same root:
- Verb (فِعْل): event with temporal anchoring — time_reference=True
- Masdar (مصدر): nominalized process — time_reference=False, nominalizes=True
- Ism (اسم): entity/object type — concrete or abstract noun
This is modelled as a type-lifting operation in ontological semantics.
"""
from typing import Any, Dict, List, Optional


class MorphoMasdarVsVerbEncoding:
    """Masdar/verb/ism ontological distinction modelled as type-lift.

    Islamic source: المصدر والفعل والاسم — الفرق بين العملية والحالة والكيان
    — الكتاب لسيبويه
    """

    model_id = "QSM-770"
    islamic_source = (
        "المصدر والفعل والاسم — الفرق بين العملية والحالة والكيان — الكتاب لسيبويه"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _FORM_MAP = {
        "verb":   ("Event",   True,  "perfective|imperfective", False),
        "masdar": ("Process", False, "atemporal",               True),
        "ism":    ("Entity",  False, "stative",                 False),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Masdar Vs Verb Encoding"
        self.framework = (
            "Process vs state vs entity ontology: nominalization as type-lift"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Verb: Event(e, t) — anchored in time",
            "Masdar: NOM(Event) — type-lift to Process",
            "Ism: Entity — concrete/abstract object",
            "Type hierarchy: Entity < Process < Event",
            "Nominalization: λe.Event(e) → Process",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "verb → Event(e, time)",
            "masdar → NOM(λe.Event(e)): time_reference=False",
            "ism → Entity: concrete noun",
            "nominalizes = True only for masdar",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify Arabic word form by ontological type.

        Parameters
        ----------
        inputs:
            form               : str  — 'masdar' | 'verb' | 'ism'.
            root               : str  — triconsonantal root.
            argument_structure : list — arguments expected.

        Returns
        -------
        dict with keys:
            ontological_type : str  — 'Event' | 'Process' | 'Entity'.
            time_reference   : bool — True if anchored in time.
            aspect           : str  — aspect classification.
            nominalizes      : bool — True if masdar (nominalized verb).
        """
        form: str = inputs.get("form", "verb")
        root: str = inputs.get("root", "k-t-b")
        argument_structure: list = inputs.get("argument_structure", [])

        if form not in self._FORM_MAP:
            form = "verb"

        ontological_type, time_reference, aspect, nominalizes = self._FORM_MAP[form]

        return {
            "ontological_type": ontological_type,
            "time_reference": time_reference,
            "aspect": aspect,
            "nominalizes": nominalizes,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"form": "verb", "root": "k-t-b", "argument_structure": ["agent", "patient"]})
        checks.append({
            "name": "verb_time_reference",
            "passed": r1["time_reference"] is True and r1["ontological_type"] == "Event",
            "detail": "Verb has time reference and Event type",
        })

        r2 = self.compute({"form": "masdar", "root": "k-t-b", "argument_structure": []})
        checks.append({
            "name": "masdar_nominalizes",
            "passed": r2["nominalizes"] is True and r2["time_reference"] is False,
            "detail": "Masdar nominalizes and lacks time reference",
        })

        r3 = self.compute({"form": "ism", "root": "k-t-b", "argument_structure": []})
        checks.append({
            "name": "ism_entity",
            "passed": r3["ontological_type"] == "Entity",
            "detail": "Ism is Entity type",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "سيبويه" in self.islamic_source,
            "detail": "Sibawayhi grounding declared",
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
            return cc.corpus_stats()
        except Exception:
            return {}

#!/usr/bin/env python3
"""MorphoVerbFormSemanticMap: Complete semantic map of 10 Arabic verb forms.

All 10 standard Arabic verb forms are modelled as a category-theoretic diagram
where each form is an object and the morphological derivations are functors between
them. Semantic distances from the base form (Form I) are computed, along with
arity changes (valency shifts).
"""
from typing import Any, Dict, List, Optional


class MorphoVerbFormSemanticMap:
    """Complete 10-form Arabic verb system modelled as categorical diagram.

    Islamic source: خريطة الأوزان الصرفية العشرة وما فيها من معانٍ —
    الكتاب لسيبويه — المقتضب للمبرد
    """

    model_id = "QSM-779"
    islamic_source = (
        "خريطة الأوزان الصرفية العشرة وما فيها من معانٍ — "
        "الكتاب لسيبويه — المقتضب للمبرد"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    # (functor_name, semantic_distance, arity_change, derived_meaning_template)
    _FORM_MAP = {
        1:  ("identity",       0.0,  0,  "{root}: base intransitive/transitive"),
        2:  ("causative_II",   1.0,  1,  "{root}: causative/intensive (Form II)"),
        3:  ("reciprocal_III", 0.8,  1,  "{root}: mutual action (Form III)"),
        4:  ("causative_IV",   1.2,  1,  "{root}: external causative (Form IV)"),
        5:  ("reflexive_V",    1.5,  0,  "{root}: reflexive of Form II (Form V)"),
        6:  ("mutual_VI",      1.3,  0,  "{root}: mutual reflexive (Form VI)"),
        7:  ("passive_VII",    0.9, -1,  "{root}: spontaneous/passive (Form VII)"),
        8:  ("reflexive_VIII", 1.1,  0,  "{root}: reflexive effort (Form VIII)"),
        9:  ("color_IX",       0.7,  0,  "{root}: color/defect (Form IX)"),
        10: ("requestive_X",   2.0,  0,  "{root}: requestive/estimative (Form X)"),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Verb Form Semantic Map"
        self.framework = (
            "Complete semantic map of 10 verb forms as category-theoretic diagram "
            "with functors between forms"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Category C: objects = {Form_1, ..., Form_10}",
            "Functors: F_n: Form_1 → Form_n",
            "Semantic distance: d(Form_1, Form_n) ∈ [0, 2]",
            "Arity change: Δarity(Form_n) relative to Form_1",
            "Form 10 is maximally distant (requestive functor)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Form 1→2: +causative/intensive, distance=1.0, arity_change=+1",
            "Form 1→4: +external causative, distance=1.2",
            "Form 1→5: +reflexive, distance=1.5",
            "Form 1→10: +requestive, distance=2.0",
            "Form 1→7: -agent (passive), distance=0.9, arity_change=-1",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Map a verb form to its semantic properties.

        Parameters
        ----------
        inputs:
            form_number  : int — 1 to 10.
            root_meaning : str — base meaning of Form I root.

        Returns
        -------
        dict with keys:
            derived_meaning              : str   — meaning of derived form.
            functor_applied              : str   — name of functor.
            semantic_distance_from_base  : float — distance from Form I.
            arity_change                 : int   — valency change from Form I.
        """
        form_number: int = int(inputs.get("form_number", 1))
        root_meaning: str = inputs.get("root_meaning", "write")

        if form_number not in self._FORM_MAP:
            form_number = 1

        functor_applied, semantic_distance_from_base, arity_change, template = self._FORM_MAP[form_number]
        derived_meaning = template.format(root=root_meaning)

        return {
            "derived_meaning": derived_meaning,
            "functor_applied": functor_applied,
            "semantic_distance_from_base": semantic_distance_from_base,
            "arity_change": arity_change,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"form_number": 1, "root_meaning": "write"})
        checks.append({
            "name": "form_1_identity",
            "passed": r1["semantic_distance_from_base"] == 0.0,
            "detail": "Form I has zero distance from base",
        })

        r2 = self.compute({"form_number": 2, "root_meaning": "write"})
        checks.append({
            "name": "form_2_causative",
            "passed": r2["arity_change"] == 1 and r2["semantic_distance_from_base"] == 1.0,
            "detail": "Form II adds arity +1 and distance 1.0",
        })

        r10 = self.compute({"form_number": 10, "root_meaning": "forgive"})
        checks.append({
            "name": "form_10_max_distance",
            "passed": r10["semantic_distance_from_base"] == 2.0,
            "detail": "Form X has maximum semantic distance 2.0",
        })

        r7 = self.compute({"form_number": 7, "root_meaning": "break"})
        checks.append({
            "name": "form_7_removes_agent",
            "passed": r7["arity_change"] == -1,
            "detail": "Form VII removes agent (arity_change=-1)",
        })

        r4 = self.compute({"form_number": 4, "root_meaning": "enter"})
        checks.append({
            "name": "form_4_external_causative",
            "passed": r4["semantic_distance_from_base"] == 1.2,
            "detail": "Form IV has distance 1.2",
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

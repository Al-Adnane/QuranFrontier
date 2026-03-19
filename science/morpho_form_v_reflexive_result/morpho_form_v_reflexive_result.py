#!/usr/bin/env python3
"""MorphoFormVReflexiveResult: Form V (تَفَعَّلَ) as reflexive application of Form II.

Form V is the reflexive counterpart of Form II: Refl(F_II(V)). The subject undergoes
the causative action on itself, often with gradual achievement (tafaala-type) or
significant effort (takallafa-type). Result-state focus is characteristic.
"""
from typing import Any, Dict, List, Optional


class MorphoFormVReflexiveResult:
    """Form V tafa'ala modelled as reflexive functor of Form II.

    Islamic source: باب التفعّل (تَفَعَّلَ) — سيبويه: للمطاوعة والتكلف
    والتدرج — شرح الكافية للرضي
    """

    model_id = "QSM-764"
    islamic_source = (
        "باب التفعّل (تَفَعَّلَ) — سيبويه: للمطاوعة والتكلف والتدرج — "
        "شرح الكافية للرضي"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Form V Reflexive Result"
        self.framework = (
            "Reflexive functor: Refl(F_II(V)) = self-application of causative; "
            "result-state encoding"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Refl(F_II(V)) = λ_x.CAUSE(x, V(x))",
            "Subject is both agent and patient: reflexivity",
            "Gradual achievement: progressive result state",
            "Effort: takallafa-type requires volitional cost",
            "Muta'awa (receptive): response to Form II action",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F_V(V) = Refl(F_II(V)) = λx.(F_II(V))(x,x)",
            "reflexivity = subject_is_patient",
            "effort_required = True if takallafa-type",
            "result_state = achieved property after gradual process",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply Form V reflexive functor.

        Parameters
        ----------
        inputs:
            form_ii_verb      : str  — Form II verb being reflexivized.
            subject_is_patient: bool — subject undergoes own action.
            gradual           : bool — achievement is progressive.

        Returns
        -------
        dict with keys:
            form_v_meaning  : str  — reflexive/result meaning.
            reflexivity     : bool — True if subject_is_patient.
            effort_required : bool — True for takallafa-type effort.
            result_state    : str  — the achieved end-state.
        """
        form_ii_verb: str = inputs.get("form_ii_verb", "teach")
        subject_is_patient: bool = bool(inputs.get("subject_is_patient", True))
        gradual: bool = bool(inputs.get("gradual", False))

        reflexivity = subject_is_patient

        if gradual:
            effort_required = False
            form_v_meaning = f"gradually achieve {form_ii_verb} state"
            result_state = f"progressively_{form_ii_verb}ed"
        elif subject_is_patient:
            effort_required = True
            form_v_meaning = f"apply {form_ii_verb} to oneself (with effort)"
            result_state = f"self_{form_ii_verb}ed"
        else:
            effort_required = False
            form_v_meaning = f"receive result of {form_ii_verb} action"
            result_state = f"received_{form_ii_verb}"

        return {
            "form_v_meaning": form_v_meaning,
            "reflexivity": reflexivity,
            "effort_required": effort_required,
            "result_state": result_state,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"form_ii_verb": "purify", "subject_is_patient": True, "gradual": False})
        checks.append({
            "name": "reflexivity_when_patient",
            "passed": r1["reflexivity"] is True and r1["effort_required"] is True,
            "detail": "subject_is_patient yields reflexivity and effort",
        })

        r2 = self.compute({"form_ii_verb": "learn", "subject_is_patient": True, "gradual": True})
        checks.append({
            "name": "gradual_no_effort",
            "passed": r2["effort_required"] is False,
            "detail": "gradual=True yields no effort required",
        })

        r3 = self.compute({"form_ii_verb": "educate", "subject_is_patient": False, "gradual": False})
        checks.append({
            "name": "non_patient_no_reflexivity",
            "passed": r3["reflexivity"] is False,
            "detail": "subject_is_patient=False yields no reflexivity",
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

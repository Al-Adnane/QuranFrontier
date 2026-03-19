#!/usr/bin/env python3
"""MorphoFormXRequestiveEstimative: Form X (اسْتَفْعَلَ) as modal functor.

Form X prefixes ista- to the root encoding three semantic subtypes:
1. Requestive: subject requests/seeks the base action (istaghfara = seek forgiveness)
2. Estimative: subject considers/deems the object as having a property (istahsana = consider good)
3. Inchoative: subject enters/becomes the base state (istaqarra = become settled)
Each subtype maps to a distinct modal operator.
"""
from typing import Any, Dict, List, Optional


class MorphoFormXRequestiveEstimative:
    """Form X istaf'ala modelled as requestive/estimative modal functor.

    Islamic source: باب الاستفعال (اسْتَفْعَلَ) — سيبويه: للطلب وعدّ الشيء
    كذا — شرح الكافية للرضي
    """

    model_id = "QSM-768"
    islamic_source = (
        "باب الاستفعال (اسْتَفْعَلَ) — سيبويه: للطلب وعدّ الشيء كذا — "
        "شرح الكافية للرضي"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _SUBTYPE_MAP = {
        "requestive": ("REQUEST", 0.8),
        "estimative": ("ESTIMATE", 0.5),
        "inchoative": ("BECOME", 0.3),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Form X Requestive Estimative"
        self.framework = (
            "Requestive/estimative modal functor: Request(V) or Consider(predicate)"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Requestive: REQUEST(subject, V(target))",
            "Estimative: ESTIMATE(subject, Prop(target))",
            "Inchoative: BECOME(subject, State)",
            "Modal operator: REQUEST | ESTIMATE | BECOME",
            "Deontic force: 0.8 requestive, 0.5 estimative, 0.3 inchoative",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F_X_req(V) = λs.REQUEST(s, V)",
            "F_X_est(P) = λs.ESTIMATE(s, P)",
            "F_X_inc(S) = λs.BECOME(s, S)",
            "deontic_force = 0.8 (requestive), 0.5 (estimative), 0.3 (inchoative)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply Form X modal functor.

        Parameters
        ----------
        inputs:
            semantic_subtype : str — 'requestive' | 'estimative' | 'inchoative'.
            subject          : str — the requesting/estimating entity.
            target           : str — what is requested or estimated.

        Returns
        -------
        dict with keys:
            form_x_meaning     : str   — derived meaning.
            modal_operator     : str   — REQUEST | ESTIMATE | BECOME.
            deontic_force      : float — strength of modal commitment.
            estimation_target  : str   — what is being estimated/requested.
        """
        semantic_subtype: str = inputs.get("semantic_subtype", "requestive")
        subject: str = inputs.get("subject", "agent")
        target: str = inputs.get("target", "thing")

        if semantic_subtype not in self._SUBTYPE_MAP:
            semantic_subtype = "requestive"

        modal_operator, deontic_force = self._SUBTYPE_MAP[semantic_subtype]

        if semantic_subtype == "requestive":
            form_x_meaning = f"{subject} seeks/requests {target}"
        elif semantic_subtype == "estimative":
            form_x_meaning = f"{subject} considers {target} as good/worthy"
        else:
            form_x_meaning = f"{subject} becomes/enters state of {target}"

        return {
            "form_x_meaning": form_x_meaning,
            "modal_operator": modal_operator,
            "deontic_force": deontic_force,
            "estimation_target": target,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"semantic_subtype": "requestive", "subject": "sinner", "target": "forgiveness"})
        checks.append({
            "name": "requestive_operator",
            "passed": r1["modal_operator"] == "REQUEST" and r1["deontic_force"] == 0.8,
            "detail": "requestive subtype maps to REQUEST with 0.8 deontic force",
        })

        r2 = self.compute({"semantic_subtype": "estimative", "subject": "judge", "target": "action"})
        checks.append({
            "name": "estimative_operator",
            "passed": r2["modal_operator"] == "ESTIMATE",
            "detail": "estimative subtype maps to ESTIMATE operator",
        })

        r3 = self.compute({"semantic_subtype": "inchoative", "subject": "traveler", "target": "settled"})
        checks.append({
            "name": "inchoative_operator",
            "passed": r3["modal_operator"] == "BECOME",
            "detail": "inchoative subtype maps to BECOME operator",
        })

        checks.append({
            "name": "deontic_force_decreasing",
            "passed": r1["deontic_force"] > r2["deontic_force"] > r3["deontic_force"],
            "detail": "requestive has highest deontic force",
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

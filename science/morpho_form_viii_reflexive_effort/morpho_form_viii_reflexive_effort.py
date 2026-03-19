#!/usr/bin/env python3
"""MorphoFormVIIIReflexiveEffort: Form VIII (افْتَعَلَ) as reflexive-effort/acquisition.

Form VIII inserts a -t- infix after the first radical. The subject acts on itself for
its own benefit (reflexive benefactive), often acquiring something (iktasaba = earned
for oneself). Effort cost is proportional to the effort_level parameter.
"""
from typing import Any, Dict, List, Optional


class MorphoFormVIIIReflexiveEffort:
    """Form VIII iftaala modelled as reflexive effort/acquisition functor.

    Islamic source: باب الافتعال (افْتَعَلَ) — سيبويه: للاتخاذ والتكلف
    والمطاوعة — المقتضب للمبرد
    """

    model_id = "QSM-767"
    islamic_source = (
        "باب الافتعال (افْتَعَلَ) — سيبويه: للاتخاذ والتكلف والمطاوعة — "
        "المقتضب للمبرد"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Form VIII Reflexive Effort"
        self.framework = (
            "Reflexive with effort/acquisition: subject acts on self for own benefit"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Reflexive benefactive: λx.DO_FOR_SELF(x, V(x))",
            "Acquisition: iktasaba = earned for oneself",
            "Effort cost: proportional to effort_level",
            "Self-benefit: reflexive_benefit = True",
            "effort_cost = effort_level * 0.5",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F_VIII(V) = λx.SELF_BENEFIT(x, V(x))",
            "reflexive_benefit = True",
            "acquisition = True for obtaining-type verbs",
            "effort_cost = effort_level * 0.5",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply Form VIII reflexive-effort functor.

        Parameters
        ----------
        inputs:
            base_verb    : str   — base verb being reflexivized.
            beneficiary  : str   — who benefits (should be the subject).
            effort_level : float — [0, 1] normalized effort required.

        Returns
        -------
        dict with keys:
            form_viii_meaning  : str   — reflexive-benefit meaning.
            reflexive_benefit  : bool  — always True (subject benefits).
            acquisition        : bool  — True for obtaining/earning actions.
            effort_cost        : float — effort_level * 0.5.
        """
        base_verb: str = inputs.get("base_verb", "earn")
        beneficiary: str = inputs.get("beneficiary", "self")
        effort_level: float = float(inputs.get("effort_level", 0.5))
        effort_level = max(0.0, min(1.0, effort_level))

        acquisition_verbs = {"earn", "gain", "acquire", "get", "obtain", "collect", "gather"}
        acquisition = base_verb.lower() in acquisition_verbs

        form_viii_meaning = f"{base_verb} for oneself (beneficiary: {beneficiary})"
        effort_cost = effort_level * 0.5

        return {
            "form_viii_meaning": form_viii_meaning,
            "reflexive_benefit": True,
            "acquisition": acquisition,
            "effort_cost": effort_cost,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"base_verb": "earn", "beneficiary": "zayd", "effort_level": 0.8})
        checks.append({
            "name": "reflexive_benefit_always_true",
            "passed": r1["reflexive_benefit"] is True,
            "detail": "Form VIII always yields reflexive benefit",
        })

        checks.append({
            "name": "acquisition_for_earn",
            "passed": r1["acquisition"] is True,
            "detail": "Earning verb yields acquisition=True",
        })

        checks.append({
            "name": "effort_cost_formula",
            "passed": abs(r1["effort_cost"] - 0.4) < 1e-9,
            "detail": "effort_cost = effort_level * 0.5",
        })

        r2 = self.compute({"base_verb": "speak", "beneficiary": "ali", "effort_level": 0.6})
        checks.append({
            "name": "non_acquisition_verb",
            "passed": r2["acquisition"] is False,
            "detail": "Non-acquisition verb yields acquisition=False",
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

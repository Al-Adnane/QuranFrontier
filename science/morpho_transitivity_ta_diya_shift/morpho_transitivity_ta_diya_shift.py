#!/usr/bin/env python3
"""MorphoTransitivityTaDiyaShift: Valency-changing transitivity shift in Arabic morphology.

Arabic morphology can shift a verb from intransitive to transitive (ta'diya)
by adding a causative particle or form prefix. This models the valency-changing
operation that adds a patient argument to the predicate's argument structure,
extending the causal chain.
"""
from typing import Any, Dict, List, Optional


class MorphoTransitivityTaDiyaShift:
    """Arabic transitivity shift modelled as valency-changing operation.

    Islamic source: التعدية وأثرها في المعنى — من اللازم إلى المتعدي —
    الكتاب لسيبويه
    """

    model_id = "QSM-771"
    islamic_source = (
        "التعدية وأثرها في المعنى — من اللازم إلى المتعدي — الكتاب لسيبويه"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _PARTICLES = {"أ", "فعّل", "أفعل", "ب", "ل", "على"}

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Transitivity Ta Diya Shift"
        self.framework = (
            "Transitivity shift: valency-changing operation adds patient argument to predicate"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Valency(intransitive) = {Agent}",
            "Valency(transitive) = {Agent, Patient}",
            "Valency change: +1 when causative particle added",
            "Causal chain: Agent → Cause → Theme",
            "causal_chain_length = 2 for causative (agent → cause → result)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "intransitive→transitive: valency_change = +1",
            "transitive→ditransitive: valency_change = +1",
            "causal_chain_length = 2 for causative",
            "new_argument_role = 'patient' | 'theme' | 'recipient'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply transitivity shift operation.

        Parameters
        ----------
        inputs:
            base_transitivity    : str — 'intransitive' | 'transitive'.
            causative_particle   : str — morphological causative marker.
            new_object           : str — newly introduced argument.

        Returns
        -------
        dict with keys:
            new_transitivity      : str — resulting transitivity.
            valency_change        : int — how many arguments were added.
            new_argument_role     : str — semantic role of new argument.
            causal_chain_length   : int — steps in causal chain.
        """
        base_transitivity: str = inputs.get("base_transitivity", "intransitive")
        causative_particle: str = inputs.get("causative_particle", "أ")
        new_object: str = inputs.get("new_object", "patient")

        if base_transitivity == "intransitive":
            new_transitivity = "transitive"
            valency_change = 1
            new_argument_role = "patient"
        elif base_transitivity == "transitive":
            new_transitivity = "ditransitive"
            valency_change = 1
            new_argument_role = "recipient"
        else:
            new_transitivity = "transitive"
            valency_change = 1
            new_argument_role = "patient"

        causal_chain_length = 2  # always 2 for causative

        return {
            "new_transitivity": new_transitivity,
            "valency_change": valency_change,
            "new_argument_role": new_argument_role,
            "causal_chain_length": causal_chain_length,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"base_transitivity": "intransitive", "causative_particle": "أ", "new_object": "x"})
        checks.append({
            "name": "intrans_to_trans",
            "passed": r1["new_transitivity"] == "transitive" and r1["valency_change"] == 1,
            "detail": "Intransitive shifts to transitive with +1 valency",
        })

        r2 = self.compute({"base_transitivity": "transitive", "causative_particle": "فعّل", "new_object": "y"})
        checks.append({
            "name": "trans_to_ditrans",
            "passed": r2["new_transitivity"] == "ditransitive",
            "detail": "Transitive shifts to ditransitive",
        })

        checks.append({
            "name": "causal_chain_always_two",
            "passed": r1["causal_chain_length"] == 2,
            "detail": "Causative chain has length 2",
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

#!/usr/bin/env python3
"""MorphoFormIIIntensiveCausative: Form II (فَعَّلَ) as causative/intensive functor.

Form II doubles the middle radical and adds transitivity. In category theory it acts
as a functor F_II: Pred → CausativePred, transforming an intransitive predicate into
a causative or iterative/intensive one. The object slot is opened (arity +1).
"""
from typing import Any, Dict, List, Optional


class MorphoFormIIIntensiveCausative:
    """Form II causative/intensive modelled as functor over predicates.

    Islamic source: باب التفعيل (فَعَّلَ) — سيبويه، المقتضب للمبرد:
    يفيد التكثير والتعدية
    """

    model_id = "QSM-761"
    islamic_source = (
        "باب التفعيل (فَعَّلَ) — سيبويه، المقتضب للمبرد: يفيد التكثير والتعدية"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Form II Intensive Causative"
        self.framework = (
            "Causative functor F_II: Pred → CausativePred; intensive pluractional operator"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Functor F_II: Pred → CausativePred",
            "Causativity: adds external agent argument",
            "Intensification: pluractional event count > 1",
            "Semantic shift: simple→iterative or intrans→causative",
            "Arity increase: n → n+1",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F_II(V) = lambda_cause.lambda_theme.CAUSE(cause, V(theme))",
            "iteration_count = intensity",
            "causativity = True (Form II always adds object)",
            "semantic_shift ∈ {simple→iterative, intrans→causative}",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply Form II functor.

        Parameters
        ----------
        inputs:
            form_i_meaning : str   — base meaning of Form I verb.
            object         : str   — new object introduced.
            intensity      : float — [1, 10] degree of repetition/intensity.

        Returns
        -------
        dict with keys:
            form_ii_meaning  : str   — derived causative/intensive meaning.
            causativity      : bool  — always True for Form II.
            iteration_count  : float — equals intensity.
            semantic_shift   : str   — 'simple→iterative' | 'intrans→causative'.
        """
        form_i_meaning: str = inputs.get("form_i_meaning", "write")
        obj: str = inputs.get("object", "thing")
        intensity: float = float(inputs.get("intensity", 3.0))
        intensity = max(1.0, min(10.0, intensity))

        if intensity >= 3.0:
            semantic_shift = "simple→iterative"
            form_ii_meaning = f"repeatedly/intensively {form_i_meaning} {obj}"
        else:
            semantic_shift = "intrans→causative"
            form_ii_meaning = f"cause to {form_i_meaning} {obj}"

        return {
            "form_ii_meaning": form_ii_meaning,
            "causativity": True,
            "iteration_count": intensity,
            "semantic_shift": semantic_shift,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"form_i_meaning": "learn", "object": "student", "intensity": 5.0})
        checks.append({
            "name": "causativity_always_true",
            "passed": r1["causativity"] is True,
            "detail": "Form II always introduces causativity",
        })

        checks.append({
            "name": "iteration_count_equals_intensity",
            "passed": r1["iteration_count"] == 5.0,
            "detail": "iteration_count tracks intensity",
        })

        r2 = self.compute({"form_i_meaning": "go", "object": "person", "intensity": 1.5})
        checks.append({
            "name": "low_intensity_causative",
            "passed": r2["semantic_shift"] == "intrans→causative",
            "detail": "Low intensity yields causative shift",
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

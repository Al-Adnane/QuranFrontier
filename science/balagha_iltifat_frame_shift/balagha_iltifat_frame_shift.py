#!/usr/bin/env python3
"""BalaghaIltifatFrameShift: Deictic shift via pronoun person change (iltifat).

Iltifat (الالتفات) is the classical Arabic rhetorical device of shifting grammatical
person mid-discourse — from third-person narration to direct second-person address,
or from first-person to third-person grandeur. Deictic shift theory models this as
a cognitive viewpoint reorientation that alters intimacy and distance.
"""
from typing import Any, Dict, List, Optional


class BalaghaIltifatFrameShift:
    """Deictic-shift model for Arabic iltifat (person-change) rhetoric.

    Islamic source: الالتفات — التحول من الغيبة إلى الخطاب أو المتكلم —
    الإيضاح للقزويني، دلائل الإعجاز للجرجاني
    """

    model_id = "QSM-781"
    islamic_source = (
        "الالتفات — التحول من الغيبة إلى الخطاب أو المتكلم — "
        "الإيضاح للقزويني، دلائل الإعجاز للجرجاني"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Iltifat Frame Shift"
        self.framework = (
            "Deictic shift theory: pronoun change as cognitive viewpoint reorientation"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Deictic shift: viewpoint(speaker) → viewpoint(addressee|narrator)",
            "Intimacy delta: Δi = intimacy(to_person) - intimacy(from_person)",
            "Cognitive distance: d(3rd)=1.0, d(2nd)=0.5, d(1st)=0.0",
            "Shift type classification: 6 possible directed transitions",
            "Rhetorical effect: function of (from, to) person pair",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "intimacy_rank: 1st=1.0, 2nd=0.8, 3rd=0.3",
            "intimacy_delta = intimacy(to_person) - intimacy(from_person)",
            "cognitive_distance(person): 3rd→1.0, 2nd→0.5, 1st→0.0",
            "cognitive_distance_delta = cognitive_distance(to) - cognitive_distance(from)",
        ]

    # Intimacy and distance values per person
    _INTIMACY = {"1st": 1.0, "2nd": 0.8, "3rd": 0.3}
    _DISTANCE = {"1st": 0.0, "2nd": 0.5, "3rd": 1.0}

    _EFFECTS = {
        ("3rd", "2nd"): "direct address — sudden intimacy, engaging the listener",
        ("2nd", "3rd"): "distancing — reporting effect, elevated objectivity",
        ("1st", "3rd"): "elevated grandeur — divine or majestic self-reference",
        ("3rd", "1st"): "self-disclosure — speaker entering the scene",
        ("1st", "2nd"): "intimate self-to-other shift — direct appeal",
        ("2nd", "1st"): "withdrawal — speaker reclaiming subject position",
    }

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute iltifat deictic shift metrics.

        Parameters
        ----------
        inputs:
            from_person : str — "1st", "2nd", or "3rd".
            to_person   : str — "1st", "2nd", or "3rd".
            verse_ref   : str — Quranic verse reference for context.

        Returns
        -------
        dict with keys:
            shift_type        : str — description of the shift direction.
            rhetorical_effect : str — semantic/pragmatic function.
            intimacy_delta    : float — change in intimacy level.
            cognitive_distance: float — cognitive distance of target person.
        """
        from_person: str = inputs.get("from_person", "3rd")
        to_person: str = inputs.get("to_person", "2nd")
        verse_ref: str = inputs.get("verse_ref", "unspecified")

        valid_persons = {"1st", "2nd", "3rd"}
        if from_person not in valid_persons:
            from_person = "3rd"
        if to_person not in valid_persons:
            to_person = "2nd"

        intimacy_delta = self._INTIMACY.get(to_person, 0.5) - self._INTIMACY.get(from_person, 0.5)
        cognitive_distance = self._DISTANCE.get(to_person, 0.5)

        shift_type = f"{from_person}→{to_person} person shift"
        rhetorical_effect = self._EFFECTS.get(
            (from_person, to_person),
            f"person shift from {from_person} to {to_person}",
        )

        return {
            "shift_type": shift_type,
            "rhetorical_effect": rhetorical_effect,
            "intimacy_delta": round(intimacy_delta, 4),
            "cognitive_distance": round(cognitive_distance, 4),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: 3rd→2nd increases intimacy
        r1 = self.compute({"from_person": "3rd", "to_person": "2nd"})
        checks.append({
            "name": "third_to_second_intimacy_increase",
            "passed": r1["intimacy_delta"] > 0,
            "detail": "3rd→2nd shift increases intimacy",
        })

        # Check 2: 2nd→3rd decreases intimacy
        r2 = self.compute({"from_person": "2nd", "to_person": "3rd"})
        checks.append({
            "name": "second_to_third_intimacy_decrease",
            "passed": r2["intimacy_delta"] < 0,
            "detail": "2nd→3rd shift decreases intimacy",
        })

        # Check 3: cognitive distance of 2nd person is between 1st and 3rd
        checks.append({
            "name": "cognitive_distance_order",
            "passed": self._DISTANCE["1st"] < self._DISTANCE["2nd"] < self._DISTANCE["3rd"],
            "detail": "1st < 2nd < 3rd in cognitive distance",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الالتفات" in self.islamic_source,
            "detail": "Classical source is declared",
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

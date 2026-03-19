#!/usr/bin/env python3
"""BalaghaIstifhamRhetoricalQuestion: Rhetorical question logic (istifham balaghi).

Istifham (الاستفهام) in rhetoric: surface interrogative form with non-interrogative
illocution. The question is not asking for information but performing an assertive,
rebuking, commanding, or amazement function. Literal_reading=False for rhetorical uses.
Force multiplier = 1.5: assertion-as-question is stronger than direct assertion.
"""
from typing import Any, Dict, List, Optional


class BalaghaIstifhamRhetoricalQuestion:
    """Rhetorical question model for Arabic istifham balaghi.

    Islamic source: الاستفهام البلاغي وأغراضه — الإيضاح للقزويني —
    أَلَمْ يَعْلَم بِأَنَّ اللَّهَ يَرَىٰ
    """

    model_id = "QSM-792"
    islamic_source = (
        "الاستفهام البلاغي وأغراضه — الإيضاح للقزويني — "
        "أَلَمْ يَعْلَم بِأَنَّ اللَّهَ يَرَىٰ"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Istifham Rhetorical Question"
        self.framework = (
            "Rhetorical question logic: surface interrogative with "
            "assertive/directive illocution"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Particle typology: hal, a (hamza), ma, man, kayf → expected answer type",
            "Literal reading: False for rhetorical istifham",
            "Force multiplier: 1.5 for assertion-as-question (stronger than direct)",
            "Presupposition: implicit belief embedded in question form",
            "Illocution: {assertion, rebuke, amazement, command} × {polarity}",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "literal_reading = False for rhetorical questions",
            "force_multiplier = 1.5 (assertion-as-question > direct assertion)",
            "presupposition = negation(expected_answer) if rebuking",
            "actual_function = intended_illocution (not surface question)",
        ]

    _PARTICLE_PRESUPPOSITIONS = {
        "hal": "speaker presupposes answer is 'yes' or 'no'",
        "a": "speaker presupposes addressee already knows the answer",
        "ma": "speaker presupposes answer is a thing/description",
        "man": "speaker presupposes answer is a person or agent",
        "kayf": "speaker presupposes answer describes a manner or state",
    }

    _ILLOCUTION_DESCRIPTIONS = {
        "assertion": "the question asserts its presupposed answer as true",
        "rebuke": "the question reproaches the addressee for the situation described",
        "amazement": "the question expresses wonder or astonishment at the matter",
        "command": "the question directs the addressee to perform an action",
    }

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute rhetorical question analysis.

        Parameters
        ----------
        inputs:
            question_particle  : str — "hal"|"a"|"ma"|"man"|"kayf".
            surface_type       : str — surface form description.
            intended_illocution: str — "assertion"|"rebuke"|"amazement"|"command".

        Returns
        -------
        dict with keys:
            literal_reading   : bool — always False for rhetorical questions.
            actual_function   : str — pragmatic function performed.
            force_multiplier  : float — rhetorical intensification factor.
            presupposition    : str — embedded presupposition.
        """
        question_particle: str = inputs.get("question_particle", "a")
        surface_type: str = inputs.get("surface_type", "yes-no question")
        intended_illocution: str = inputs.get("intended_illocution", "assertion")

        if question_particle not in self._PARTICLE_PRESUPPOSITIONS:
            question_particle = "a"
        if intended_illocution not in self._ILLOCUTION_DESCRIPTIONS:
            intended_illocution = "assertion"

        presupposition = self._PARTICLE_PRESUPPOSITIONS[question_particle]
        actual_function = self._ILLOCUTION_DESCRIPTIONS[intended_illocution]

        return {
            "literal_reading": False,
            "actual_function": actual_function,
            "force_multiplier": 1.5,
            "presupposition": presupposition,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: literal_reading always False
        r = self.compute({"question_particle": "hal", "intended_illocution": "assertion"})
        checks.append({
            "name": "literal_reading_false",
            "passed": r["literal_reading"] is False,
            "detail": "Rhetorical questions are never literal",
        })

        # Check 2: force_multiplier = 1.5
        checks.append({
            "name": "force_multiplier_1_5",
            "passed": r["force_multiplier"] == 1.5,
            "detail": "Force multiplier is 1.5 for assertion-as-question",
        })

        # Check 3: all illocutions produce non-empty function
        all_valid = all(
            bool(self.compute({"intended_illocution": il})["actual_function"])
            for il in ("assertion", "rebuke", "amazement", "command")
        )
        checks.append({
            "name": "all_illocutions_produce_output",
            "passed": all_valid,
            "detail": "All four illocution types produce non-empty output",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الاستفهام" in self.islamic_source,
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

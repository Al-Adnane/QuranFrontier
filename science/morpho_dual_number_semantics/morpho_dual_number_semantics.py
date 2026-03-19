#!/usr/bin/env python3
"""MorphoDualNumberSemantics: Arabic dual number as exact cardinality encoding.

Arabic morphologically encodes three numbers: singular (1), dual (exactly 2),
and plural (3+). The dual has special semantic significance for natural pairs
(hands, eyes, ears) where completeness = 1.0 (both of the pair are referenced).
Non-natural-pair duals have completeness = 0.7.
"""
from typing import Any, Dict, List, Optional


class MorphoDualNumberSemantics:
    """Arabic dual number modelled as exact cardinality 2 with natural-pair semantics.

    Islamic source: المثنى وأثره في الدلالة — يدان، عينان، قرنان —
    الكتاب لسيبويه
    """

    model_id = "QSM-776"
    islamic_source = (
        "المثنى وأثره في الدلالة — يدان، عينان، قرنان — الكتاب لسيبويه"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    _NATURAL_PAIRS = {
        "hand", "eye", "ear", "foot", "leg", "wing", "horn", "shoulder",
        "knee", "elbow", "cheek", "lip", "eyebrow", "nostril",
        "يد", "عين", "أذن", "قدم", "رجل", "جناح", "قرن",
    }

    _CARDINALITY_MAP = {
        "singular": "exactly_one",
        "dual": "exactly_two",
        "plural": "three_or_more",
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Dual Number Semantics"
        self.framework = (
            "Number theory: dual as exact cardinality 2; "
            "semantic effects of natural pairs"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Number: {singular=1, dual=2, plural≥3}",
            "Natural pair: body parts occurring in pairs",
            "completeness(dual, natural_pair) = 1.0",
            "completeness(dual, non_natural) = 0.7",
            "pairing_semantic: complete_pair | two_instances",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "dual + natural_pair → body_part_pair=True, completeness=1.0",
            "dual + non-natural → completeness=0.7",
            "singular → cardinality='exactly_one'",
            "plural → cardinality='three_or_more'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Analyse Arabic number semantics.

        Parameters
        ----------
        inputs:
            noun         : str  — the noun in question.
            number       : str  — 'singular' | 'dual' | 'plural'.
            natural_pair : bool — whether the noun is a natural body pair.

        Returns
        -------
        dict with keys:
            cardinality       : str   — exact cardinality description.
            pairing_semantic  : str   — 'complete_pair' | 'two_instances' | 'single' | 'multiple'.
            completeness      : float — how complete the pairing is.
            body_part_pair    : bool  — True for natural body pairs in dual.
        """
        noun: str = inputs.get("noun", "hand")
        number: str = inputs.get("number", "dual")
        natural_pair: bool = bool(inputs.get("natural_pair", noun.lower() in self._NATURAL_PAIRS))

        if number not in self._CARDINALITY_MAP:
            number = "singular"

        cardinality = self._CARDINALITY_MAP[number]

        if number == "dual":
            body_part_pair = natural_pair
            if natural_pair:
                completeness = 1.0
                pairing_semantic = "complete_pair"
            else:
                completeness = 0.7
                pairing_semantic = "two_instances"
        elif number == "singular":
            body_part_pair = False
            completeness = 0.5
            pairing_semantic = "single"
        else:  # plural
            body_part_pair = False
            completeness = 0.3
            pairing_semantic = "multiple"

        return {
            "cardinality": cardinality,
            "pairing_semantic": pairing_semantic,
            "completeness": completeness,
            "body_part_pair": body_part_pair,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"noun": "eye", "number": "dual", "natural_pair": True})
        checks.append({
            "name": "natural_pair_complete",
            "passed": r1["completeness"] == 1.0 and r1["body_part_pair"] is True,
            "detail": "Natural pair dual has completeness 1.0",
        })

        r2 = self.compute({"noun": "book", "number": "dual", "natural_pair": False})
        checks.append({
            "name": "non_natural_pair_incomplete",
            "passed": r2["completeness"] == 0.7 and r2["body_part_pair"] is False,
            "detail": "Non-natural pair dual has completeness 0.7",
        })

        r3 = self.compute({"noun": "house", "number": "singular", "natural_pair": False})
        checks.append({
            "name": "singular_cardinality",
            "passed": r3["cardinality"] == "exactly_one",
            "detail": "Singular maps to exactly_one",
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

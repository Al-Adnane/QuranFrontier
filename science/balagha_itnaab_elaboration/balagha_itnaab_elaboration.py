#!/usr/bin/env python3
"""BalaghaItnaabElaboration: Semantic expansion with functional purpose (itnaab).

Itnaab (الإطناب) is the opposite of ijaz — expansion beyond minimal expression —
but with justified purpose: repetition for emphasis, clarification for removal of
ambiguity, or tadhyeel (tail) adding a general law after a specific instance.
"""
from typing import Any, Dict, List, Optional


class BalaghaItnaabElaboration:
    """Semantic expansion model for Arabic itnaab (elaboration) rhetoric.

    Islamic source: الإطناب وأقسامه: التكرار، الإيضاح، التذييل —
    الإيضاح للقزويني
    """

    model_id = "QSM-796"
    islamic_source = (
        "الإطناب وأقسامه: التكرار، الإيضاح، التذييل — "
        "الإيضاح للقزويني"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Itnaab Elaboration"
        self.framework = (
            "Semantic expansion: redundancy with functional purpose; "
            "information-theoretic justification"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Elaboration type: repetition (tikrar), clarification (idah), tail (tadhyeel)",
            "Emphasis score: repetition → min(1.0, count * 0.3)",
            "Redundancy rate: (elaboration_count - 1) / elaboration_count",
            "Functional necessity: True for clarification (removes ambiguity)",
            "Tadhyeel: adds universal law to specific instance (inductive generalization)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "emphasis_score = min(1.0, elaboration_count * 0.3) for repetition",
            "redundancy_rate = (elaboration_count - 1) / elaboration_count",
            "functional_necessity: clarification=True, repetition=False, tail=True",
            "justification: repetition→emphasis, clarification→disambiguation, tail→generalization",
        ]

    _TYPE_DATA = {
        "repetition": {
            "arabic": "التكرار",
            "functional_necessity": False,
            "justification": "repetition strengthens emphasis and aids memorization",
        },
        "clarification": {
            "arabic": "الإيضاح",
            "functional_necessity": True,
            "justification": "clarification removes potential ambiguity from the base meaning",
        },
        "tail": {
            "arabic": "التذييل",
            "functional_necessity": True,
            "justification": "tail adds a universal principle after a specific statement",
        },
    }

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute itnaab elaboration metrics.

        Parameters
        ----------
        inputs:
            base_meaning      : str — the core semantic content.
            elaboration_type  : str — "repetition"|"clarification"|"tail".
            elaboration_count : int — number of elaboration instances.

        Returns
        -------
        dict with keys:
            justification       : str — rhetorical rationale for expansion.
            emphasis_score      : float — emphasis gained [0,1].
            redundancy_rate     : float — fraction that is redundant [0,1].
            functional_necessity: bool — whether expansion is functionally required.
        """
        base_meaning: str = inputs.get("base_meaning", "the believer is patient")
        elaboration_type: str = inputs.get("elaboration_type", "repetition")
        elaboration_count: int = int(inputs.get("elaboration_count", 2))

        if elaboration_type not in self._TYPE_DATA:
            elaboration_type = "repetition"
        if elaboration_count < 1:
            elaboration_count = 1

        data = self._TYPE_DATA[elaboration_type]

        # Emphasis score
        if elaboration_type == "repetition":
            emphasis_score = min(1.0, elaboration_count * 0.3)
        elif elaboration_type == "clarification":
            emphasis_score = 0.6
        else:  # tail
            emphasis_score = 0.5

        # Redundancy rate
        redundancy_rate = (elaboration_count - 1) / elaboration_count if elaboration_count > 1 else 0.0

        return {
            "justification": data["justification"],
            "emphasis_score": round(emphasis_score, 4),
            "redundancy_rate": round(redundancy_rate, 4),
            "functional_necessity": data["functional_necessity"],
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: repetition × 4 → emphasis_score = min(1.0, 4*0.3) = 1.0
        r_rep = self.compute({"elaboration_type": "repetition", "elaboration_count": 4})
        checks.append({
            "name": "repetition_emphasis_capped",
            "passed": r_rep["emphasis_score"] == 1.0,
            "detail": "Repetition emphasis capped at 1.0",
        })

        # Check 2: clarification → functional_necessity=True
        r_clar = self.compute({"elaboration_type": "clarification"})
        checks.append({
            "name": "clarification_necessary",
            "passed": r_clar["functional_necessity"] is True,
            "detail": "Clarification is functionally necessary",
        })

        # Check 3: repetition → functional_necessity=False
        r_rep2 = self.compute({"elaboration_type": "repetition"})
        checks.append({
            "name": "repetition_not_necessary",
            "passed": r_rep2["functional_necessity"] is False,
            "detail": "Repetition is not strictly necessary (emphasis only)",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الإطناب" in self.islamic_source,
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

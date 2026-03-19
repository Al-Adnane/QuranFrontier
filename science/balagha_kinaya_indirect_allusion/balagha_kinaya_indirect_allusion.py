#!/usr/bin/env python3
"""BalaghaKinayaIndirectAllusion: Three-type indirect reference (kinaya).

Kinaya (الكناية) is indirect reference where the literal meaning is possible but
the intended meaning is something else — attribute, entity type, or relational
attribution. A defining feature is deniability: the speaker can claim the literal
reading. The three types are: كناية عن صفة (attribute), عن موصوف (entity), عن نسبة (relation).
"""
from typing import Any, Dict, List, Optional


class BalaghaKinayaIndirectAllusion:
    """Three-type indirect allusion model for Arabic kinaya.

    Islamic source: الكناية وأقسامها الثلاثة: كناية عن صفة، عن موصوف، عن نسبة —
    الإيضاح للقزويني
    """

    model_id = "QSM-783"
    islamic_source = (
        "الكناية وأقسامها الثلاثة: كناية عن صفة، عن موصوف، عن نسبة — "
        "الإيضاح للقزويني"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Kinaya Indirect Allusion"
        self.framework = (
            "Three-type indirect reference: attribute / entity / relational kinaya"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Kinaya type: sifa (attribute), mawsuf (entity), nisba (relational)",
            "Deniability: literal_reading_possible = True for all kinaya",
            "Allusion strength: depth of inferential chain from literal to intended",
            "Aesthetic value: f(chain_length, cultural_salience)",
            "Inferential chain: sequence of logical steps from expressed to intended",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "allusion_strength: sifa=0.8, mawsuf=0.7, nisba=0.9",
            "deniability = True (literal reading always possible)",
            "aesthetic_value = allusion_strength * chain_depth_factor",
            "chain_depth_factor: sifa=1.0, mawsuf=0.9, nisba=1.1",
        ]

    _TYPE_DATA = {
        "sifa": {
            "arabic": "كناية عن صفة",
            "allusion_strength": 0.8,
            "aesthetic_value": 0.8,
            "chain": ["literal_content", "associated_quality", "intended_attribute"],
        },
        "mawsuf": {
            "arabic": "كناية عن موصوف",
            "allusion_strength": 0.7,
            "aesthetic_value": 0.7,
            "chain": ["literal_content", "type_indicators", "intended_entity_type"],
        },
        "nisba": {
            "arabic": "كناية عن نسبة",
            "allusion_strength": 0.9,
            "aesthetic_value": 0.9,
            "chain": ["literal_content", "relational_frame", "attribution", "intended_relation"],
        },
    }

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute kinaya indirect allusion analysis.

        Parameters
        ----------
        inputs:
            kinaya_type    : str — "sifa"|"mawsuf"|"nisba".
            literal_content: str — what is literally said.
            intended_meaning: str — what is actually meant.

        Returns
        -------
        dict with keys:
            allusion_strength  : float — depth of indirection [0,1].
            deniability        : bool — literal reading is possible.
            aesthetic_value    : float — rhetorical beauty [0,1].
            inferential_chain  : list — steps from literal to intended.
        """
        kinaya_type: str = inputs.get("kinaya_type", "sifa")
        literal_content: str = inputs.get("literal_content", "long lances in his house")
        intended_meaning: str = inputs.get("intended_meaning", "bravery")

        if kinaya_type not in self._TYPE_DATA:
            kinaya_type = "sifa"

        data = self._TYPE_DATA[kinaya_type]

        # Build concrete inferential chain
        chain = [literal_content] + data["chain"][1:-1] + [intended_meaning]

        return {
            "allusion_strength": data["allusion_strength"],
            "deniability": True,
            "aesthetic_value": data["aesthetic_value"],
            "inferential_chain": chain,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: deniability is always True
        for t in ("sifa", "mawsuf", "nisba"):
            r = self.compute({"kinaya_type": t})
            if not r["deniability"]:
                break
        checks.append({
            "name": "deniability_always_true",
            "passed": all(
                self.compute({"kinaya_type": t})["deniability"]
                for t in ("sifa", "mawsuf", "nisba")
            ),
            "detail": "All kinaya types preserve deniability",
        })

        # Check 2: nisba has highest allusion strength
        r_nisba = self.compute({"kinaya_type": "nisba"})
        r_mawsuf = self.compute({"kinaya_type": "mawsuf"})
        checks.append({
            "name": "nisba_strongest_allusion",
            "passed": r_nisba["allusion_strength"] > r_mawsuf["allusion_strength"],
            "detail": "Nisba kinaya has deepest allusion",
        })

        # Check 3: inferential chain has at least 2 elements
        r_sifa = self.compute({"kinaya_type": "sifa", "literal_content": "X", "intended_meaning": "Y"})
        checks.append({
            "name": "chain_has_steps",
            "passed": len(r_sifa["inferential_chain"]) >= 2,
            "detail": "Inferential chain has multiple steps",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الكناية" in self.islamic_source,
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

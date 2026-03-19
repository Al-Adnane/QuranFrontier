#!/usr/bin/env python3
"""MorphoConstructStateIdafa: Arabic idafa (construct state) as definiteness transfer.

Arabic idafa (الإضافة) is a genitive construction where the head noun loses its
tanwin and acquires the definiteness of the possessor. If the possessor is definite
(especially a proper noun like Allah), definiteness transfers completely (score=1.0).
Sacredness also transfers when the possessor is sacred.
"""
from typing import Any, Dict, List, Optional


class MorphoConstructStateIdafa:
    """Idafa construction modelled as definiteness and sacredness transfer.

    Islamic source: الإضافة وأثرها في التعريف والتخصيص —
    بيت الله، كتاب الله — الكتاب لسيبويه
    """

    model_id = "QSM-778"
    islamic_source = (
        "الإضافة وأثرها في التعريف والتخصيص — بيت الله، كتاب الله — "
        "الكتاب لسيبويه"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    _SACRED_POSSESSORS = {"Allah", "الله", "God", "al-Rahman", "al-Rahim"}

    _GENITIVE_ROLES = {
        "possessive", "partitive", "explanatory", "subjective", "objective"
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Construct State Idafa"
        self.framework = (
            "Possessive construction: definiteness transfer and semantic specification"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Definiteness transfer: DEF(head) = DEF(possessor)",
            "Sacredness transfer: sacred possessor → sacred construction",
            "Genitive roles: possessive | partitive | explanatory | subjective | objective",
            "bait Allah: definiteness=1.0, sacredness_transfer=1.0",
            "kitab al-tilmidh: definiteness=1.0 from definite possessor",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "definiteness(idafa) = 1.0 if possessor_definite else 0.5",
            "sacredness_transfer = 1.0 if possessor ∈ sacred_set",
            "genitive_role ∈ {possessive, partitive, explanatory, subjective, objective}",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Apply idafa definiteness and sacredness transfer.

        Parameters
        ----------
        inputs:
            head_noun           : str  — the head noun in construct state.
            possessor           : str  — the genitive possessor.
            possessor_definite  : bool — whether possessor is definite.

        Returns
        -------
        dict with keys:
            construction_definiteness : float — definiteness of the whole phrase.
            semantic_relation         : str   — type of genitive relationship.
            sacredness_transfer       : float — [0, 1] sacredness inherited.
            genitive_role             : str   — role label.
        """
        head_noun: str = inputs.get("head_noun", "bayt")
        possessor: str = inputs.get("possessor", "al-tilmidh")
        possessor_definite: bool = bool(inputs.get("possessor_definite", True))

        # Definiteness transfer
        construction_definiteness = 1.0 if possessor_definite else 0.5

        # Sacredness transfer
        if possessor in self._SACRED_POSSESSORS:
            sacredness_transfer = 1.0
        else:
            sacredness_transfer = 0.0

        # Default genitive role based on head noun
        ritual_heads = {"bayt", "kitaab", "kalam", "nur", "rahman"}
        if head_noun.lower() in ritual_heads and possessor in self._SACRED_POSSESSORS:
            semantic_relation = "sacred_possession"
            genitive_role = "possessive"
        elif "part" in head_noun.lower():
            genitive_role = "partitive"
            semantic_relation = "part_of"
        else:
            genitive_role = "possessive"
            semantic_relation = "belonging"

        return {
            "construction_definiteness": construction_definiteness,
            "semantic_relation": semantic_relation,
            "sacredness_transfer": sacredness_transfer,
            "genitive_role": genitive_role,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"head_noun": "bayt", "possessor": "Allah", "possessor_definite": True})
        checks.append({
            "name": "allah_max_definiteness",
            "passed": r1["construction_definiteness"] == 1.0,
            "detail": "Allah possessor yields 1.0 definiteness",
        })

        checks.append({
            "name": "allah_sacredness_transfer",
            "passed": r1["sacredness_transfer"] == 1.0,
            "detail": "Allah possessor yields 1.0 sacredness transfer",
        })

        r2 = self.compute({"head_noun": "kitaab", "possessor": "tilmidh", "possessor_definite": False})
        checks.append({
            "name": "indefinite_possessor_half",
            "passed": r2["construction_definiteness"] == 0.5,
            "detail": "Indefinite possessor yields 0.5 definiteness",
        })

        checks.append({
            "name": "non_sacred_possessor_no_transfer",
            "passed": r2["sacredness_transfer"] == 0.0,
            "detail": "Non-sacred possessor has zero sacredness transfer",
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

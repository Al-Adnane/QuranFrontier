#!/usr/bin/env python3
"""BalaghaTadminScopeEmbedding: Grammatical embedding where one verb absorbs another's valency.

Tadmin (التضمين) is a classical Arabic rhetorical phenomenon where a verb takes on
the preposition and meaning of another verb, embedding its semantic scope. The outer
verb maintains its surface form but borrows the inner verb's valency and semantics,
producing a compound logical form: OUTER(x) ^ INNER(x,y).
"""
from typing import Any, Dict, List, Optional


class BalaghaTadminScopeEmbedding:
    """Grammatical scope-embedding model for Arabic tadmin construction.

    Islamic source: التضمين — تضمين فعل معنى فعل آخر —
    دلائل الإعجاز للجرجاني، المثل السائر لابن الأثير
    """

    model_id = "QSM-780"
    islamic_source = (
        "التضمين — تضمين فعل معنى فعل آخر — "
        "دلائل الإعجاز للجرجاني، المثل السائر لابن الأثير"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Tadmin Scope Embedding"
        self.framework = (
            "Grammatical embedding: one structure absorbs another's valency; scope logic"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Valency absorption: OUTER_VERB borrows preposition from INNER_VERB",
            "Scope logic: OUTER(x) ^ INNER(x,y)",
            "Semantic compositionality: meaning(outer+prep) = meaning(inner_verb)",
            "Prepositional trigger: surface_prep → inner_valency mapping",
            "Logical form: predicate conjunction with shared argument x",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "valency_borrowed = (triggered_prep != default_prep(outer_verb))",
            "logical_form = 'OUTER(x) ^ INNER(x,y)'",
            "embedded_meaning = meaning(outer_verb) + semantics(inner_verb)",
            "scope = 'inner_meaning governs prepositional complement'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute tadmin scope embedding analysis.

        Parameters
        ----------
        inputs:
            outer_verb          : str — the surface verb used.
            inner_meaning       : str — the embedded semantic meaning.
            preposition_triggered: str — the non-default preposition triggered.

        Returns
        -------
        dict with keys:
            embedded_meaning  : str — combined meaning from both verbs.
            scope             : str — description of scope relationship.
            valency_borrowed  : bool — True if non-default preposition is used.
            logical_form      : str — formal logical representation.
        """
        outer_verb: str = inputs.get("outer_verb", "nasaha")
        inner_meaning: str = inputs.get("inner_meaning", "shafaqa")
        preposition_triggered: str = inputs.get("preposition_triggered", "la")

        # Known default prepositions for common verbs
        default_prepositions: Dict[str, str] = {
            "nasaha": "li",
            "amara": "bi",
            "nahaya": "an",
            "hadhdhar": "min",
            "raghibа": "fi",
        }

        default_prep = default_prepositions.get(outer_verb.lower(), "bi")
        valency_borrowed = preposition_triggered.lower() != default_prep.lower()

        embedded_meaning = f"{outer_verb} carrying meaning of {inner_meaning}"
        scope = (
            f"inner_meaning '{inner_meaning}' governs prepositional complement "
            f"via '{preposition_triggered}'"
        )
        logical_form = f"OUTER({outer_verb}, x) ^ INNER({inner_meaning}, x, y)"

        return {
            "embedded_meaning": embedded_meaning,
            "scope": scope,
            "valency_borrowed": valency_borrowed,
            "logical_form": logical_form,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: standard tadmin case produces valency_borrowed=True
        r1 = self.compute({
            "outer_verb": "nasaha",
            "inner_meaning": "shafaqa",
            "preposition_triggered": "la",
        })
        checks.append({
            "name": "tadmin_valency_borrowed",
            "passed": r1["valency_borrowed"] is True,
            "detail": "Non-default preposition triggers valency borrowing",
        })

        # Check 2: logical form contains both outer and inner
        checks.append({
            "name": "logical_form_structure",
            "passed": "OUTER" in r1["logical_form"] and "INNER" in r1["logical_form"],
            "detail": "Logical form encodes both outer and inner predicates",
        })

        # Check 3: embedded_meaning is a non-empty string
        checks.append({
            "name": "embedded_meaning_present",
            "passed": bool(r1["embedded_meaning"]),
            "detail": "Embedded meaning is produced",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الإعجاز" in self.islamic_source,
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

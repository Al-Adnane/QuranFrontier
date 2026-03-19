#!/usr/bin/env python3
"""TawheedTerminalCategory: Tawhid (divine unity) as terminal object in category of existence.

Al-Ikhlas 1 ('Qul huwa Allahu Ahad') declares absolute divine unity.
Al-Baqarah 163 declares one God. Category theory formalises this: a terminal
object 1 in category C receives exactly one morphism from every other object.
Tawhid is the terminal object — all creation (objects) has a unique relationship
(morphism) pointing to the One. The terminal object is unique up to unique
isomorphism, mirroring divine uniqueness.
"""
from typing import Any, Dict, List, Optional


class TawheedTerminalCategory:
    """Category-theoretic model of Tawhid as terminal object.

    Islamic source: Quran Al-Ikhlas:1 ('Allahu Ahad');
    Al-Baqarah:163 (one God, no associate).
    """

    model_id = "QSM-666"
    islamic_source = "Quran Al-Ikhlas:1; Al-Baqarah:163 (tawhid as terminal object in category)"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tawheed Terminal Category"
        self.framework = "Category theory, terminal object, unique morphism, isomorphism, divine unity"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Terminal object 1: for all X in Ob(C), |Hom(X,1)| = 1",
            "Unique morphism: !f: X -> 1 (exactly one arrow to terminal)",
            "Uniqueness up to isomorphism: if 1 and 1' both terminal, then 1 iso 1'",
            "Initial object 0: |Hom(0,X)| = 1 for all X (dual)",
            "Zero object: both initial and terminal; Hom(X,0)=1 and Hom(0,X)=1",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "|Hom(X, terminal)| = 1  for all X",
            "!f: X -> 1  (unique morphism)",
            "f composed g: X -> Y -> 1 = unique morphism X -> 1",
            "id_1: 1 -> 1  is the unique endomorphism",
            "terminal uniqueness: 1 iso 1' via unique isomorphism",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Verify terminal-object properties for a finite category.

        Parameters
        ----------
        inputs:
            n_objects      : int  — number of objects in category (default 5).
            candidate_homs : List[int] — |Hom(X_i, candidate)| for each X_i.
                             If omitted, uses [1]*n_objects (terminal case).

        Returns
        -------
        dict with keys:
            is_terminal      : True iff all hom-sets have exactly 1 element.
            n_objects        : number of objects checked.
            hom_set_sizes    : list of |Hom(X_i, candidate)|.
            unity_score      : fraction of objects with unique morphism.
            tawhid_index     : 1.0 if perfectly terminal, else <1.
        """
        n: int = max(int(inputs.get("n_objects", 5)), 1)
        homs: List[int] = inputs.get("candidate_homs", [1] * n)

        if len(homs) < n:
            homs = homs + [1] * (n - len(homs))
        homs = [max(int(h), 0) for h in homs[:n]]

        is_terminal = all(h == 1 for h in homs)
        unity_score = sum(1 for h in homs if h == 1) / n
        tawhid_index = 1.0 if is_terminal else unity_score

        return {
            "is_terminal": is_terminal,
            "n_objects": n,
            "hom_set_sizes": homs,
            "unity_score": unity_score,
            "tawhid_index": tawhid_index,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: all-ones -> is_terminal
        r = self.compute({"n_objects": 4, "candidate_homs": [1, 1, 1, 1]})
        checks.append({
            "name": "all_unique_morphisms_terminal",
            "passed": r["is_terminal"] is True,
            "detail": "All unique morphisms imply terminal object",
        })

        # Check 2: any non-1 -> not terminal
        r2 = self.compute({"n_objects": 3, "candidate_homs": [1, 2, 1]})
        checks.append({
            "name": "non_unique_not_terminal",
            "passed": r2["is_terminal"] is False,
            "detail": "Non-unique morphism disqualifies terminal status",
        })

        # Check 3: tawhid_index in [0,1]
        checks.append({
            "name": "tawhid_index_range",
            "passed": 0.0 <= r2["tawhid_index"] <= 1.0,
            "detail": "Tawhid index in [0,1]",
        })

        # Check 4: islamic source
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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

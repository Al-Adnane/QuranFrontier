#!/usr/bin/env python3
"""AdamNamingTheory: Symbol grounding via bijective naming function.

Quran 2:31 — "He taught Adam the names of all things." This model formalises
the act of naming as a bijective function f: Objects -> Names. A complete,
injective mapping corresponds to perfect naming coverage; the Adam score
measures how close a given naming scheme is to the ideal bijection.
"""
from typing import Any, Dict, List, Optional


class AdamNamingTheory:
    """Symbol grounding and formal naming theory grounded in Quran 2:31.

    Islamic source: Quran 2:31 — "He taught Adam the names of all things."
    The naming function is modelled as a bijection between objects and names.
    """

    model_id = "QSM-415"
    islamic_source = "Quran 2:31 — 'He taught Adam the names of all things'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Adam Naming Theory"
        self.framework = "Symbol grounding, formal naming theory, bijective function"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Bijection f: Objects -> Names, |Objects| = |Names|",
            "Injection (one-to-one): f(a) = f(b) => a = b",
            "Surjection (onto): for every n in Names, exists o in Objects with f(o) = n",
            "Naming score: adam_score = coverage * injectivity_ratio",
            "Symbol grounding: each name uniquely anchors to one referent",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f: Objects -> Names is a bijection iff |Objects| = |Names| and f is injective",
            "coverage = |distinct named objects| / |Objects|",
            "injectivity_ratio = |unique name values| / |assigned names|",
            "adam_score = coverage * injectivity_ratio",
            "is_bijective = (coverage == 1.0) and (injectivity_ratio == 1.0)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Create a naming bijection and assess its quality.

        Parameters
        ----------
        inputs:
            objects : List — items to be named.
            names   : List — names to assign.

        Returns
        -------
        dict with keys:
            mapping        : dict mapping each object to a name.
            is_bijective   : bool — True iff the mapping is a bijection.
            coverage       : float — fraction of objects that received a name.
            adam_score     : float — overall naming quality in [0, 1].
        """
        objects: List = inputs.get("objects", ["thing1", "thing2", "thing3"])
        names: List = inputs.get("names", ["name1", "name2", "name3"])

        n_obj = len(objects)
        n_names = len(names)

        # Build the mapping: pair objects with names in order, as many as possible
        paired = min(n_obj, n_names)
        mapping: Dict = {}
        for i in range(paired):
            mapping[str(objects[i])] = str(names[i])

        # Coverage: fraction of objects that got a name
        coverage = paired / n_obj if n_obj > 0 else 0.0

        # Injectivity: no two objects share the same name
        assigned_names = list(mapping.values())
        unique_names = len(set(assigned_names))
        injectivity_ratio = unique_names / len(assigned_names) if assigned_names else 1.0

        # Bijection requires equal cardinalities + full coverage + injectivity
        is_bijective = (n_obj == n_names) and (coverage == 1.0) and (injectivity_ratio == 1.0)

        adam_score = coverage * injectivity_ratio

        return {
            "mapping": mapping,
            "is_bijective": is_bijective,
            "coverage": coverage,
            "adam_score": adam_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: perfect bijection gives adam_score = 1
        r1 = self.compute({"objects": ["a", "b", "c"], "names": ["x", "y", "z"]})
        checks.append({
            "name": "perfect_bijection",
            "passed": r1["is_bijective"] and abs(r1["adam_score"] - 1.0) < 1e-9,
            "detail": "Equal, unique mapping yields is_bijective=True and adam_score=1",
        })

        # Check 2: more objects than names lowers coverage
        r2 = self.compute({"objects": ["a", "b", "c", "d"], "names": ["x", "y"]})
        checks.append({
            "name": "partial_coverage",
            "passed": r2["coverage"] < 1.0 and not r2["is_bijective"],
            "detail": "More objects than names results in partial coverage",
        })

        # Check 3: duplicate names reduce injectivity
        r3 = self.compute({"objects": ["a", "b"], "names": ["x", "x"]})
        checks.append({
            "name": "duplicate_names_reduce_injectivity",
            "passed": r3["adam_score"] < 1.0,
            "detail": "Duplicate names reduce the adam_score below 1",
        })

        # Check 4: Quranic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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

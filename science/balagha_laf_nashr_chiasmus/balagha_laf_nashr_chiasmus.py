#!/usr/bin/env python3
"""BalaghaLafNashrChiasmus: Chiastic structure via laf (fold) and nashr (unfold).

Laf wa Nashr (اللف والنشر) presents multiple terms (laf) then elaborates on each
in the nashr. Murattab (ordered): nashr follows laf order → symmetry=1.0.
Ghair murattab (unordered): reader must resolve matching → symmetry=0.5,
higher cognitive engagement.
"""
from typing import Any, Dict, List, Optional


class BalaghaLafNashrChiasmus:
    """Chiastic laf-nashr structural model for Arabic rhetoric.

    Islamic source: اللف والنشر وأنواعه: المرتب وغير المرتب —
    الإيضاح للقزويني
    """

    model_id = "QSM-794"
    islamic_source = (
        "اللف والنشر وأنواعه: المرتب وغير المرتب — "
        "الإيضاح للقزويني"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Laf Nashr Chiasmus"
        self.framework = (
            "Chiastic structure: multi-element interleaving with structural symmetry"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Laf: initial set of n terms presented compactly",
            "Nashr: elaboration of each laf term (in order or scrambled)",
            "Murattab: nashr order = laf order → symmetry_score = 1.0",
            "Ghair murattab: nashr order ≠ laf order → symmetry_score = 0.5",
            "Chiasm depth: min(len(laf), len(nashr))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "symmetry_score = 1.0 if order_type=='murattab' else 0.5",
            "chiasm_depth = min(len(terms_laf), len(terms_nashr))",
            "matching: zip(laf, nashr) for murattab; resolution required for ghair",
            "rhetorical_effect: murattab=clarity, ghair_murattab=cognitive_engagement",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute laf-nashr chiastic structure analysis.

        Parameters
        ----------
        inputs:
            terms_laf     : list[str] — the folded (laf) terms.
            terms_nashr   : list[str] — the unfolded (nashr) elaborations.
            order_type    : str — "murattab"|"ghair_murattab".

        Returns
        -------
        dict with keys:
            matching        : list — paired (laf, nashr) items.
            symmetry_score  : float — structural symmetry [0,1].
            chiasm_depth    : int — depth of the chiastic structure.
            rhetorical_effect: str — pragmatic function of the structure.
        """
        terms_laf: List[str] = inputs.get("terms_laf", ["mercy", "punishment"])
        terms_nashr: List[str] = inputs.get("terms_nashr", ["for the righteous", "for the wicked"])
        order_type: str = inputs.get("order_type", "murattab")

        if order_type not in ("murattab", "ghair_murattab"):
            order_type = "murattab"

        chiasm_depth = min(len(terms_laf), len(terms_nashr))

        if order_type == "murattab":
            symmetry_score = 1.0
            rhetorical_effect = (
                "ordered chiasm: each nashr element corresponds directly to its laf partner; "
                "produces clarity and harmonic resolution"
            )
            matching = list(zip(terms_laf[:chiasm_depth], terms_nashr[:chiasm_depth]))
        else:
            symmetry_score = 0.5
            rhetorical_effect = (
                "unordered chiasm: reader must actively resolve laf-nashr correspondence; "
                "produces cognitive engagement and interpretive depth"
            )
            # Unordered: show scrambled pairing for illustration
            reversed_nashr = list(reversed(terms_nashr[:chiasm_depth]))
            matching = list(zip(terms_laf[:chiasm_depth], reversed_nashr))

        return {
            "matching": [list(p) for p in matching],
            "symmetry_score": symmetry_score,
            "chiasm_depth": chiasm_depth,
            "rhetorical_effect": rhetorical_effect,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: murattab → symmetry=1.0
        r_m = self.compute({"terms_laf": ["A", "B"], "terms_nashr": ["X", "Y"], "order_type": "murattab"})
        checks.append({
            "name": "murattab_symmetry_one",
            "passed": r_m["symmetry_score"] == 1.0,
            "detail": "Murattab order gives symmetry_score=1.0",
        })

        # Check 2: ghair_murattab → symmetry=0.5
        r_g = self.compute({"terms_laf": ["A", "B"], "terms_nashr": ["X", "Y"], "order_type": "ghair_murattab"})
        checks.append({
            "name": "ghair_symmetry_half",
            "passed": r_g["symmetry_score"] == 0.5,
            "detail": "Ghair murattab gives symmetry_score=0.5",
        })

        # Check 3: chiasm_depth is min of both lists
        r3 = self.compute({"terms_laf": ["A", "B", "C"], "terms_nashr": ["X", "Y"]})
        checks.append({
            "name": "chiasm_depth_min",
            "passed": r3["chiasm_depth"] == 2,
            "detail": "Chiasm depth is min of both list lengths",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "اللف" in self.islamic_source,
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

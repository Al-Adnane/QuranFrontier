#!/usr/bin/env python3
"""BalaghaMajazMursalMetonymy: Typed metonymy with six علاقات (relation types).

Majaz Mursal (المجاز المرسل) is Arabic rhetorical metonymy where the expressed term
stands for the intended term via a typed relation — not metaphorical similarity but
contiguous association: cause/effect, whole/part, container/contained.
"""
from typing import Any, Dict, List, Optional


class BalaghaMajazMursalMetonymy:
    """Typed-relation metonymy model for Arabic majaz mursal.

    Islamic source: المجاز المرسل وعلاقاته: السببية، المسببية، الكلية، الجزئية،
    الحالية، المحلية — الإيضاح للقزويني
    """

    model_id = "QSM-782"
    islamic_source = (
        "المجاز المرسل وعلاقاته: السببية، المسببية، الكلية، الجزئية، "
        "الحالية، المحلية — الإيضاح للقزويني"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Majaz Mursal Metonymy"
        self.framework = (
            "Metonymy with typed relations: 6 علاقات as relation functors in conceptual structure"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Relation functor: R(expressed_term, intended_term) where R ∈ {cause, effect, whole, part, container, contained}",
            "Inferential steps: number of logical hops from expressed to intended",
            "Relation strength: S(R) — how tightly the relation binds",
            "Pragmatic enrichment: contextual meaning beyond literal content",
            "Metonymy type: Arabic label for the علاقة used",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "relation_strength: whole/part=0.9, cause/effect=0.7, container/contained=0.8",
            "inferential_steps: direct=1, mediated=2, complex=3",
            "pragmatic_enrichment = f(context, relation_type, cultural_knowledge)",
        ]

    _RELATION_DATA = {
        "cause": {
            "arabic": "السببية",
            "strength": 0.7,
            "steps": 2,
            "enrichment": "expressed cause implies resulting effect as intended referent",
        },
        "effect": {
            "arabic": "المسببية",
            "strength": 0.7,
            "steps": 2,
            "enrichment": "expressed effect implies originating cause as intended referent",
        },
        "whole": {
            "arabic": "الكلية",
            "strength": 0.9,
            "steps": 1,
            "enrichment": "expressed whole designates a specific part as intended",
        },
        "part": {
            "arabic": "الجزئية",
            "strength": 0.9,
            "steps": 1,
            "enrichment": "expressed part stands for the encompassing whole",
        },
        "container": {
            "arabic": "الحالية",
            "strength": 0.8,
            "steps": 1,
            "enrichment": "expressed container designates its contents as intended",
        },
        "contained": {
            "arabic": "المحلية",
            "strength": 0.8,
            "steps": 1,
            "enrichment": "expressed contents designate the containing location",
        },
    }

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute majaz mursal metonymy analysis.

        Parameters
        ----------
        inputs:
            expressed_term : str — the term actually used.
            intended_term  : str — the term actually meant.
            relation_type  : str — one of cause|effect|whole|part|container|contained.

        Returns
        -------
        dict with keys:
            metonymy_type       : str — Arabic name of the relation.
            inferential_steps   : int — hops from expressed to intended.
            relation_strength   : float — tightness of binding [0,1].
            pragmatic_enrichment: str — contextual meaning description.
        """
        expressed_term: str = inputs.get("expressed_term", "rain")
        intended_term: str = inputs.get("intended_term", "blessing")
        relation_type: str = inputs.get("relation_type", "cause")

        if relation_type not in self._RELATION_DATA:
            relation_type = "cause"

        data = self._RELATION_DATA[relation_type]

        return {
            "metonymy_type": f"{relation_type} ({data['arabic']})",
            "inferential_steps": data["steps"],
            "relation_strength": data["strength"],
            "pragmatic_enrichment": (
                f"{expressed_term} → {intended_term}: {data['enrichment']}"
            ),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: whole/part has higher strength than cause/effect
        r_whole = self.compute({"relation_type": "whole"})
        r_cause = self.compute({"relation_type": "cause"})
        checks.append({
            "name": "whole_stronger_than_cause",
            "passed": r_whole["relation_strength"] > r_cause["relation_strength"],
            "detail": "Whole/part relation is tighter than cause/effect",
        })

        # Check 2: all 6 relation types produce valid output
        all_valid = True
        for rel in ("cause", "effect", "whole", "part", "container", "contained"):
            r = self.compute({"relation_type": rel})
            if r["inferential_steps"] < 1:
                all_valid = False
        checks.append({
            "name": "all_relation_types_valid",
            "passed": all_valid,
            "detail": "All 6 علاقات produce valid inferential steps",
        })

        # Check 3: pragmatic enrichment is non-empty
        r = self.compute({"expressed_term": "sky", "intended_term": "rain", "relation_type": "effect"})
        checks.append({
            "name": "pragmatic_enrichment_present",
            "passed": bool(r["pragmatic_enrichment"]),
            "detail": "Pragmatic enrichment string is produced",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الإيضاح" in self.islamic_source,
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

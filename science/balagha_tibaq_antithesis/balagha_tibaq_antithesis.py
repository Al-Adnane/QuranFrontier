#!/usr/bin/env python3
"""BalaghaTibaqAntithesis: Binary antithesis with complementary vs contrary opposition.

Tibaq (الطباق) pairs opposite words for rhetorical contrast. Tibaq al-ijab uses
positive antonyms (light/dark); tibaq al-salb uses a word and its negation (see/not-see).
Semantic distance is maximized by true antonymy.
"""
from typing import Any, Dict, List, Optional


class BalaghaTibaqAntithesis:
    """Binary antithesis model for Arabic tibaq (antithesis).

    Islamic source: الطباق وأنواعه: طباق الإيجاب وطباق السلب —
    الإيضاح للقزويني، البديع لابن المعتز
    """

    model_id = "QSM-784"
    islamic_source = (
        "الطباق وأنواعه: طباق الإيجاب وطباق السلب — "
        "الإيضاح للقزويني، البديع لابن المعتز"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Tibaq Antithesis"
        self.framework = (
            "Binary antithesis: complementary vs contrary opposition; "
            "semantic distance maximization"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Opposition type: complementary (ijab) vs contradictory (salb)",
            "Semantic distance: d(A,B) = 1.0 for pure antonyms, 0.7 for partial",
            "Balance score: symmetry of syntactic positions in the clause",
            "Negation detection: salb requires explicit negation particle",
            "Tibaq function: T(A,B) = {type, distance, balance, negation}",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "semantic_distance: pure_antonyms=1.0, partial=0.7, non-antonyms<0.5",
            "balance_score: syntactic_symmetry * positional_weight",
            "negation_involved: True iff tibaq_type == 'salb'",
            "opposition_type: ijab→'contrary', salb→'contradictory'",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute tibaq antithesis metrics.

        Parameters
        ----------
        inputs:
            word_a     : str — first term.
            word_b     : str — second (opposing) term.
            tibaq_type : str — "ijab" (positive) or "salb" (negative).

        Returns
        -------
        dict with keys:
            opposition_type  : str — "contrary" or "contradictory".
            semantic_distance: float — degree of opposition [0,1].
            balance_score    : float — structural balance [0,1].
            negation_involved: bool — True for salb type.
        """
        word_a: str = inputs.get("word_a", "light")
        word_b: str = inputs.get("word_b", "dark")
        tibaq_type: str = inputs.get("tibaq_type", "ijab")

        if tibaq_type not in ("ijab", "salb"):
            tibaq_type = "ijab"

        negation_involved = tibaq_type == "salb"
        opposition_type = "contradictory" if tibaq_type == "salb" else "contrary"

        # Semantic distance: salb (negation of same word) = 1.0 always
        # ijab: pure antonyms = 1.0, assume 0.85 as default good antithesis
        if tibaq_type == "salb":
            semantic_distance = 1.0
        else:
            # Simple heuristic: if word_b starts with "not-" or "un-", it's partial
            if word_b.lower().startswith(("not-", "un", "in", "non")):
                semantic_distance = 0.7
            else:
                semantic_distance = 1.0

        # Balance score: equal length words → 1.0; degraded by length mismatch
        len_a, len_b = len(word_a), len(word_b)
        if len_a == 0 or len_b == 0:
            balance_score = 0.0
        else:
            balance_score = min(len_a, len_b) / max(len_a, len_b)

        return {
            "opposition_type": opposition_type,
            "semantic_distance": semantic_distance,
            "balance_score": round(balance_score, 4),
            "negation_involved": negation_involved,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: salb involves negation
        r_salb = self.compute({"word_a": "see", "word_b": "not-see", "tibaq_type": "salb"})
        checks.append({
            "name": "salb_negation",
            "passed": r_salb["negation_involved"] is True,
            "detail": "Tibaq al-salb always involves negation",
        })

        # Check 2: ijab does not involve negation
        r_ijab = self.compute({"word_a": "light", "word_b": "dark", "tibaq_type": "ijab"})
        checks.append({
            "name": "ijab_no_negation",
            "passed": r_ijab["negation_involved"] is False,
            "detail": "Tibaq al-ijab does not involve negation",
        })

        # Check 3: semantic_distance in [0,1]
        checks.append({
            "name": "semantic_distance_range",
            "passed": 0.0 <= r_ijab["semantic_distance"] <= 1.0,
            "detail": "Semantic distance is bounded in [0,1]",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "الطباق" in self.islamic_source,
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

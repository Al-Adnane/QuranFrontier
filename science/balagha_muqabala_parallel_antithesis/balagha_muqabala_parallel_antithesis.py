#!/usr/bin/env python3
"""BalaghaMuqabalaParallelAntithesis: Extended parallel antithesis (muqabala).

Muqabala (المقابلة) extends tibaq to multiple parallel oppositions — matching
positive terms against negative terms in structured pairs. Balance score and
structural symmetry quantify the rhetorical power of the arrangement.
"""
from typing import Any, Dict, List, Optional


class BalaghaMuqabalaParallelAntithesis:
    """Extended parallel antithesis model for Arabic muqabala.

    Islamic source: المقابلة — المقابلة بين طرفين أو أكثر —
    الإيضاح للقزويني، المثل السائر لابن الأثير
    """

    model_id = "QSM-789"
    islamic_source = (
        "المقابلة — المقابلة بين طرفين أو أكثر — "
        "الإيضاح للقزويني، المثل السائر لابن الأثير"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balagha Muqabala Parallel Antithesis"
        self.framework = (
            "Extended parallel antithesis: n-tuple opposition with structural symmetry metric"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Balance score: min(|pos|, |neg|) / max(|pos|, |neg|)",
            "Structural symmetry: 1.0 if |pos|==|neg|, else balance_score",
            "n_pairs: min(|pos|, |neg|) — number of matched oppositions",
            "Opposition pairs: zip(pos_terms, neg_terms) for n_pairs items",
            "Rhetorical power: monotone increasing with n_pairs and symmetry",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "balance_score = min(len(pos), len(neg)) / max(len(pos), len(neg))",
            "structural_symmetry = 1.0 if len(pos)==len(neg) else balance_score",
            "n_pairs = min(len(pos), len(neg))",
            "opposition_pairs = list(zip(positive_terms[:n], negative_terms[:n]))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute muqabala parallel antithesis metrics.

        Parameters
        ----------
        inputs:
            positive_terms: list[str] — the positive side terms.
            negative_terms: list[str] — the negative/opposing side terms.

        Returns
        -------
        dict with keys:
            balance_score      : float — list-length balance [0,1].
            opposition_pairs   : list — matched (positive, negative) pairs.
            structural_symmetry: float — overall structural balance [0,1].
            n_pairs            : int — number of matched pairs.
        """
        positive_terms: List[str] = inputs.get("positive_terms", ["mercy", "light"])
        negative_terms: List[str] = inputs.get("negative_terms", ["punishment", "darkness"])

        if not positive_terms:
            positive_terms = ["a"]
        if not negative_terms:
            negative_terms = ["b"]

        n_pos = len(positive_terms)
        n_neg = len(negative_terms)

        balance_score = min(n_pos, n_neg) / max(n_pos, n_neg)
        structural_symmetry = 1.0 if n_pos == n_neg else balance_score
        n_pairs = min(n_pos, n_neg)

        opposition_pairs = list(zip(positive_terms[:n_pairs], negative_terms[:n_pairs]))

        return {
            "balance_score": round(balance_score, 4),
            "opposition_pairs": [list(p) for p in opposition_pairs],
            "structural_symmetry": round(structural_symmetry, 4),
            "n_pairs": n_pairs,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: equal lists → symmetry=1.0
        r1 = self.compute({
            "positive_terms": ["light", "mercy"],
            "negative_terms": ["darkness", "punishment"]
        })
        checks.append({
            "name": "equal_lists_symmetry_one",
            "passed": r1["structural_symmetry"] == 1.0,
            "detail": "Equal-length lists give perfect symmetry",
        })

        # Check 2: n_pairs correct
        checks.append({
            "name": "n_pairs_correct",
            "passed": r1["n_pairs"] == 2,
            "detail": "n_pairs equals min of both list lengths",
        })

        # Check 3: unequal lists reduce symmetry
        r2 = self.compute({
            "positive_terms": ["light", "mercy", "peace"],
            "negative_terms": ["darkness"]
        })
        checks.append({
            "name": "unequal_reduces_symmetry",
            "passed": r2["structural_symmetry"] < 1.0,
            "detail": "Unequal list lengths reduce structural symmetry",
        })

        # Check 4: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "المقابلة" in self.islamic_source,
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

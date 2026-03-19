#!/usr/bin/env python3
"""AlMunafiqunInconsistency: Inconsistency detection from Surah Al-Munafiqun.

Quran 63:1-4 describes hypocrites who say 'we believe' but do not act on it.
This module detects inconsistencies between stated beliefs and observed actions
using Boolean satisfiability and consistency scoring.
"""
from typing import Any, Dict, List, Optional


class AlMunafiqunInconsistency:
    """Belief-action inconsistency model grounded in Surah Al-Munafiqun.

    Islamic source: Quran 63:1-4 — hypocrites say 'we believe' but they do not;
    their words contradict their actions.
    """

    model_id = "QSM-363"
    islamic_source = "Quran 63:1-4 — hypocrites say 'we believe' but they do not"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Munafiqun Inconsistency"
        self.framework = "Inconsistency detection, Boolean satisfiability, belief-action coherence"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Belief set B: {(key, bool_value)} — stated beliefs",
            "Action set A: {(key, bool_value)} — observed actions",
            "Inconsistency set I = {k: B[k] ≠ A[k]}",
            "Consistency score: 1 - |I| / n",
            "Hypocrisy threshold: consistency_score < 0.5",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "inconsistency = |{k: belief(k) ≠ action(k)}| / n",
            "consistency_score = 1 - inconsistency",
            "is_hypocritical = consistency_score < 0.5",
            "munafiqun_score = 1 - consistency_score (higher = more hypocritical)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Check consistency between stated beliefs and actions.

        Parameters
        ----------
        inputs:
            beliefs: dict — {key: bool_or_numeric} stated beliefs.
            actions: dict — {key: bool_or_numeric} observed actions.

        Returns
        -------
        dict with keys: inconsistencies, consistency_score, is_hypocritical, munafiqun_score
        """
        beliefs: Dict = inputs.get("beliefs", {"prayer": True, "charity": True})
        actions: Dict = inputs.get("actions", {"prayer": False, "charity": True})

        # Find common keys
        common_keys = set(beliefs.keys()) & set(actions.keys())
        if not common_keys:
            return {
                "inconsistencies": [],
                "consistency_score": 1.0,
                "is_hypocritical": False,
                "munafiqun_score": 0.0,
            }

        inconsistencies = []
        for k in sorted(common_keys):
            b_val = bool(beliefs[k])
            a_val = bool(actions[k])
            if b_val != a_val:
                inconsistencies.append({
                    "key": k,
                    "belief": b_val,
                    "action": a_val,
                })

        n = len(common_keys)
        consistency_score = 1.0 - len(inconsistencies) / n
        is_hypocritical = consistency_score < 0.5
        munafiqun_score = 1.0 - consistency_score

        return {
            "inconsistencies": inconsistencies,
            "consistency_score": consistency_score,
            "is_hypocritical": is_hypocritical,
            "munafiqun_score": munafiqun_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Perfect consistency
        r_consistent = self.compute({
            "beliefs": {"a": True, "b": False},
            "actions": {"a": True, "b": False},
        })
        checks.append({
            "name": "perfect_consistency",
            "passed": r_consistent["consistency_score"] == 1.0,
            "detail": "Identical beliefs and actions yield consistency 1.0",
        })

        # All inconsistent
        r_hypo = self.compute({
            "beliefs": {"a": True, "b": True, "c": True},
            "actions": {"a": False, "b": False, "c": False},
        })
        checks.append({
            "name": "full_inconsistency",
            "passed": r_hypo["is_hypocritical"] is True,
            "detail": "All beliefs contradicted by actions → hypocritical",
        })
        checks.append({
            "name": "munafiqun_score_range",
            "passed": 0.0 <= r_hypo["munafiqun_score"] <= 1.0,
            "detail": "Munafiqun score is in [0, 1]",
        })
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

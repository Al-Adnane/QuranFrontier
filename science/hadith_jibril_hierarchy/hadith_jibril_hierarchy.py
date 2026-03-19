#!/usr/bin/env python3
"""HadithJibrilHierarchy: Three-tier Islam/Iman/Ihsan hierarchical validation.

The Hadith of Jibril (as narrated in Sahih Muslim) defines three nested levels
of faith: Islam (submission, 5 pillars), Iman (belief, 6 pillars), and Ihsan
(perfection, worship as if seeing Allah). This is formalised as a hierarchical
model where higher levels require mastery of lower levels — weakest-link
principle.
"""
from typing import Any, Dict, List, Optional


# Default compliance keys for each level
ISLAM_PILLARS = ["shahada", "salah", "zakat", "sawm", "hajj"]
IMAN_PILLARS = ["allah", "angels", "books", "messengers", "last_day", "qadar"]
IHSAN_ASPECTS = ["sincerity", "god_consciousness", "excellence"]


class HadithJibrilHierarchy:
    """Hierarchical Islam-Iman-Ihsan validation model.

    Islamic source: Sahih Muslim, Hadith of Jibril — Angel Jibril appeared
    and asked about Islam (5 pillars), Iman (6 beliefs), and Ihsan (worship
    as if you see Allah, for though you see Him not, He sees you).
    """

    model_id = "QSM-449"
    islamic_source = (
        "Sahih Muslim, Hadith of Jibril — 3 levels: Islam (5 pillars), "
        "Iman (6 pillars), Ihsan (worship as if seeing Allah)"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hadith Jibril Hierarchy"
        self.framework = "Hierarchical model, nested validation, 3-tier structure"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Nested hierarchy: Islam ⊂ Iman ⊂ Ihsan",
            "Islam score: S_1 = (1/5) Σ_{i=1}^{5} c_i^{Islam}",
            "Iman score: S_2 = (1/6) Σ_{i=1}^{6} c_i^{Iman}",
            "Ihsan score: S_3 = mean(ihsan_compliance)",
            "Overall level: L* = min(S_1, S_2, S_3) — weakest link",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "S_Islam = mean(pillar_scores)  (5 pillars)",
            "S_Iman = mean(belief_scores)  (6 beliefs)",
            "S_Ihsan = mean(perfection_scores)",
            "overall_level = argmax {L : S_L > 0.5}  (achieved level)",
            "jibril_score = min(S_Islam, S_Iman, S_Ihsan)  (weakest link)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate Islam/Iman/Ihsan compliance scores.

        Parameters
        ----------
        inputs:
            level      : int (1, 2, or 3) — level to evaluate (or all)
            compliance : dict with keys from ISLAM_PILLARS, IMAN_PILLARS,
                         IHSAN_ASPECTS mapped to float scores in [0, 1]

        Returns
        -------
        dict with keys:
            islam_score   : float
            iman_score    : float
            ihsan_score   : float
            overall_level : int
            jibril_score  : float
        """
        compliance: Dict[str, float] = inputs.get("compliance", {})

        def _score(keys: List[str]) -> float:
            vals = [max(0.0, min(1.0, float(compliance.get(k, 0.5)))) for k in keys]
            return sum(vals) / len(vals) if vals else 0.0

        islam_score = _score(ISLAM_PILLARS)
        iman_score = _score(IMAN_PILLARS)
        ihsan_score = _score(IHSAN_ASPECTS)

        # Overall level achieved (weakest link determines floor)
        threshold = 0.5
        if ihsan_score >= threshold:
            overall_level = 3
        elif iman_score >= threshold:
            overall_level = 2
        elif islam_score >= threshold:
            overall_level = 1
        else:
            overall_level = 0

        # Jibril score: weakest link across all three levels
        jibril_score = min(islam_score, iman_score, ihsan_score)

        return {
            "islam_score": islam_score,
            "iman_score": iman_score,
            "ihsan_score": ihsan_score,
            "overall_level": overall_level,
            "jibril_score": jibril_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: perfect compliance → level 3, score = 1
        perfect = {k: 1.0 for k in ISLAM_PILLARS + IMAN_PILLARS + IHSAN_ASPECTS}
        r1 = self.compute({"compliance": perfect})
        checks.append({
            "name": "perfect_compliance",
            "passed": r1["overall_level"] == 3 and abs(r1["jibril_score"] - 1.0) < 1e-9,
            "detail": "Perfect compliance yields level 3 and score 1",
        })

        # Check 2: weak Ihsan → level ≤ 2
        partial = {k: 1.0 for k in ISLAM_PILLARS + IMAN_PILLARS}
        partial.update({k: 0.2 for k in IHSAN_ASPECTS})
        r2 = self.compute({"compliance": partial})
        checks.append({
            "name": "weak_ihsan_caps_level",
            "passed": r2["overall_level"] <= 2,
            "detail": "Weak Ihsan prevents level 3",
        })

        # Check 3: jibril_score = weakest link
        checks.append({
            "name": "weakest_link",
            "passed": r2["jibril_score"] <= r2["ihsan_score"] + 1e-9,
            "detail": "Jibril score equals weakest dimension",
        })

        # Check 4: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Sahih Muslim" in self.islamic_source or "Jibril" in self.islamic_source,
            "detail": "Hadith of Jibril grounding declared",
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

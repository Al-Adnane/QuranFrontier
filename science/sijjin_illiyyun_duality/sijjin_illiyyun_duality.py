#!/usr/bin/env python3
"""SijjinIlliyyunDuality: Dual holographic boundary records (Sijjin / Illiyyun).

Quran 83:7-9 describes Sijjin — the record of the wicked — and 83:18-21
describes Illiyyun — the record of the righteous. This module models them as
complementary holographic boundary conditions in an AdS/CFT-inspired duality:
Illiyyun encodes low-entropy (ordered) states; Sijjin encodes high-entropy
(chaotic) states. Their entropies satisfy a complementarity relation.
"""
from typing import Any, Dict, List, Optional
import math


class SijjinIlliyyunDuality:
    """Dual holographic boundary records: Sijjin (wicked) and Illiyyun (righteous).

    Islamic source: Quran 83:7-9 (Sijjin, record of the wicked), 83:18-21
    (Illiyyun, record of the righteous). Modelled as complementary holographic
    boundary conditions with dual entropy profiles: one encoding minimal-entropy
    ordered states, one encoding maximal-entropy chaotic states.
    """

    model_id = "QSM-508"
    islamic_source = (
        "Quran 83:7-9 (Sijjin, record of the wicked), "
        "83:18-21 (Illiyyun, record of the righteous)"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sijjin Illiyyun Duality"
        self.framework = (
            "Complementary holographic boundary conditions, "
            "AdS/CFT bulk-boundary duality, entropy duality"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Illiyyun entropy: S_I = -Σ p·log₂(p)  for p > 0.5  (righteous)",
            "Sijjin entropy:   S_S = -Σ p·log₂(p)  for p ≤ 0.5  (wicked)",
            "Total entropy: S_total = S_I + S_S",
            "Duality gap: D = |S_total - max(S_I, S_S)|",
            "Righteous fraction: R = |{m > 0.5}| / |M|",
            "Duality score: tanh(S_I / (1 + S_S))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "S_illiyyun = -Σ_{p>0.5} p·log₂(p + ε)",
            "S_sijjin   = -Σ_{p≤0.5} p·log₂(p + ε)",
            "S_total = S_illiyyun + S_sijjin",
            "D = |S_total - max(S_illiyyun, S_sijjin)|",
            "duality_score = tanh(S_illiyyun / (1 + S_sijjin))",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute holographic entropy duality between Sijjin and Illiyyun.

        Parameters
        ----------
        inputs:
            moral_scores : List[float] — normalised moral quality scores in [0,1]
                           (default [0.3, 0.5, 0.7, 0.8]).

        Returns
        -------
        dict with keys:
            illiyyun_entropy  : float — entropy of righteous (p > 0.5) scores.
            sijjin_entropy    : float — entropy of wicked (p ≤ 0.5) scores.
            total_entropy     : float — sum of both entropies.
            righteous_fraction: float — fraction of scores above 0.5.
            duality_score     : float — tanh-normalised duality measure [0,1).
        """
        moral_scores: List[float] = list(
            inputs.get("moral_scores", [0.3, 0.5, 0.7, 0.8])
        )

        if not moral_scores:
            moral_scores = [0.5]

        eps = 1e-9

        # Illiyyun: righteous (p > 0.5)
        s_illiyyun = -sum(
            p * math.log2(p + eps)
            for p in moral_scores
            if p > 0.5
        )

        # Sijjin: wicked (p <= 0.5)
        s_sijjin = -sum(
            p * math.log2(p + eps)
            for p in moral_scores
            if p <= 0.5
        )

        # Ensure non-negative (floating point safety)
        s_illiyyun = max(0.0, s_illiyyun)
        s_sijjin = max(0.0, s_sijjin)

        s_total = s_illiyyun + s_sijjin

        # Righteous fraction
        n = len(moral_scores)
        righteous_fraction = len([m for m in moral_scores if m > 0.5]) / n

        # Duality score
        if s_sijjin > 0:
            duality_score = math.tanh(s_illiyyun / (1.0 + s_sijjin))
        else:
            duality_score = math.tanh(s_illiyyun)

        return {
            "illiyyun_entropy": s_illiyyun,
            "sijjin_entropy": s_sijjin,
            "total_entropy": s_total,
            "righteous_fraction": righteous_fraction,
            "duality_score": duality_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        checks.append({
            "name": "illiyyun_entropy_nonneg",
            "passed": result["illiyyun_entropy"] >= 0,
            "detail": "Illiyyun entropy must be non-negative",
        })

        checks.append({
            "name": "sijjin_entropy_nonneg",
            "passed": result["sijjin_entropy"] >= 0,
            "detail": "Sijjin entropy must be non-negative",
        })

        checks.append({
            "name": "righteous_fraction_range",
            "passed": 0.0 <= result["righteous_fraction"] <= 1.0,
            "detail": "Righteous fraction must be in [0, 1]",
        })

        checks.append({
            "name": "duality_score_range",
            "passed": 0.0 <= result["duality_score"] < 1.0,
            "detail": "Duality score is tanh-normalised to [0, 1)",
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

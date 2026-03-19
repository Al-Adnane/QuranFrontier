#!/usr/bin/env python3
"""BirrMultidimensionalEthics: Righteousness as multi-dimensional ethics vector.

Birr (بر) is the Quranic concept of comprehensive righteousness. Quran 2:177
enumerates multiple dimensions — belief, worship, charity, patience,
truthfulness — each contributing to an overall righteousness score. This
module models birr as a weighted vector in ethics-space with Pareto optimality
checks.
"""
from typing import Any, Dict, List, Optional


class BirrMultidimensionalEthics:
    """Multi-dimensional ethics model grounded in Quran 2:177.

    Islamic source: Quran 2:177 — righteousness comprises belief in Allah,
    the Last Day, angels, books, prophets; giving wealth; prayer and zakat;
    fulfilling contracts; patience in adversity.
    """

    model_id = "QSM-436"
    islamic_source = (
        "Quran 2:177 — 'Righteousness (birr) is not that you turn your faces "
        "East or West — but righteous is one who believes in Allah, the Last "
        "Day, angels, books, prophets, and gives wealth despite loving it...'"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    DEFAULT_DIMENSIONS = ["belief", "worship", "charity", "patience", "truthfulness"]
    DEFAULT_THRESHOLD = 0.5

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Birr Multidimensional Ethics"
        self.framework = "Multi-dimensional ethics vector, Pareto efficiency"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Ethics vector: d = (d_1, ..., d_n) ∈ [0,1]^n",
            "Weighted birr score: B = Σ w_i * d_i",
            "Pareto dominance: x dominates y iff x_i ≥ y_i ∀i, x_j > y_j ∃j",
            "Threshold check: all d_i > θ for holistic righteousness",
            "Normalised weights: Σ w_i = 1",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "B = Σ w_i d_i  (weighted birr score)",
            "Pareto optimal: ∄ x such that x dominates d in all dimensions",
            "Threshold: birr_holistic = all(d_i > θ)",
            "Deficiency: Δ_i = max(0, θ - d_i)",
            "Overall: birr_score = B * (1 - Σ Δ_i / n)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute multi-dimensional birr (righteousness) score.

        Parameters
        ----------
        inputs:
            ethics_dimensions : dict mapping dimension name -> float in [0,1]
            weights           : dict mapping dimension name -> float (optional)

        Returns
        -------
        dict with keys:
            dimension_scores : dict of dimension -> score
            weighted_sum     : float — Σ w_i * d_i
            pareto_optimal   : bool — no single dimension below threshold
            birr_score       : float — final normalised birr score
        """
        ethics_dimensions: Dict[str, float] = inputs.get(
            "ethics_dimensions",
            {d: 0.7 for d in self.DEFAULT_DIMENSIONS},
        )
        weights: Dict[str, float] = inputs.get("weights", {})
        threshold: float = float(self.config.get("threshold", self.DEFAULT_THRESHOLD))

        dims = list(ethics_dimensions.keys())
        n = len(dims)
        if n == 0:
            dims = self.DEFAULT_DIMENSIONS
            n = len(dims)
            ethics_dimensions = {d: 0.7 for d in dims}

        # Build normalised weight vector
        if weights:
            raw_w = {d: float(weights.get(d, 1.0)) for d in dims}
        else:
            raw_w = {d: 1.0 for d in dims}
        total_w = sum(raw_w.values()) or 1.0
        norm_w = {d: raw_w[d] / total_w for d in dims}

        # Clamp dimension scores to [0, 1]
        dim_scores = {d: max(0.0, min(1.0, float(ethics_dimensions.get(d, 0.0)))) for d in dims}

        # Weighted sum
        weighted_sum = sum(norm_w[d] * dim_scores[d] for d in dims)

        # Pareto optimality: no dimension below threshold
        pareto_optimal = all(dim_scores[d] >= threshold for d in dims)

        # Deficiency penalty
        deficiencies = [max(0.0, threshold - dim_scores[d]) for d in dims]
        penalty = sum(deficiencies) / n

        birr_score = weighted_sum * max(0.0, 1.0 - penalty)

        return {
            "dimension_scores": dim_scores,
            "weighted_sum": weighted_sum,
            "pareto_optimal": pareto_optimal,
            "birr_score": birr_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: perfect dimensions -> birr_score close to 1
        r1 = self.compute({
            "ethics_dimensions": {d: 1.0 for d in self.DEFAULT_DIMENSIONS},
            "weights": {d: 1.0 for d in self.DEFAULT_DIMENSIONS},
        })
        checks.append({
            "name": "perfect_birr",
            "passed": r1["birr_score"] > 0.9,
            "detail": "Perfect dimensions yield near-unity birr score",
        })

        # Check 2: low dimension -> pareto_optimal False
        r2 = self.compute({
            "ethics_dimensions": {"belief": 0.1, "worship": 0.9, "charity": 0.9,
                                   "patience": 0.9, "truthfulness": 0.9},
        })
        checks.append({
            "name": "deficient_pareto",
            "passed": not r2["pareto_optimal"],
            "detail": "One low dimension breaks Pareto optimality",
        })

        # Check 3: birr_score in [0, 1]
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r1["birr_score"] <= 1.0,
            "detail": "Birr score is in valid range",
        })

        # Check 4: islamic source present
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

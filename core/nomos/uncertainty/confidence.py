"""
Task 14 - Confidence Calculation

Bayesian confidence scoring for Islamic knowledge claims.
"""

from __future__ import annotations

import math
from typing import Dict, List


class ConfidenceCalculator:
    """Bayesian confidence scoring for Islamic knowledge claims."""

    COMPONENTS: Dict[str, float] = {
        "factual_accuracy": 0.4,
        "source_attribution": 0.3,
        "uncertainty_calibration": 0.2,
        "consistency": 0.1,
    }

    def calculate(self, claim: dict) -> float:
        """Calculate composite confidence score (0.0-1.0).

        The claim dict may contain component scores keyed by the names in
        COMPONENTS.  Missing components default to 0.5 (neutral).  The
        returned score is the weighted sum of component scores, clamped to
        [0.0, 1.0].
        """
        score = 0.0
        for component, weight in self.COMPONENTS.items():
            component_score = float(claim.get(component, 0.5))
            # Guard against out-of-range component values
            component_score = max(0.0, min(1.0, component_score))
            score += weight * component_score
        return round(max(0.0, min(1.0, score)), 6)

    def update_bayesian(self, prior: float, evidence_strength: float) -> float:
        """Update confidence using a Bayesian update formula.

        Uses log-odds update:
            posterior_odds = prior_odds * likelihood_ratio
        where likelihood_ratio is derived from evidence_strength so that
        evidence_strength=0.5 is neutral (no update), >0.5 increases the
        prior, and <0.5 decreases it.

        Args:
            prior: Prior probability in [0.0, 1.0].
            evidence_strength: Evidence strength in [0.0, 1.0].

        Returns:
            Posterior probability in [0.0, 1.0].
        """
        prior = max(1e-9, min(1 - 1e-9, float(prior)))
        evidence_strength = max(1e-9, min(1 - 1e-9, float(evidence_strength)))

        prior_odds = prior / (1.0 - prior)
        # likelihood ratio: evidence_strength / (1 - evidence_strength)
        likelihood_ratio = evidence_strength / (1.0 - evidence_strength)
        posterior_odds = prior_odds * likelihood_ratio
        posterior = posterior_odds / (1.0 + posterior_odds)
        return round(max(0.0, min(1.0, posterior)), 6)

    def classify_confidence(self, score: float) -> str:
        """Classify a confidence score into a tier.

        Returns:
            'high'       when score > 0.8
            'medium'     when 0.5 <= score <= 0.8
            'low'        when 0.0 < score < 0.5
            'unverified' when score == 0.0
        """
        score = float(score)
        if score == 0.0:
            return "unverified"
        if score < 0.5:
            return "low"
        if score <= 0.8:
            return "medium"
        return "high"

    def batch_calculate(self, claims: list) -> list:
        """Calculate confidence for multiple claims.

        Args:
            claims: List of claim dicts.

        Returns:
            List of dicts, each containing the original claim plus
            'confidence_score' and 'confidence_tier' keys.
        """
        results = []
        for claim in claims:
            score = self.calculate(claim)
            tier = self.classify_confidence(score)
            result = dict(claim)
            result["confidence_score"] = score
            result["confidence_tier"] = tier
            results.append(result)
        return results

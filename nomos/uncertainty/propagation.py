"""
Task 16 - Uncertainty Propagation

Tracks how uncertainty propagates through knowledge relationships.
"""

from __future__ import annotations

import math
from typing import Dict, List


class UncertaintyPropagator:
    """Tracks how uncertainty propagates through knowledge relationships."""

    def propagate(self, claim: dict, related_claims: list) -> float:
        """Calculate propagated uncertainty for a claim given related claims.

        Uncertainty is defined as 1 - confidence_score.  If no related claims
        are provided the claim's own uncertainty is returned unchanged.  When
        related claims exist, the propagated uncertainty is a weighted average
        of the claim's uncertainty and the combined uncertainty of its
        neighbours (weight 0.7 own, 0.3 neighbours).

        Args:
            claim:          A dict with at least a 'confidence_score' key.
            related_claims: List of dicts with 'confidence_score' keys.

        Returns:
            Propagated uncertainty in [0.0, 1.0].
        """
        own_conf = float(claim.get("confidence_score", 0.5))
        own_uncertainty = 1.0 - max(0.0, min(1.0, own_conf))

        if not related_claims:
            return round(own_uncertainty, 6)

        related_uncertainties = [
            1.0 - max(0.0, min(1.0, float(rc.get("confidence_score", 0.5))))
            for rc in related_claims
        ]
        combined = self.combine_uncertainties(related_uncertainties)
        propagated = 0.7 * own_uncertainty + 0.3 * combined
        return round(max(0.0, min(1.0, propagated)), 6)

    def combine_uncertainties(self, uncertainties: list) -> float:
        """Combine multiple uncertainty values.

        Uses the product rule for independent uncertainties:
            combined = 1 - prod(1 - u_i)
        This means that if any component has uncertainty 1.0 the combined
        uncertainty is also 1.0, and the combination is always >= any
        individual uncertainty.

        Args:
            uncertainties: List of uncertainty values in [0.0, 1.0].

        Returns:
            Combined uncertainty in [0.0, 1.0].
        """
        if not uncertainties:
            return 0.0
        confidence_product = 1.0
        for u in uncertainties:
            u = max(0.0, min(1.0, float(u)))
            confidence_product *= (1.0 - u)
        return round(max(0.0, min(1.0, 1.0 - confidence_product)), 6)

    def flag_high_uncertainty(
        self, claims: list, threshold: float = 0.7
    ) -> list:
        """Return claims whose uncertainty exceeds the threshold.

        Uncertainty is computed as 1 - confidence_score for each claim.

        Args:
            claims:    List of claim dicts with 'confidence_score' keys.
            threshold: Uncertainty threshold (default 0.7).

        Returns:
            Subset of claims with uncertainty > threshold, each augmented
            with an 'uncertainty' key.
        """
        flagged = []
        for claim in claims:
            conf = float(claim.get("confidence_score", 0.5))
            uncertainty = 1.0 - max(0.0, min(1.0, conf))
            if uncertainty > threshold:
                result = dict(claim)
                result["uncertainty"] = round(uncertainty, 6)
                flagged.append(result)
        return flagged

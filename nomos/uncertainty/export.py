"""
Task 18 - Uncertainty Export

Exports uncertainty metrics and generates reports.
"""

from __future__ import annotations

import json
import math
import os
from datetime import datetime, timezone
from typing import Dict, List, Optional


class UncertaintyExporter:
    """Exports uncertainty metrics and generates reports."""

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def export_json(self, data: dict, filepath: str) -> None:
        """Export uncertainty data as JSON.

        Creates parent directories if they do not exist.

        Args:
            data:     Dictionary of uncertainty data to serialise.
            filepath: Destination file path (absolute or relative).
        """
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)

    # ------------------------------------------------------------------
    # Reporting
    # ------------------------------------------------------------------

    def generate_report(self, confidence_data: list) -> dict:
        """Generate a summary uncertainty report from a list of confidence records.

        Each record should have at least a 'confidence_score' (float 0-1).
        Optional keys: 'claim_id', 'confidence_tier'.

        Returns:
            {
              "n_claims": int,
              "mean_confidence": float,
              "std_confidence": float,
              "tier_counts": {"high": int, "medium": int, "low": int, "unverified": int},
              "high_uncertainty_count": int,   # confidence < 0.3
              "timestamp": str
            }
        """
        if not confidence_data:
            return {
                "n_claims": 0,
                "mean_confidence": 0.0,
                "std_confidence": 0.0,
                "tier_counts": {"high": 0, "medium": 0, "low": 0, "unverified": 0},
                "high_uncertainty_count": 0,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

        scores = [float(r.get("confidence_score", 0.0)) for r in confidence_data]
        n = len(scores)
        mean = sum(scores) / n
        variance = sum((s - mean) ** 2 for s in scores) / n
        std = math.sqrt(variance)

        tier_counts: Dict[str, int] = {"high": 0, "medium": 0, "low": 0, "unverified": 0}
        for r in confidence_data:
            tier = r.get("confidence_tier", self._classify(float(r.get("confidence_score", 0.0))))
            if tier in tier_counts:
                tier_counts[tier] += 1

        high_uncertainty_count = sum(1 for s in scores if s < 0.3)

        return {
            "n_claims": n,
            "mean_confidence": round(mean, 6),
            "std_confidence": round(std, 6),
            "tier_counts": tier_counts,
            "high_uncertainty_count": high_uncertainty_count,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    # ------------------------------------------------------------------
    # Visualisation helpers
    # ------------------------------------------------------------------

    def visualize_distribution(self, scores: list, n_bins: int = 10) -> dict:
        """Return histogram data for a confidence score distribution.

        Args:
            scores: List of confidence scores in [0.0, 1.0].
            n_bins: Number of equal-width histogram bins (default 10).

        Returns:
            {
              "bin_edges": [float, ...],   # length n_bins + 1
              "counts":    [int, ...],     # length n_bins
              "bin_width": float,
              "n_scores":  int
            }
        """
        bin_edges = [round(i / n_bins, 6) for i in range(n_bins + 1)]
        counts = [0] * n_bins

        for s in scores:
            s = max(0.0, min(1.0, float(s)))
            idx = min(int(s * n_bins), n_bins - 1)
            counts[idx] += 1

        return {
            "bin_edges": bin_edges,
            "counts": counts,
            "bin_width": round(1.0 / n_bins, 6),
            "n_scores": len(scores),
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _classify(score: float) -> str:
        if score == 0.0:
            return "unverified"
        if score < 0.5:
            return "low"
        if score <= 0.8:
            return "medium"
        return "high"

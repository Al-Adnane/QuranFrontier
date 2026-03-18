"""
Task 15 - Calibration Engine

Calibrates confidence scores against ground truth evidence.
"""

from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Dict, List, Tuple


class CalibrationEngine:
    """Calibrates confidence scores against ground truth evidence."""

    def __init__(self, n_bins: int = 10) -> None:
        self.n_bins = n_bins
        self._history: List[Dict] = []

    # ------------------------------------------------------------------
    # Core metrics
    # ------------------------------------------------------------------

    def brier_score(self, predictions: list, outcomes: list) -> float:
        """Compute Brier score for reliability.

        Brier score = mean( (p - o)^2 ), lower is better.
        Perfect calibration yields 0.0; random guessing (p=0.5) yields 0.25.

        Args:
            predictions: Predicted probabilities in [0, 1].
            outcomes:    Observed binary outcomes (0 or 1).

        Returns:
            Brier score as a float in [0.0, 1.0].
        """
        if not predictions or not outcomes:
            return 0.0
        if len(predictions) != len(outcomes):
            raise ValueError("predictions and outcomes must have the same length")
        total = sum(
            (float(p) - float(o)) ** 2
            for p, o in zip(predictions, outcomes)
        )
        return round(total / len(predictions), 6)

    def reliability_curve(self, predictions: list, outcomes: list) -> dict:
        """Generate reliability diagram data.

        Bins predictions into self.n_bins equal-width bins and computes the
        mean predicted probability and mean actual outcome for each bin.

        Returns:
            {
              "bin_edges": [...],
              "mean_predicted": [...],
              "mean_actual": [...],
              "bin_counts": [...]
            }
        """
        if len(predictions) != len(outcomes):
            raise ValueError("predictions and outcomes must have the same length")

        bin_edges = [i / self.n_bins for i in range(self.n_bins + 1)]
        bins_pred: List[List[float]] = [[] for _ in range(self.n_bins)]
        bins_out: List[List[float]] = [[] for _ in range(self.n_bins)]

        for p, o in zip(predictions, outcomes):
            p = float(p)
            bin_idx = min(int(p * self.n_bins), self.n_bins - 1)
            bins_pred[bin_idx].append(p)
            bins_out[bin_idx].append(float(o))

        mean_predicted = [
            (sum(b) / len(b)) if b else 0.0 for b in bins_pred
        ]
        mean_actual = [
            (sum(b) / len(b)) if b else 0.0 for b in bins_out
        ]
        bin_counts = [len(b) for b in bins_pred]

        return {
            "bin_edges": bin_edges,
            "mean_predicted": mean_predicted,
            "mean_actual": mean_actual,
            "bin_counts": bin_counts,
        }

    # ------------------------------------------------------------------
    # High-level calibration
    # ------------------------------------------------------------------

    def calibrate(self, predictions: list, outcomes: list) -> dict:
        """Calibrate predictions against outcomes.

        Stores the run in internal history and returns calibration metrics.

        Returns:
            {
              "brier_score": float,
              "n_samples": int,
              "mean_prediction": float,
              "mean_outcome": float,
              "reliability_curve": dict,
              "calibration_slope": float,
              "timestamp": str (ISO-8601)
            }
        """
        if len(predictions) != len(outcomes):
            raise ValueError("predictions and outcomes must have the same length")

        n = len(predictions)
        brier = self.brier_score(predictions, outcomes)
        curve = self.reliability_curve(predictions, outcomes)

        mean_pred = sum(float(p) for p in predictions) / n if n else 0.0
        mean_out = sum(float(o) for o in outcomes) / n if n else 0.0

        # Simple calibration slope via least-squares on (predicted, outcome)
        calibration_slope = self._calibration_slope(predictions, outcomes)

        result: Dict = {
            "brier_score": brier,
            "n_samples": n,
            "mean_prediction": round(mean_pred, 6),
            "mean_outcome": round(mean_out, 6),
            "reliability_curve": curve,
            "calibration_slope": round(calibration_slope, 6),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._history.append(result)
        return result

    def generate_report(self) -> dict:
        """Generate a calibration report from all previous calibrate() calls.

        Returns:
            {
              "n_calibration_runs": int,
              "mean_brier_score": float,
              "runs": [...]
            }
        """
        if not self._history:
            return {"n_calibration_runs": 0, "mean_brier_score": 0.0, "runs": []}

        mean_brier = sum(r["brier_score"] for r in self._history) / len(self._history)
        return {
            "n_calibration_runs": len(self._history),
            "mean_brier_score": round(mean_brier, 6),
            "runs": list(self._history),
        }

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _calibration_slope(self, predictions: list, outcomes: list) -> float:
        """Estimate slope of the calibration line via simple linear regression."""
        n = len(predictions)
        if n < 2:
            return 1.0
        preds = [float(p) for p in predictions]
        outs = [float(o) for o in outcomes]
        mean_p = sum(preds) / n
        mean_o = sum(outs) / n
        num = sum((p - mean_p) * (o - mean_o) for p, o in zip(preds, outs))
        den = sum((p - mean_p) ** 2 for p in preds)
        if den == 0.0:
            return 1.0
        return num / den

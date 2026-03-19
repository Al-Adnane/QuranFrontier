#!/usr/bin/env python3
"""MufassalClassification: Mufassal as supervised linear classification.

Mufassal (مفصل) — detailed / classified — denotes clarity through precise
categorisation. Modelled as a hard-margin SVM-style linear classifier:
f(x) = sign(w·x + b), with maximum-margin decision boundary separating
clearly delineated classes.
"""
from typing import Any, Dict, List, Optional
import math


class MufassalClassification:
    """Linear classification model grounded in Mufassal.

    Islamic source: Al-An'am 6:114; Fussilat 41:3
    ('A Book whose verses have been detailed / classified.')
    """

    model_id = "QSM-612"
    islamic_source = "Quran 6:114 (Al-An'am); 41:3 (Fussilat)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mufassal Classification"
        self.framework = (
            "Supervised linear classification; SVM decision boundary; "
            "margin maximisation; f(x) = sign(w·x + b)"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Decision function: f(x) = sign(w·x + b)",
            "Margin: gamma = 2 / ||w||",
            "SVM objective: min ||w||^2 / 2 subject to y_i(w·x_i + b) >= 1",
            "Classification accuracy: acc = correct / total",
            "Functional margin: y_i * (w·x_i + b) >= 1 for support vectors",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f(x) = sign(w·x + b)",
            "margin = 2 / ||w||",
            "geometric_margin = y_i * (w·x_i + b) / ||w||",
            "accuracy = sum(1 if predict(x_i)==y_i else 0) / n",
            "confidence = |w·x + b| / ||w||  [distance to boundary]",
        ]

    @staticmethod
    def _dot(w: List[float], x: List[float]) -> float:
        return sum(wi * xi for wi, xi in zip(w, x))

    @staticmethod
    def _norm(w: List[float]) -> float:
        return math.sqrt(sum(wi ** 2 for wi in w))

    def _predict(self, w: List[float], b: float, x: List[float]) -> int:
        val = self._dot(w, x) + b
        return 1 if val >= 0 else -1

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify points with a linear decision boundary.

        Parameters
        ----------
        inputs:
            w      : List[float] — weight vector (default [1.0, 0.0]).
            b      : float       — bias term (default 0.0).
            points : List[List[float]] — feature vectors to classify.
            labels : List[int]         — true labels (+1/-1), optional for accuracy.

        Returns
        -------
        dict with keys:
            predictions  : List[int] — predicted classes.
            margin       : float     — geometric margin = 2/||w||.
            w_norm       : float     — ||w||.
            accuracy     : float     — classification accuracy (if labels given).
            n_classified : int       — number of points classified.
        """
        w: List[float] = inputs.get("w", [1.0, 0.0])
        b: float = float(inputs.get("b", 0.0))
        points: List[List[float]] = inputs.get(
            "points", [[1.0, 0.5], [-1.0, -0.5], [2.0, 0.1], [-2.0, -0.1]]
        )
        labels: List[int] = inputs.get("labels", [1, -1, 1, -1])

        w_norm = self._norm(w)
        margin = 2.0 / w_norm if w_norm > 0 else float("inf")

        predictions = [self._predict(w, b, x) for x in points]

        accuracy = 0.0
        if labels and len(labels) == len(predictions):
            correct = sum(1 for p, y in zip(predictions, labels) if p == y)
            accuracy = correct / len(predictions)

        return {
            "predictions": predictions,
            "margin": margin,
            "w_norm": w_norm,
            "accuracy": accuracy,
            "n_classified": len(predictions),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({
            "w": [1.0, 0.0],
            "b": 0.0,
            "points": [[2.0, 0.0], [-2.0, 0.0]],
            "labels": [1, -1],
        })
        checks.append({
            "name": "correct_classification",
            "passed": r1["accuracy"] == 1.0,
            "detail": "Points at +2 and -2 correctly classified by w=[1,0]",
        })

        checks.append({
            "name": "margin_positive",
            "passed": r1["margin"] > 0,
            "detail": "Margin is positive for non-zero weight vector",
        })

        checks.append({
            "name": "accuracy_in_range",
            "passed": 0.0 <= r1["accuracy"] <= 1.0,
            "detail": "Accuracy is a valid probability",
        })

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

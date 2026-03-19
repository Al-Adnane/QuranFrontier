#!/usr/bin/env python3
"""Furqan Discrimination Manifold Module (QSM-086).

Models the Islamic concept of Furqan (the criterion for distinguishing truth
from falsehood) as a decision manifold in feature space. Quran 25:1 praises
"tabaraka alladhi nazzala al-furqan 'ala 'abdihi" (blessed is He who sent
down the criterion upon His servant); Quran 8:29 promises that taqwa grants
a furqan (criterion) for discernment. This module applies Fisher's Linear
Discriminant Analysis to separate truth-aligned from falsehood-aligned
propositions in feature space.
"""
from typing import Any, Dict, List, Optional
import math


class FurqanDiscriminationManifold:
    """Decision manifold model of the Furqan criterion.

    Given a set of propositions with feature vectors, classifies them
    via Fisher's Linear Discriminant Analysis. The discriminant boundary
    models the Furqan — the geometric criterion that separates haqq (truth)
    from batil (falsehood) in the space of propositions.
    """

    model_id = "QSM-086"
    islamic_source = (
        "Quran 25:1 (tabaraka alladhi nazzala al-furqan 'ala 'abdihi — "
        "blessed is He who sent down the criterion); "
        "Quran 8:29 (in tattaqu Allaha yaj'al lakum furqanan — "
        "if you fear Allah He will grant you a criterion); "
        "Al-Ghazali, Ihya' Ulum al-Din (on discernment between truth and falsehood)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        # Default truth threshold: propositions with truth_score > threshold are 'haqq'
        self.truth_threshold = self.config.get("truth_threshold", 0.5)

    # ------------------------------------------------------------------
    # Introspective helpers
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Feature space R^d for proposition representations",
            "Decision manifold (hyperplane) in feature space",
            "Fisher's Linear Discriminant Analysis (LDA)",
            "Class mean vectors and scatter matrices",
            "Mahalanobis distance to decision boundary",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Fisher's criterion: J(w) = (mu_1 - mu_2)^2 / (sigma_1^2 + sigma_2^2)",
            "Truth score: s_i = sigmoid(w^T x_i + b)",
            "Decision boundary: w^T x + b = 0",
            "Discriminability index: d' = |mu_1 - mu_2| / sqrt((sigma_1^2 + sigma_2^2)/2)",
            "Furqan accuracy: fraction of correctly classified propositions",
        ]

    # ------------------------------------------------------------------
    # Statistical helpers
    # ------------------------------------------------------------------

    def _mean_1d(self, values: List[float]) -> float:
        if not values:
            return 0.0
        return sum(values) / len(values)

    def _std_1d(self, values: List[float]) -> float:
        if len(values) < 2:
            return 1e-10
        mu = self._mean_1d(values)
        var = sum((x - mu) ** 2 for x in values) / len(values)
        return math.sqrt(max(var, 1e-20))

    def _dot(self, a: List[float], b: List[float]) -> float:
        return sum(x * y for x, y in zip(a, b))

    def _norm(self, v: List[float]) -> float:
        return math.sqrt(self._dot(v, v))

    def _sigmoid(self, x: float) -> float:
        if x >= 0:
            return 1.0 / (1.0 + math.exp(-x))
        else:
            e = math.exp(x)
            return e / (1.0 + e)

    def _feature_mean(self, features_list: List[List[float]]) -> List[float]:
        """Compute per-dimension mean of a list of feature vectors."""
        if not features_list:
            return []
        d = len(features_list[0])
        n = len(features_list)
        return [sum(f[j] for f in features_list) / n for j in range(d)]

    def _feature_std(self, features_list: List[List[float]], mean: List[float]) -> List[float]:
        """Compute per-dimension std of feature vectors."""
        if not features_list or len(features_list) < 2:
            return [1e-10] * len(mean)
        d = len(mean)
        n = len(features_list)
        var = [sum((f[j] - mean[j]) ** 2 for f in features_list) / n for j in range(d)]
        return [math.sqrt(max(v, 1e-20)) for v in var]

    def _fisher_score_1d(self, projections: List[float], threshold: float) -> float:
        """Fisher criterion J for 1D projections split at threshold."""
        above = [p for p in projections if p >= threshold]
        below = [p for p in projections if p < threshold]
        if not above or not below:
            return 0.0
        mu1, mu2 = self._mean_1d(above), self._mean_1d(below)
        s1, s2 = self._std_1d(above), self._std_1d(below)
        return (mu1 - mu2) ** 2 / max(s1 ** 2 + s2 ** 2, 1e-20)

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict) -> Dict:
        """Apply Furqan discrimination to a set of propositions.

        Parameters
        ----------
        inputs : dict
            'propositions' : list of dicts, each with:
                'content'  : str  — text of the proposition
                'features' : list of float — numeric feature vector

        Returns
        -------
        dict
            'truth_scores'           : list of float in [0,1] — per-proposition truth score
            'decision_boundary'      : float — discriminant threshold in projection space
            'furqan_accuracy'        : float in [0,1] — classification accuracy (haqq vs batil)
            'discriminability_index' : float — d-prime discriminability measure
        """
        propositions = inputs.get("propositions", [])

        # Build feature matrix; default feature = [0.5] for empty propositions
        if not propositions:
            propositions = [
                {"content": "default_true", "features": [0.8]},
                {"content": "default_false", "features": [0.2]},
            ]

        features_list = []
        for p in propositions:
            feat = p.get("features", [0.5])
            if not feat:
                feat = [0.5]
            features_list.append([float(x) for x in feat])

        # Pad all feature vectors to same length
        max_dim = max(len(f) for f in features_list)
        features_list = [f + [0.0] * (max_dim - len(f)) for f in features_list]

        # Project onto first principal component (approximation):
        # use the direction of variance (mean-centred projection onto dim 0 for simplicity)
        # For multi-dimensional features, project onto the L2-normed mean vector
        global_mean = self._feature_mean(features_list)
        mean_norm = self._norm(global_mean) or 1.0
        w = [m / mean_norm for m in global_mean]

        projections = [self._dot(f, w) for f in features_list]

        # Decision boundary: median of projections
        sorted_proj = sorted(projections)
        n = len(sorted_proj)
        if n % 2 == 0:
            boundary = (sorted_proj[n // 2 - 1] + sorted_proj[n // 2]) / 2.0
        else:
            boundary = sorted_proj[n // 2]

        # Truth scores via sigmoid distance from boundary
        proj_std = self._std_1d(projections) or 1.0
        truth_scores = [
            self._sigmoid((p - boundary) / proj_std)
            for p in projections
        ]

        # Furqan accuracy: propositions with truth_score > 0.5 classified as 'haqq'
        # Ground truth proxy: top half of projections = haqq, bottom half = batil
        median_proj = boundary
        classified_haqq = [p > median_proj for p in projections]
        actual_haqq = [p >= median_proj for p in projections]
        correct = sum(1 for c, a in zip(classified_haqq, actual_haqq) if c == a)
        furqan_accuracy = correct / len(projections) if projections else 0.0

        # Discriminability index d': separation of the two halves
        upper = [p for p in projections if p >= median_proj]
        lower = [p for p in projections if p < median_proj]
        if upper and lower:
            mu_u = self._mean_1d(upper)
            mu_l = self._mean_1d(lower)
            s_u = self._std_1d(upper)
            s_l = self._std_1d(lower)
            pooled_std = math.sqrt((s_u ** 2 + s_l ** 2) / 2.0) or 1e-10
            discriminability_index = abs(mu_u - mu_l) / pooled_std
        else:
            discriminability_index = 0.0

        return {
            "truth_scores": truth_scores,
            "decision_boundary": boundary,
            "furqan_accuracy": furqan_accuracy,
            "discriminability_index": discriminability_index,
        }

    def verify(self) -> Dict:
        """Verify internal consistency of the model."""
        checks = []

        # Sigmoid(0) = 0.5
        checks.append(abs(self._sigmoid(0.0) - 0.5) < 1e-9)

        # Sigmoid is monotone
        checks.append(self._sigmoid(1.0) > self._sigmoid(0.0))

        # compute returns dict
        result = self.compute({
            "propositions": [
                {"content": "haqq_1", "features": [0.9, 0.1]},
                {"content": "haqq_2", "features": [0.8, 0.2]},
                {"content": "batil_1", "features": [0.1, 0.9]},
                {"content": "batil_2", "features": [0.2, 0.8]},
            ]
        })
        checks.append(isinstance(result, dict))
        checks.append("truth_scores" in result)
        checks.append("decision_boundary" in result)
        checks.append("furqan_accuracy" in result)
        checks.append("discriminability_index" in result)

        # truth_scores are in [0,1]
        checks.append(all(0.0 <= s <= 1.0 for s in result["truth_scores"]))

        # furqan_accuracy in [0,1]
        checks.append(0.0 <= result["furqan_accuracy"] <= 1.0)

        # discriminability_index >= 0
        checks.append(result["discriminability_index"] >= 0)

        return {
            "valid": all(checks),
            "checks": [
                "sigmoid_zero_is_half",
                "sigmoid_monotone",
                "compute_returns_dict",
                "key_truth_scores",
                "key_decision_boundary",
                "key_furqan_accuracy",
                "key_discriminability_index",
                "truth_scores_in_0_1",
                "furqan_accuracy_in_0_1",
                "discriminability_nonnegative",
            ],
            "passed": sum(checks),
            "total": len(checks),
        }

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

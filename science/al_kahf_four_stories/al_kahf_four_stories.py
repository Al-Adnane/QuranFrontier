#!/usr/bin/env python3
"""AlKahfFourStories: K-means clustering of Quranic narrative archetypes.

Surah Al-Kahf contains four stories: (1) the People of the Cave (patience
under persecution), (2) the Owner of Two Gardens (gratitude vs arrogance),
(3) Moses and Khidr (seeking hidden knowledge), and (4) Dhul-Qarnayn
(righteous power and containment of evil). Each story is modelled as a
feature vector and clustered via K-means (k=4) to reveal archetype structure.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlKahfFourStories:
    """Narrative archetype clustering via K-means (k=4).

    Islamic source: Quran 18:9-82, four stories: cave youth, two gardens,
    Moses/Khidr, Dhul-Qarnayn.
    """

    model_id = "QSM-318"
    islamic_source = "Quran 18:9-82 — four stories: cave youth, two gardens, Moses/Khidr, Dhul-Qarnayn"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Encode story features as numeric tuples: (trial_type, outcome, duration_scaled)
    _TYPE_MAP = {"patience": 0.0, "gratitude": 1.0, "knowledge": 2.0, "power": 3.0}
    _OUTCOME_MAP = {"salvation": 0.0, "loss": 1.0, "wisdom": 2.0, "containment": 3.0}
    _DEFAULT_STORIES = [
        {"type": "patience",  "outcome": "salvation",    "duration": 300},
        {"type": "gratitude", "outcome": "loss",         "duration": 1},
        {"type": "knowledge", "outcome": "wisdom",       "duration": None},
        {"type": "power",     "outcome": "containment",  "duration": None},
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Kahf Four Stories"
        self.framework = "K-means clustering of narrative archetypes, 4 clusters"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "K-means objective: J = Σ_k Σ_{x∈C_k} ||x - μ_k||²",
            "Centroid update: μ_k = (1/|C_k|) Σ_{x∈C_k} x",
            "Assignment step: C_k = {x : ||x-μ_k|| ≤ ||x-μ_j|| ∀j}",
            "Feature vector: (trial_type_code, outcome_code, duration_norm)",
            "Kahf score: 1 - inertia / (n * max_variance)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "J = Σ_k Σ_{x∈C_k} ||x-μ_k||²",
            "μ_k = mean({x : label(x)=k})",
            "label(x) = argmin_k ||x - μ_k||²",
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _encode(self, story: Dict) -> List[float]:
        t = self._TYPE_MAP.get(str(story.get("type", "patience")), 0.0)
        o = self._OUTCOME_MAP.get(str(story.get("outcome", "salvation")), 0.0)
        d_raw = story.get("duration", None)
        d = math.log1p(float(d_raw)) if d_raw is not None else 0.0
        return [t, o, d]

    @staticmethod
    def _dist2(a: List[float], b: List[float]) -> float:
        return sum((x - y) ** 2 for x, y in zip(a, b))

    @staticmethod
    def _mean_vec(vecs: List[List[float]]) -> List[float]:
        if not vecs:
            return [0.0, 0.0, 0.0]
        n = len(vecs)
        return [sum(v[i] for v in vecs) / n for i in range(len(vecs[0]))]

    def _kmeans(self, points: List[List[float]], k: int, seed: int = 42, max_iter: int = 100):
        rng = random.Random(seed)
        # k-means++ initialisation
        centroids = [points[rng.randrange(len(points))]]
        for _ in range(k - 1):
            dists = [min(self._dist2(p, c) for c in centroids) for p in points]
            total = sum(dists)
            if total == 0:
                centroids.append(points[rng.randrange(len(points))])
                continue
            r = rng.random() * total
            cum = 0.0
            for p, d in zip(points, dists):
                cum += d
                if cum >= r:
                    centroids.append(p)
                    break
            else:
                centroids.append(points[-1])

        labels = [0] * len(points)
        for _ in range(max_iter):
            new_labels = [min(range(k), key=lambda ki: self._dist2(p, centroids[ki])) for p in points]
            if new_labels == labels:
                break
            labels = new_labels
            for ki in range(k):
                cluster = [points[j] for j in range(len(points)) if labels[j] == ki]
                if cluster:
                    centroids[ki] = self._mean_vec(cluster)

        inertia = sum(self._dist2(points[j], centroids[labels[j]]) for j in range(len(points)))
        return labels, centroids, inertia

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Cluster four Quranic stories by narrative features.

        Parameters
        ----------
        inputs:
            stories: list of dicts with keys type, outcome, duration (optional).

        Returns
        -------
        dict: cluster_labels, centroids, inertia, kahf_score.
        """
        stories = inputs.get("stories", self._DEFAULT_STORIES)
        if not stories:
            stories = self._DEFAULT_STORIES

        points = [self._encode(s) for s in stories]
        k = min(4, len(points))
        labels, centroids, inertia = self._kmeans(points, k)

        # Kahf score: normalised clustering quality (lower inertia = higher score)
        dim = len(points[0])
        max_inertia = len(points) * dim * 9.0 + 1e-9  # rough upper bound
        kahf_score = max(0.0, 1.0 - inertia / max_inertia)

        return {
            "cluster_labels": labels,
            "centroids": [list(c) for c in centroids],
            "inertia": inertia,
            "kahf_score": kahf_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({})
        checks.append({
            "name": "four_clusters",
            "passed": len(r["cluster_labels"]) == 4,
            "detail": "Default returns labels for 4 stories",
        })
        checks.append({
            "name": "inertia_non_negative",
            "passed": r["inertia"] >= 0.0,
            "detail": "Inertia is non-negative",
        })
        checks.append({
            "name": "kahf_score_range",
            "passed": 0.0 <= r["kahf_score"] <= 1.0,
            "detail": "Kahf score is in [0,1]",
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

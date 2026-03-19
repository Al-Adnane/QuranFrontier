#!/usr/bin/env python3
"""AlAnamTaxonomyClustering: K-means clustering model of creature communities.

Quran 6:38 declares that every creature on earth and every flying bird forms
communities (umam) like human communities. This model formalises taxonomic
grouping using k-means clustering — finding natural clusters in feature space.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlAnamTaxonomyClustering:
    """K-means clustering for creature/community taxonomy.

    Islamic source: Quran 6:38, "there is no creature on earth nor bird that
    flies except communities like yours".
    """

    model_id = "QSM-306"
    islamic_source = ("Quran 6:38, 'there is no creature on earth nor bird that "
                      "flies except communities like yours'")
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Anam Taxonomy Clustering"
        self.framework = "Hierarchical clustering (k-means), community taxonomy"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "k-means objective: J = sum_k sum_{x in C_k} ||x - mu_k||^2",
            "Cluster centroid: mu_k = (1/|C_k|) sum_{x in C_k} x",
            "Assignment step: C_k = {x : ||x-mu_k|| <= ||x-mu_j|| for all j}",
            "Inertia: within-cluster sum of squared distances",
            "Silhouette coefficient: (b-a)/max(a,b) per sample",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "J = sum_{k=1}^{K} sum_{x in C_k} ||x - mu_k||^2",
            "mu_k = mean(C_k)",
            "silhouette_approx = (b - a) / max(a, b)",
            "taxonomy_score = silhouette_approx * exp(-inertia / (n*K))",
        ]

    def _dist(self, a: List[float], b: List[float]) -> float:
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

    def _kmeans(self, points: List[List[float]], k: int, max_iter: int = 100,
                seed: int = 42) -> tuple:
        """Run k-means and return (labels, centroids, inertia)."""
        n = len(points)
        if n == 0 or k <= 0:
            return [], [], 0.0

        k = min(k, n)
        rng = random.Random(seed)

        # Initialise centroids with k random points
        indices = rng.sample(range(n), k)
        centroids = [points[i][:] for i in indices]

        labels = [0] * n
        for _ in range(max_iter):
            # Assignment step
            new_labels = []
            for pt in points:
                dists = [self._dist(pt, c) for c in centroids]
                new_labels.append(dists.index(min(dists)))

            # Check convergence
            if new_labels == labels:
                break
            labels = new_labels

            # Update step
            dim = len(points[0])
            new_centroids = []
            for ki in range(k):
                cluster_pts = [points[j] for j in range(n) if labels[j] == ki]
                if cluster_pts:
                    centroid = [sum(p[d] for p in cluster_pts) / len(cluster_pts) for d in range(dim)]
                else:
                    centroid = centroids[ki][:]
                new_centroids.append(centroid)
            centroids = new_centroids

        # Compute inertia
        inertia = sum(self._dist(points[i], centroids[labels[i]]) ** 2 for i in range(n))
        return labels, centroids, inertia

    def _silhouette_approx(self, points: List[List[float]], labels: List[int], k: int) -> float:
        """Approximate silhouette score."""
        n = len(points)
        if n <= 1 or k <= 1:
            return 0.0

        scores = []
        for i in range(n):
            same = [points[j] for j in range(n) if j != i and labels[j] == labels[i]]
            other_clusters = set(labels) - {labels[i]}
            if not same or not other_clusters:
                continue
            a = sum(self._dist(points[i], p) for p in same) / len(same)
            b_vals = []
            for lbl in other_clusters:
                cluster = [points[j] for j in range(n) if labels[j] == lbl]
                if cluster:
                    b_vals.append(sum(self._dist(points[i], p) for p in cluster) / len(cluster))
            if not b_vals:
                continue
            b = min(b_vals)
            mx = max(a, b)
            scores.append((b - a) / mx if mx > 0 else 0.0)

        return sum(scores) / len(scores) if scores else 0.0

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Cluster points and compute taxonomy statistics.

        Parameters
        ----------
        inputs:
            points    : list of [x,y] — data points to cluster (default grid).
            n_clusters: int           — number of clusters K (default 3).

        Returns
        -------
        dict with keys:
            cluster_labels  : list — cluster assignment per point.
            inertia         : float — within-cluster sum of squares.
            silhouette_approx: float — mean silhouette coefficient.
            taxonomy_score  : float — combined quality measure [0,1].
        """
        points: List[List[float]] = inputs.get("points", None)
        n_clusters: int = int(inputs.get("n_clusters", 3))

        if points is None or len(points) == 0:
            # Default: 9 points in a 3x3 grid
            points = [[i * 3.0, j * 3.0] for i in range(3) for j in range(3)]

        labels, centroids, inertia = self._kmeans(points, n_clusters)
        silhouette = self._silhouette_approx(points, labels, n_clusters)

        n = len(points)
        taxonomy_score = max(0.0, min(1.0, (silhouette + 1.0) / 2.0 * math.exp(-inertia / (n * n_clusters + 1))))

        return {
            "cluster_labels": labels,
            "inertia": inertia,
            "silhouette_approx": silhouette,
            "taxonomy_score": taxonomy_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Well-separated clusters
        pts = [[0, 0], [0.1, 0], [0, 0.1], [10, 10], [10.1, 10], [10, 10.1]]
        r = self.compute({"points": pts, "n_clusters": 2})

        checks.append({
            "name": "labels_correct_count",
            "passed": len(r["cluster_labels"]) == len(pts),
            "detail": "Number of labels matches number of points",
        })
        checks.append({
            "name": "inertia_nonneg",
            "passed": r["inertia"] >= 0.0,
            "detail": "Inertia is non-negative",
        })
        checks.append({
            "name": "taxonomy_score_range",
            "passed": 0.0 <= r["taxonomy_score"] <= 1.0,
            "detail": "Taxonomy score is in [0,1]",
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

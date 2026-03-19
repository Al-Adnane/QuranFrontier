#!/usr/bin/env python3
"""AlZumarClusteringGroups: Population clustering inspired by Surah Al-Zumar.

Surah Al-Zumar (39) describes the Day of Judgement: 'those who disbelieved are
driven to Hell in groups (zumar)' (39:71) and 'those who feared their Lord are
led to Paradise in groups' (39:73). This module formalises group formation as
k-means++ clustering — assigning each member of a population to the closest
group centroid.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlZumarClusteringGroups:
    """k-means++ clustering model grounded in Surah Al-Zumar.

    Islamic source: Quran 39:71-73, people driven in groups to Jahannam/Jannah.
    """

    model_id = "QSM-339"
    islamic_source = "Quran 39:71-73 (people driven in groups to Jahannam/Jannah)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al Zumar Clustering Groups"
        self.framework = "k-means++ clustering, group assignment"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "k-means objective: J = Σ_k Σ_{x∈C_k} ||x - μ_k||²",
            "Centroid update: μ_k = (1/|C_k|) Σ_{x∈C_k} x",
            "Assignment: label(x) = argmin_k ||x - μ_k||",
            "Inertia: Σ_i ||x_i - μ_{label_i}||²",
            "Zumar score: tanh(1 / (1 + inertia_normalised))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "argmin_C Σ_k Σ_{x∈C_k} ||x - μ_k||²",
            "μ_k = mean of points assigned to cluster k",
            "D(x)² = min_i ||x - c_i||²  (k-means++ init)",
            "Inertia = Σ_i d(x_i, centroid_{label_i})²",
            "Zumar score = tanh(k / (1 + inertia))",
        ]

    @staticmethod
    def _dist(a: List[float], b: List[float]) -> float:
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

    @staticmethod
    def _dist2(a: List[float], b: List[float]) -> float:
        return sum((x - y) ** 2 for x, y in zip(a, b))

    def _kmeans_pp_init(self, data: List[List[float]], k: int, rng: random.Random) -> List[List[float]]:
        """k-means++ initialisation."""
        centroids = [rng.choice(data)[:]]
        for _ in range(1, k):
            dists = [min(self._dist2(x, c) for c in centroids) for x in data]
            total = sum(dists) or 1e-12
            r = rng.random() * total
            cumulative = 0.0
            chosen = data[-1]
            for i, d in enumerate(dists):
                cumulative += d
                if cumulative >= r:
                    chosen = data[i]
                    break
            centroids.append(chosen[:])
        return centroids

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Cluster population data into k groups.

        Parameters
        ----------
        inputs:
            data : List[List[float]] — data points (each a list of floats).
            k    : int               — number of clusters.
            seed : int               — random seed.

        Returns
        -------
        dict with keys: labels, centroids, inertia, zumar_score.
        """
        data: List[List[float]] = inputs.get("data", [[1.0], [2.0], [10.0], [11.0]])
        k: int = int(inputs.get("k", 2))
        seed: int = int(inputs.get("seed", 42))

        # Ensure 2-D
        if data and not isinstance(data[0], list):
            data = [[float(x)] for x in data]
        data = [[float(v) for v in row] for row in data]

        n = len(data)
        if n == 0:
            return {"labels": [], "centroids": [], "inertia": 0.0, "zumar_score": 0.0}
        k = max(1, min(k, n))

        rng = random.Random(seed)
        centroids = self._kmeans_pp_init(data, k, rng)

        max_iter = 300
        labels = [0] * n
        for _ in range(max_iter):
            # Assignment
            new_labels = [
                min(range(k), key=lambda j, xi=x: self._dist2(xi, centroids[j]))
                for x in data
            ]
            if new_labels == labels:
                break
            labels = new_labels
            # Update centroids
            dim = len(data[0])
            new_centroids = []
            for j in range(k):
                cluster_pts = [data[i] for i in range(n) if labels[i] == j]
                if cluster_pts:
                    centroid = [sum(p[d] for p in cluster_pts) / len(cluster_pts) for d in range(dim)]
                else:
                    centroid = centroids[j][:]
                new_centroids.append(centroid)
            centroids = new_centroids

        inertia = sum(self._dist2(data[i], centroids[labels[i]]) for i in range(n))
        zumar_score = math.tanh(k / (1.0 + inertia / (n + 1e-12)))

        return {
            "labels": labels,
            "centroids": centroids,
            "inertia": inertia,
            "zumar_score": zumar_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"data": [[0.0], [0.1], [10.0], [10.1]], "k": 2, "seed": 0})
        checks.append({
            "name": "labels_length",
            "passed": len(r["labels"]) == 4,
            "detail": "Each data point gets a label",
        })
        checks.append({
            "name": "centroids_count",
            "passed": len(r["centroids"]) == 2,
            "detail": "Number of centroids equals k",
        })
        checks.append({
            "name": "inertia_non_negative",
            "passed": r["inertia"] >= 0.0,
            "detail": "Inertia is non-negative",
        })
        checks.append({
            "name": "zumar_score_range",
            "passed": 0.0 <= r["zumar_score"] <= 1.0,
            "detail": "Zumar score in [0, 1]",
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

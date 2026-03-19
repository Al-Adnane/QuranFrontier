#!/usr/bin/env python3
"""BurujConstellationGraph: Buruj as a geometric proximity graph.

Buruj (بروج) — celestial mansions / constellations — is modelled as a graph
G = (V, E) where vertices are stars and edges connect stars closer than a
threshold distance. A minimum spanning tree (Prim's algorithm) reveals the
minimal connectivity of the constellation.
"""
from typing import Any, Dict, List, Optional, Tuple
import math


class BurujConstellationGraph:
    """Graph-theoretic constellation model grounded in Buruj.

    Islamic source: Al-Buruj 85:1; Al-Hijr 15:16
    ('By the sky containing great stars.')
    """

    model_id = "QSM-614"
    islamic_source = "Quran 85:1 (Al-Buruj); 15:16 (Al-Hijr)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Buruj Constellation Graph"
        self.framework = (
            "Graph G=(V,E); proximity edges E={u,v: d(u,v)<threshold}; "
            "minimum spanning tree; Euclidean star positions"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Graph: G = (V, E) with V = stars, E = proximity pairs",
            "Edge criterion: (u,v) ∈ E iff d(u,v) < threshold",
            "Euclidean distance: d(u,v) = sqrt((x_u-x_v)^2 + (y_u-y_v)^2)",
            "Minimum spanning tree: T ⊂ E, connected, |T| = |V|-1, min sum w(e)",
            "Graph density: rho = 2|E| / (|V|*(|V|-1))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "d(u,v) = sqrt(sum_k (u_k - v_k)^2)",
            "E = {(u,v) : d(u,v) < threshold}",
            "MST weight = sum_{e in T} d(e)",
            "density = 2*|E| / (|V|*(|V|-1))",
            "average_degree = 2*|E| / |V|",
        ]

    @staticmethod
    def _dist(a: List[float], b: List[float]) -> float:
        return math.sqrt(sum((ai - bi) ** 2 for ai, bi in zip(a, b)))

    def _prim_mst(
        self, vertices: List[List[float]]
    ) -> Tuple[float, List[Tuple[int, int]]]:
        """Prim's MST on a complete graph with Euclidean weights."""
        n = len(vertices)
        if n == 0:
            return 0.0, []
        if n == 1:
            return 0.0, []

        in_mst = [False] * n
        min_edge = [float("inf")] * n
        parent = [-1] * n
        min_edge[0] = 0.0

        mst_edges: List[Tuple[int, int]] = []
        total_weight = 0.0

        for _ in range(n):
            # Pick vertex with minimum key not yet in MST
            u = min(
                (i for i in range(n) if not in_mst[i]),
                key=lambda i: min_edge[i],
            )
            in_mst[u] = True
            total_weight += min_edge[u]
            if parent[u] != -1:
                mst_edges.append((parent[u], u))

            for v in range(n):
                if not in_mst[v]:
                    d = self._dist(vertices[u], vertices[v])
                    if d < min_edge[v]:
                        min_edge[v] = d
                        parent[v] = u

        return total_weight, mst_edges

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Build constellation proximity graph and compute MST.

        Parameters
        ----------
        inputs:
            stars    : List[List[float]] — 2-D positions of stars.
            threshold: float             — proximity edge threshold.

        Returns
        -------
        dict with keys:
            n_vertices    : number of stars.
            n_edges       : edges in proximity graph.
            density       : graph density.
            mst_weight    : total MST edge weight.
            n_mst_edges   : |V|-1 (for connected graph).
            avg_degree    : average vertex degree.
        """
        stars: List[List[float]] = inputs.get("stars", [
            [0.0, 0.0], [1.0, 0.5], [2.0, 0.0],
            [1.0, 1.5], [3.0, 1.0], [0.5, 2.0],
        ])
        threshold: float = float(inputs.get("threshold", 2.0))

        n = len(stars)
        edges = []
        for i in range(n):
            for j in range(i + 1, n):
                if self._dist(stars[i], stars[j]) < threshold:
                    edges.append((i, j))

        max_edges = n * (n - 1) / 2 if n > 1 else 1
        density = len(edges) / max_edges if max_edges > 0 else 0.0
        avg_degree = 2 * len(edges) / n if n > 0 else 0.0

        mst_weight, mst_edges = self._prim_mst(stars)

        return {
            "n_vertices": n,
            "n_edges": len(edges),
            "density": density,
            "mst_weight": mst_weight,
            "n_mst_edges": len(mst_edges),
            "avg_degree": avg_degree,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({})
        checks.append({
            "name": "mst_has_n_minus_one_edges",
            "passed": r1["n_mst_edges"] == r1["n_vertices"] - 1,
            "detail": "MST of n vertices has exactly n-1 edges",
        })

        checks.append({
            "name": "density_in_range",
            "passed": 0.0 <= r1["density"] <= 1.0,
            "detail": "Graph density is a valid fraction",
        })

        checks.append({
            "name": "mst_weight_nonneg",
            "passed": r1["mst_weight"] >= 0.0,
            "detail": "MST weight is non-negative",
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

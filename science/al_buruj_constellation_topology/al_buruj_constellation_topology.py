#!/usr/bin/env python3
"""AlBurujConstellationTopology: Graph topology of constellation patterns via MST.

Al-Buruj (البروج) refers to the constellations mentioned in Quran 85:1. This
model formalises stellar patterns as a complete weighted graph and computes
the minimum spanning tree (MST) using Prim's algorithm, reflecting the
minimal-energy connectivity structure of star groupings.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlBurujConstellationTopology:
    """Constellation topology model grounded in MST graph theory.

    Islamic source: Quran 85:1, "By the sky with its constellations (buruj)".
    Stars are modelled as nodes; edge weights are Euclidean distances; the MST
    captures the minimal spanning structure of the constellation.
    """

    model_id = "QSM-385"
    islamic_source = "Quran 85:1, 'By the sky with its constellations (buruj)'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Buruj Constellation Topology"
        self.framework = "Graph topology of constellation patterns, minimum spanning tree"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Complete weighted graph G = (V, E, w) where V = star positions",
            "Edge weight: w(u,v) = Euclidean distance d(u,v) = sqrt((x2-x1)²+(y2-y1)²)",
            "Minimum spanning tree T ⊆ E with |T| = |V|-1 and minimum Σw(e)",
            "Graph diameter: max shortest path between any two nodes",
            "Buruj score: normalized MST efficiency measure in [0,1]",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "MST minimizes Σ w(e) for spanning tree T",
            "Prim's algorithm: greedy edge selection from frontier set",
            "d(u,v) = sqrt((xu-xv)² + (yu-yv)²)",
            "diameter = max_{u,v ∈ V} d_T(u,v) (tree distance)",
            "buruj_score = 1 - mst_weight / total_possible_weight",
        ]

    def _euclidean(self, p1: List[float], p2: List[float]) -> float:
        return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

    def _prim_mst(self, positions: List[List[float]]) -> tuple:
        """Prim's MST algorithm. Returns (total_weight, edges)."""
        n = len(positions)
        if n < 2:
            return 0.0, []

        in_tree = [False] * n
        min_cost = [math.inf] * n
        parent = [-1] * n
        min_cost[0] = 0.0

        edges = []
        total_weight = 0.0

        for _ in range(n):
            # Pick minimum cost vertex not yet in tree
            u = -1
            for v in range(n):
                if not in_tree[v] and (u == -1 or min_cost[v] < min_cost[u]):
                    u = v
            if u == -1:
                break
            in_tree[u] = True
            total_weight += min_cost[u]
            if parent[u] != -1:
                edges.append((parent[u], u, min_cost[u]))

            # Update neighbors
            for v in range(n):
                if not in_tree[v]:
                    d = self._euclidean(positions[u], positions[v])
                    if d < min_cost[v]:
                        min_cost[v] = d
                        parent[v] = u

        return total_weight, edges

    def _tree_diameter(self, positions: List[List[float]], edges: list) -> float:
        """Approximate tree diameter as max edge weight in MST (lower bound)."""
        if not edges:
            return 0.0
        # Build adjacency list for BFS-based exact diameter
        n = len(positions)
        adj: Dict[int, List] = {i: [] for i in range(n)}
        for u, v, w in edges:
            adj[u].append((v, w))
            adj[v].append((u, w))

        def bfs_farthest(start: int):
            dist = [-1.0] * n
            dist[start] = 0.0
            queue = [start]
            farthest = start
            while queue:
                nxt = []
                for node in queue:
                    for nb, w in adj[node]:
                        if dist[nb] < 0:
                            dist[nb] = dist[node] + w
                            if dist[nb] > dist[farthest]:
                                farthest = nb
                            nxt.append(nb)
                queue = nxt
            return farthest, dist[farthest]

        far1, _ = bfs_farthest(0)
        far2, diameter = bfs_farthest(far1)
        return diameter

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute MST of star positions and derived topology metrics.

        Parameters
        ----------
        inputs:
            star_positions : List[[x,y]] — star coordinates (optional if n_stars given).
            n_stars        : int          — number of random stars to generate.
            seed           : int          — RNG seed.

        Returns
        -------
        dict with keys: mst_weight, n_edges, diameter, buruj_score.
        """
        seed = int(inputs.get("seed", 42))
        n_stars = int(inputs.get("n_stars", 8))
        star_positions = inputs.get("star_positions", None)

        rng = random.Random(seed)
        if star_positions is None or len(star_positions) < 2:
            star_positions = [[rng.uniform(0, 100), rng.uniform(0, 100)]
                              for _ in range(max(n_stars, 2))]

        positions = [[float(p[0]), float(p[1])] for p in star_positions]
        n = len(positions)

        mst_weight, mst_edges = self._prim_mst(positions)
        n_edges = len(mst_edges)
        diameter = self._tree_diameter(positions, mst_edges)

        # Total possible weight (sum of all pairwise distances) for normalization
        total_pw = sum(
            self._euclidean(positions[i], positions[j])
            for i in range(n) for j in range(i + 1, n)
        )
        buruj_score = float(1.0 - mst_weight / total_pw) if total_pw > 0 else 0.0
        buruj_score = max(0.0, min(1.0, buruj_score))

        return {
            "mst_weight": round(mst_weight, 6),
            "n_edges": n_edges,
            "diameter": round(diameter, 6),
            "buruj_score": round(buruj_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"n_stars": 5, "seed": 0})
        checks.append({
            "name": "mst_weight_positive",
            "passed": r["mst_weight"] > 0,
            "detail": "MST weight is positive for non-degenerate star positions",
        })
        checks.append({
            "name": "n_edges_correct",
            "passed": r["n_edges"] == 4,
            "detail": "MST of n nodes has exactly n-1 edges",
        })
        checks.append({
            "name": "buruj_score_range",
            "passed": 0.0 <= r["buruj_score"] <= 1.0,
            "detail": "Buruj score is a valid normalized measure",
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

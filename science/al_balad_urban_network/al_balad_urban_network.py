#!/usr/bin/env python3
"""AlBaladUrbanNetwork: Urban network graph analysis with betweenness centrality.

Al-Balad (البلد) refers to Mecca (Quran 90:1-3). This module models an urban
network as a random graph and computes betweenness centrality and clustering
coefficients — key metrics of a city's connectivity and resilience.
"""
from typing import Any, Dict, List, Optional
import math
import random
from collections import deque


class AlBaladUrbanNetwork:
    """Urban network topology model grounded in graph centrality theory.

    Islamic source: Quran 90:1-3, "I swear by this city (Mecca)".
    The city of Mecca, with its concentric structure around the Kaaba, inspires
    analysis of urban network topology using betweenness centrality.
    """

    model_id = "QSM-390"
    islamic_source = "Quran 90:1-3, 'I swear by this city (Mecca)'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Balad Urban Network"
        self.framework = "Urban network graph, betweenness centrality"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Random graph G(n,p): n nodes, each edge included with probability p",
            "Betweenness centrality: C_B(v) = Σ_{s≠v≠t} σ_st(v)/σ_st",
            "Clustering coefficient: C(v) = (triangles through v) / (possible triangles)",
            "Average path length: L = (1/n(n-1)) Σ_{u≠v} d(u,v)",
            "Connected component analysis for network robustness",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "C_B(v) = Σ_{s≠v≠t} σ_st(v)/σ_st",
            "C(v) = 2T(v) / (k_v(k_v-1))",
            "L = Σ d(u,v) / (n(n-1))",
            "balad_score = mean(C_B) * (1 - 1/n)",
            "Edge probability: p ∈ [0,1] controls network density",
        ]

    def _build_random_graph(self, n: int, p: float, rng: random.Random) -> Dict[int, List[int]]:
        adj: Dict[int, List[int]] = {i: [] for i in range(n)}
        for i in range(n):
            for j in range(i + 1, n):
                if rng.random() < p:
                    adj[i].append(j)
                    adj[j].append(i)
        return adj

    def _bfs_shortest_paths(self, adj: Dict[int, List[int]], source: int, n: int):
        """BFS from source. Returns distances and number of shortest paths."""
        dist = [-1] * n
        sigma = [0] * n
        dist[source] = 0
        sigma[source] = 1
        queue = deque([source])
        order = []
        while queue:
            v = queue.popleft()
            order.append(v)
            for w in adj[v]:
                if dist[w] < 0:
                    dist[w] = dist[v] + 1
                    queue.append(w)
                if dist[w] == dist[v] + 1:
                    sigma[w] += sigma[v]
        return dist, sigma, order

    def _betweenness_centrality(self, adj: Dict[int, List[int]], n: int) -> List[float]:
        """Brandes-style betweenness centrality (unweighted)."""
        bc = [0.0] * n
        for s in range(n):
            dist, sigma, order = self._bfs_shortest_paths(adj, s, n)
            delta = [0.0] * n
            while order:
                w = order.pop()
                for v in adj[w]:
                    if dist[v] == dist[w] - 1 and sigma[w] > 0:
                        delta[v] += (sigma[v] / sigma[w]) * (1 + delta[w])
                if w != s:
                    bc[w] += delta[w]
        # Normalize
        if n > 2:
            norm = 1.0 / ((n - 1) * (n - 2))
            bc = [b * norm for b in bc]
        return bc

    def _clustering_coefficient(self, adj: Dict[int, List[int]], n: int) -> float:
        total = 0.0
        count = 0
        for v in range(n):
            neighbors = adj[v]
            k = len(neighbors)
            if k < 2:
                continue
            triangles = 0
            nb_set = set(neighbors)
            for i in range(len(neighbors)):
                for j in range(i + 1, len(neighbors)):
                    if neighbors[j] in nb_set and neighbors[i] in nb_set:
                        if neighbors[j] in adj[neighbors[i]]:
                            triangles += 1
            total += 2.0 * triangles / (k * (k - 1))
            count += 1
        return total / count if count > 0 else 0.0

    def _avg_path_length(self, adj: Dict[int, List[int]], n: int) -> float:
        total_dist = 0.0
        pairs = 0
        for s in range(n):
            dist, _, _ = self._bfs_shortest_paths(adj, s, n)
            for t in range(n):
                if t != s and dist[t] >= 0:
                    total_dist += dist[t]
                    pairs += 1
        return total_dist / pairs if pairs > 0 else 0.0

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute urban network topology metrics.

        Parameters
        ----------
        inputs:
            n_nodes   : int   — number of network nodes (default 10).
            edge_prob : float — probability of each edge (default 0.3).
            seed      : int   — RNG seed (default 42).

        Returns
        -------
        dict with keys: betweenness, clustering_coeff, avg_path_length, balad_score.
        """
        n = int(inputs.get("n_nodes", 10))
        p = float(inputs.get("edge_prob", 0.3))
        seed = int(inputs.get("seed", 42))

        n = max(n, 2)
        p = max(0.0, min(1.0, p))

        rng = random.Random(seed)
        adj = self._build_random_graph(n, p, rng)

        bc = self._betweenness_centrality(adj, n)
        clustering = self._clustering_coefficient(adj, n)
        apl = self._avg_path_length(adj, n)

        mean_bc = sum(bc) / n if n > 0 else 0.0
        balad_score = math.tanh(mean_bc * n)
        balad_score = max(0.0, min(1.0, balad_score))

        return {
            "betweenness": [round(b, 6) for b in bc],
            "clustering_coeff": round(clustering, 6),
            "avg_path_length": round(apl, 6),
            "balad_score": round(balad_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"n_nodes": 8, "edge_prob": 0.5, "seed": 0})
        checks.append({
            "name": "betweenness_length_correct",
            "passed": len(r["betweenness"]) == 8,
            "detail": "Betweenness list has one entry per node",
        })
        checks.append({
            "name": "clustering_coeff_range",
            "passed": 0.0 <= r["clustering_coeff"] <= 1.0,
            "detail": "Clustering coefficient in [0,1]",
        })
        checks.append({
            "name": "avg_path_length_positive",
            "passed": r["avg_path_length"] >= 0.0,
            "detail": "Average path length is non-negative",
        })
        checks.append({
            "name": "balad_score_range",
            "passed": 0.0 <= r["balad_score"] <= 1.0,
            "detail": "Balad score in [0,1]",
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

#!/usr/bin/env python3
"""AlMaarijLadderGraph: Ladder graph topology from Surah Al-Maarij.

Quran 70:3-4 describes Allah as 'Lord of the Ascending Stairways' where angels
ascend to Him in a day equivalent to 50,000 years. This module models the
ladder graph topology: a hierarchical ascending structure with rungs and levels.
"""
from typing import Any, Dict, List, Optional
import math
from collections import deque


class AlMaarijLadderGraph:
    """Ladder graph topology model grounded in Surah Al-Maarij.

    Islamic source: Quran 70:3-4 — Lord of the Ascending Stairways,
    angels ascend in a day = 50,000 years.
    """

    model_id = "QSM-370"
    islamic_source = "Quran 70:3-4 — Lord of the Ascending Stairways"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Maarij Ladder Graph"
        self.framework = "Ladder graph topology, shortest path on hierarchical structure"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Ladder graph L_n: two parallel paths P1 and P2 of n nodes each",
            "Nodes: (i,0) and (i,1) for i in 0..n-1",
            "Edges: rungs (i,0)-(i,1), and rails (i,j)-(i+1,j)",
            "Diameter: longest shortest path between any two nodes",
            "Average path length: mean of all pairwise shortest paths",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "n_nodes = 2 * n_rungs",
            "n_edges = 3*(n_rungs-1) + 1 (rungs + 2 rails)",
            "diameter(L_n) = n_rungs (path along one rail)",
            "avg_path_length = Σ_{u<v} d(u,v) / C(n_nodes, 2)",
            "maarij_score = tanh(n_rungs / diameter)",
        ]

    def _build_ladder(self, n_rungs: int) -> Dict:
        """Build adjacency list for ladder graph."""
        adj = {(i, s): [] for i in range(n_rungs) for s in range(2)}
        for i in range(n_rungs):
            # Rung
            adj[(i, 0)].append((i, 1))
            adj[(i, 1)].append((i, 0))
            # Rails
            if i + 1 < n_rungs:
                adj[(i, 0)].append((i + 1, 0))
                adj[(i + 1, 0)].append((i, 0))
                adj[(i, 1)].append((i + 1, 1))
                adj[(i + 1, 1)].append((i, 1))
        return adj

    def _bfs_distances(self, adj: Dict, start: tuple) -> Dict:
        """BFS shortest distances from start node."""
        dist = {start: 0}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        return dist

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Build ladder graph and compute topological metrics.

        Parameters
        ----------
        inputs:
            n_rungs: int — number of rungs in the ladder (default 5).
            n_levels: int — (unused, for API compat).

        Returns
        -------
        dict with keys: diameter, n_nodes, avg_path_length, maarij_score
        """
        n_rungs: int = max(2, int(inputs.get("n_rungs", 5)))

        adj = self._build_ladder(n_rungs)
        nodes = list(adj.keys())
        n_nodes = len(nodes)

        # Compute all-pairs shortest paths via BFS
        all_dists = []
        diameter = 0
        for u in nodes:
            dists = self._bfs_distances(adj, u)
            for v, d in dists.items():
                if v != u:
                    all_dists.append(d)
                    diameter = max(diameter, d)

        avg_path_length = sum(all_dists) / len(all_dists) if all_dists else 0.0
        maarij_score = math.tanh(n_rungs / (diameter + 1e-9))

        return {
            "diameter": diameter,
            "n_nodes": n_nodes,
            "avg_path_length": avg_path_length,
            "maarij_score": maarij_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"n_rungs": 5})
        checks.append({
            "name": "n_nodes_correct",
            "passed": r["n_nodes"] == 10,
            "detail": "Ladder with 5 rungs has 10 nodes",
        })
        checks.append({
            "name": "diameter_correct",
            "passed": r["diameter"] == 5,
            "detail": "Ladder L_5 has diameter 5",
        })
        checks.append({
            "name": "avg_path_positive",
            "passed": r["avg_path_length"] > 0,
            "detail": "Average path length is positive",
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

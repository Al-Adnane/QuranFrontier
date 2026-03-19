#!/usr/bin/env python3
"""MikailProvisionNetwork: Mikail as max-flow rizq distribution network.

Mikail (ميكائيل) — Angel of provision mentioned in Al-Baqarah:98. Modelled
as a flow network: Ford-Fulkerson max-flow min-cut theorem for optimal
provision distribution.
"""
from typing import Any, Dict, List, Optional, Tuple
import math


class MikailProvisionNetwork:
    """Max-flow network model for provision distribution.

    Islamic source: Al-Baqarah:98.
    Framework: Ford-Fulkerson max-flow, min-cut theorem, network flow optimisation.
    """

    model_id = "QSM-650"
    islamic_source = "Quran Al-Baqarah:98"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mikail Provision Network"
        self.framework = "Max-flow min-cut, Ford-Fulkerson, network flow optimisation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Max-flow min-cut theorem: max_flow = min_cut",
            "Flow conservation: sum_in f = sum_out f (interior nodes)",
            "Capacity constraint: 0 <= f(u,v) <= c(u,v)",
            "Residual graph: c_f(u,v) = c(u,v) - f(u,v)",
            "Augmenting path: path with c_f > 0 from s to t",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "max_f = sum_{v} f(s, v)  (source outflow)",
            "min_cut = min sum_{(u,v) in cut} c(u,v)",
            "max_flow = min_cut  (theorem)",
            "f(u,v) + f(v,u) = 0  (skew symmetry)",
            "distribution efficiency = f* / C_total",
        ]

    def bfs_augmenting_path(self, capacity: List[List[float]],
                            source: int, sink: int) -> List[int]:
        """BFS to find augmenting path in residual graph. Returns path as node list."""
        n = len(capacity)
        visited = [False] * n
        parent = [-1] * n
        queue = [source]
        visited[source] = True
        while queue:
            u = queue.pop(0)
            for v in range(n):
                if not visited[v] and capacity[u][v] > 0:
                    visited[v] = True
                    parent[v] = u
                    if v == sink:
                        # Reconstruct path
                        path = []
                        node = sink
                        while node != -1:
                            path.append(node)
                            node = parent[node]
                        return path[::-1]
                    queue.append(v)
        return []

    def ford_fulkerson(self, capacity: List[List[float]],
                       source: int, sink: int) -> float:
        """Ford-Fulkerson max flow. Modifies capacity in-place (residual)."""
        n = len(capacity)
        # Work on a copy
        res = [row[:] for row in capacity]
        max_flow = 0.0
        while True:
            path = self.bfs_augmenting_path(res, source, sink)
            if not path:
                break
            # Find min capacity along path
            flow = float('inf')
            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                flow = min(flow, res[u][v])
            if flow == float('inf') or flow == 0:
                break
            # Update residual
            for i in range(len(path) - 1):
                u, v = path[i], path[i + 1]
                res[u][v] -= flow
                res[v][u] += flow
            max_flow += flow
        return max_flow

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute max-flow provision network.

        Parameters
        ----------
        inputs:
            capacity_matrix : List[List[float]] — adjacency capacity matrix
            source          : int — source node index (default 0)
            sink            : int — sink node index (default n-1)

        Returns
        -------
        dict with max_flow, min_cut_bound, efficiency.
        """
        # Default: simple 4-node network
        default_cap = [
            [0, 10, 10, 0],
            [0, 0,  4, 8],
            [0, 0,  0, 9],
            [0, 0,  0, 0],
        ]
        cap = inputs.get("capacity_matrix", default_cap)
        source = int(inputs.get("source", 0))
        n = len(cap)
        sink = int(inputs.get("sink", n - 1))

        mf = self.ford_fulkerson(cap, source, sink)
        total_cap = sum(cap[source][v] for v in range(n))
        efficiency = mf / max(total_cap, 1e-9)

        return {
            "max_flow": mf,
            "source_capacity": total_cap,
            "efficiency": efficiency,
            "n_nodes": n,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Simple network: max flow = 17 (known result for default)
        cap = [
            [0, 10, 10, 0],
            [0, 0,  4, 8],
            [0, 0,  0, 9],
            [0, 0,  0, 0],
        ]
        mf = self.ford_fulkerson(cap, 0, 3)
        checks.append({
            "name": "max_flow_correct",
            "passed": abs(mf - 17.0) < 1e-6,
            "detail": "Ford-Fulkerson gives correct max flow of 17",
        })

        # Max flow <= min of source capacity
        cap2 = [[0, 5, 3], [0, 0, 4], [0, 0, 0]]
        mf2 = self.ford_fulkerson(cap2, 0, 2)
        checks.append({
            "name": "max_flow_bounded_by_source",
            "passed": mf2 <= 5 + 3,
            "detail": "Max flow <= total source capacity",
        })

        # Empty path on disconnected graph
        cap3 = [[0, 0], [0, 0]]
        path = self.bfs_augmenting_path(cap3, 0, 1)
        checks.append({
            "name": "no_path_disconnected",
            "passed": path == [],
            "detail": "No augmenting path in disconnected graph",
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

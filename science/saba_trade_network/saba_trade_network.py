#!/usr/bin/env python3
"""SabaTradeNetwork: Max-flow/min-cut analysis of Sabaean trade routes.

Quran 34:15-19 describes the people of Saba (Sheba) blessed with abundant
gardens and prosperous trade routes "between them and the towns We had
blessed — prominent towns in sequence." Their ingratitude led to their
dispersal. This module models the trade network as a flow graph and computes
maximum sustainable trade flow using the Ford-Fulkerson algorithm.
"""
from typing import Any, Dict, List, Optional
from collections import deque


class SabaTradeNetwork:
    """Max-flow trade network using Ford-Fulkerson (BFS augmentation).

    Islamic source: Quran 34:15-19 — people of Saba with abundant blessings and trade routes.
    """

    model_id = "QSM-334"
    islamic_source = "Quran 34:15-19 — people of Saba: blessed gardens and trade route towns"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Saba Trade Network"
        self.framework = "Trade network graph theory, max-flow optimization"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Flow network: G = (V, E, c) with capacity function c: E → ℝ⁺",
            "Flow conservation: Σ f(u,v) = Σ f(v,w)  for internal nodes",
            "Capacity constraint: 0 ≤ f(e) ≤ c(e)",
            "Max-flow = Min-cut  [Ford-Fulkerson theorem]",
            "Augmenting path: BFS in residual graph (Edmonds-Karp)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Max-flow = min-cut  [Ford-Fulkerson]",
            "f(u,v) ≤ c(u,v), Σ_v f(s,v) = total_flow",
        ]

    # ------------------------------------------------------------------
    # Ford-Fulkerson with BFS (Edmonds-Karp)
    # ------------------------------------------------------------------

    def _bfs_augment(self, cap, source, sink, n):
        """BFS to find augmenting path. Returns parent array or None."""
        visited = [-1] * n
        visited[source] = source
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v in range(n):
                if visited[v] == -1 and cap[u][v] > 0:
                    visited[v] = u
                    if v == sink:
                        return visited
                    queue.append(v)
        return None

    def _max_flow(self, nodes, edges, source, sink):
        """Compute max flow using Edmonds-Karp."""
        n = len(nodes)
        node_idx = {nd: i for i, nd in enumerate(nodes)}

        s = node_idx.get(source, 0)
        t = node_idx.get(sink, n - 1)

        # Build capacity matrix
        cap = [[0.0] * n for _ in range(n)]
        edge_list = []  # (u_idx, v_idx, capacity)
        for e in edges:
            u, v, c = e[0], e[1], float(e[2])
            ui, vi = node_idx.get(u, 0), node_idx.get(v, 0)
            cap[ui][vi] += c
            edge_list.append((ui, vi, c))

        total_flow = 0.0
        while True:
            parent = self._bfs_augment(cap, s, t, n)
            if parent is None:
                break
            # Find bottleneck
            path_flow = float("inf")
            v = t
            while v != s:
                u = parent[v]
                path_flow = min(path_flow, cap[u][v])
                v = u
            # Update residual capacities
            v = t
            while v != s:
                u = parent[v]
                cap[u][v] -= path_flow
                cap[v][u] += path_flow
                v = u
            total_flow += path_flow

        # Find bottleneck edge (edge with least remaining capacity that was used)
        bottleneck = None
        min_remaining = float("inf")
        for ui, vi, orig_cap in edge_list:
            used = orig_cap - cap[ui][vi]
            if used > 0 and cap[ui][vi] < min_remaining:
                min_remaining = cap[ui][vi]
                bottleneck = [nodes[ui], nodes[vi]]

        return total_flow, bottleneck

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute max flow through trade network.

        Parameters
        ----------
        inputs:
            nodes  : list of node identifiers (default [0,1,2,3,4]).
            edges  : list of [from, to, capacity] (default sample network).
            source : source node (default 0).
            sink   : sink node (default 4).

        Returns
        -------
        dict: max_flow, bottleneck_edge, network_efficiency, saba_score.
        """
        nodes = list(inputs.get("nodes", [0, 1, 2, 3, 4]))
        edges = list(inputs.get("edges", [
            [0, 1, 10], [0, 2, 8],
            [1, 3, 5], [1, 4, 7],
            [2, 3, 6], [2, 4, 4],
            [3, 4, 9],
        ]))
        source = inputs.get("source", 0)
        sink = inputs.get("sink", 4)

        if not nodes:
            nodes = [0, 1]
        if not edges:
            edges = [[0, 1, 1.0]]

        total_flow, bottleneck = self._max_flow(nodes, edges, source, sink)

        # Total capacity out of source
        total_capacity = sum(float(e[2]) for e in edges if e[0] == source)
        network_efficiency = total_flow / (total_capacity + 1e-9)
        network_efficiency = min(1.0, network_efficiency)

        # Saba score
        saba_score = min(1.0, network_efficiency)

        return {
            "max_flow": total_flow,
            "bottleneck_edge": bottleneck if bottleneck is not None else [],
            "network_efficiency": network_efficiency,
            "saba_score": saba_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({})
        checks.append({
            "name": "max_flow_positive",
            "passed": r["max_flow"] > 0,
            "detail": "Max flow is positive for connected network",
        })
        checks.append({
            "name": "efficiency_range",
            "passed": 0.0 <= r["network_efficiency"] <= 1.0,
            "detail": "Network efficiency in [0,1]",
        })
        checks.append({
            "name": "bottleneck_list",
            "passed": isinstance(r["bottleneck_edge"], list),
            "detail": "Bottleneck edge is a list",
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

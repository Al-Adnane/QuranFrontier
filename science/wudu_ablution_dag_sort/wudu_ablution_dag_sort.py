#!/usr/bin/env python3
"""WuduAblutionDagSort: Prescribed ablution sequence modelled as topological sort on a DAG.

Wudu (وضوء) is the Islamic ritual purification performed before prayer. The
prescribed sequence (niyyah → face → hands → head → feet) forms a directed
acyclic graph (DAG) where each node must precede its dependents. This module
implements Kahn's algorithm to verify and sort the ablution DAG.
"""
from typing import Any, Dict, List, Optional
from collections import deque


class WuduAblutionDagSort:
    """Topological sort model for Wudu ablution sequence.

    Islamic source: Quran 5:6 — "O you who have believed, when you rise to
    [perform] prayer, wash your faces and your forearms to the elbows and
    wipe over your heads and wash your feet to the ankles."
    """

    model_id = "QSM-203"
    islamic_source = "Quran 5:6 — prescribed sequence of ablution"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    DEFAULT_GRAPH = {
        "niyyah": ["face"],
        "face": ["right_hand", "left_hand"],
        "right_hand": ["head"],
        "left_hand": ["head"],
        "head": ["right_foot", "left_foot"],
        "right_foot": [],
        "left_foot": [],
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Wudu Ablution DAG Sort"
        self.framework = "Topological sort on directed acyclic graph"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Directed acyclic graph G = (V, E)",
            "In-degree: indeg(v) = |{u : (u,v) ∈ E}|",
            "Kahn's algorithm: iteratively remove zero-indegree nodes",
            "Topological order: ∀(u,v)∈E: f(u) < f(v)",
            "Wudu score: 1.0 if valid DAG order, else 0.0",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "indeg(v) = |{u : (u,v) ∈ E}|  (in-degree count)",
            "Kahn: enqueue nodes with indeg=0, decrement neighbours",
            "valid_sequence iff |order| == |V|  (no cycle)",
            "wudu_score = 1.0 if valid_sequence else 0.0",
        ]

    @staticmethod
    def _kahn_sort(graph: Dict[str, List[str]]) -> List[str]:
        """Run Kahn's topological sort; returns sorted order (may be partial if cyclic)."""
        # Collect all nodes
        all_nodes = set(graph.keys())
        for neighbours in graph.values():
            all_nodes.update(neighbours)

        # Build in-degree map
        in_degree: Dict[str, int] = {node: 0 for node in all_nodes}
        for node in graph:
            for neighbour in graph.get(node, []):
                in_degree[neighbour] = in_degree.get(neighbour, 0) + 1

        queue = deque(node for node in all_nodes if in_degree[node] == 0)
        order: List[str] = []

        while queue:
            node = queue.popleft()
            order.append(node)
            for neighbour in graph.get(node, []):
                in_degree[neighbour] -= 1
                if in_degree[neighbour] == 0:
                    queue.append(neighbour)

        return order

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute topological sort of Wudu ablution DAG.

        Parameters
        ----------
        inputs:
            graph : dict — adjacency list (default: canonical wudu DAG)
            start : str  — starting node (informational, default "niyyah")

        Returns
        -------
        dict with keys:
            order, n_nodes, n_edges, valid_sequence, wudu_score
        """
        graph: Dict[str, List[str]] = inputs.get("graph", self.DEFAULT_GRAPH)
        # start is informational only
        _start: str = inputs.get("start", "niyyah")  # noqa: F841

        # Count all nodes and edges
        all_nodes: set = set(graph.keys())
        for neighbours in graph.values():
            all_nodes.update(neighbours)
        n_nodes = len(all_nodes)
        n_edges = sum(len(v) for v in graph.values())

        order = self._kahn_sort(graph)
        valid_sequence = len(order) == n_nodes
        wudu_score = 1.0 if valid_sequence else 0.0

        return {
            "order": order,
            "n_nodes": n_nodes,
            "n_edges": n_edges,
            "valid_sequence": valid_sequence,
            "wudu_score": wudu_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        # Check 1: default graph is a valid DAG
        checks.append({
            "name": "default_graph_valid_dag",
            "passed": result["valid_sequence"] is True,
            "detail": "Canonical wudu graph has no cycles",
        })

        # Check 2: order contains all 7 nodes
        checks.append({
            "name": "all_nodes_in_order",
            "passed": len(result["order"]) == result["n_nodes"],
            "detail": "Topological sort covers all nodes",
        })

        # Check 3: wudu_score is 1.0 for valid graph
        checks.append({
            "name": "wudu_score_valid",
            "passed": result["wudu_score"] == 1.0,
            "detail": "Wudu score is 1.0 for valid sequence",
        })

        # Check 4: cyclic graph returns invalid
        cyclic = {"a": ["b"], "b": ["a"]}
        r_cyclic = self.compute({"graph": cyclic})
        checks.append({
            "name": "cyclic_graph_invalid",
            "passed": r_cyclic["valid_sequence"] is False,
            "detail": "Cyclic graph correctly identified as invalid",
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

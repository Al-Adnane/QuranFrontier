#!/usr/bin/env python3
"""ShirkAssociationGraph: Shirk as cycle in a directed graph.

Tawhid (monotheism) is modelled as a directed acyclic graph (DAG) with
Allah as the unique root and no cycles. Shirk (associating partners) is
the introduction of a directed cycle C into the graph, violating the DAG
property. A tree is the purest form: |E| = |V| - 1, no redundant edges.
"""
from typing import Any, Dict, List, Optional, Set, Tuple


class ShirkAssociationGraph:
    """Graph-theoretic model of tawhid vs shirk.

    Islamic source: Quran An-Nisa:48 (inna Allah la yaghfiru an yushraka bih);
    Al-Baqarah:22 (fa-la taj'alu lillahi andadan wa antum ta'lamun).
    """

    model_id = "QSM-557"
    islamic_source = "Quran An-Nisa:48; Al-Baqarah:22"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Shirk Association Graph"
        self.framework = (
            "Directed acyclic graph; cycle detection; tree structure; "
            "topological sort; monotheism as DAG root"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "DAG: directed graph G=(V,E) with no directed cycles",
            "Tawhid = unique source node (Allah) in DAG",
            "Shirk = directed cycle C; breaks topological sort",
            "Tree: |E| = |V| - 1; minimal connected acyclic graph",
            "Cycle detection: DFS white-grey-black colouring",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "DAG has no cycles: topo-sort succeeds iff G is DAG",
            "shirk introduces cycle C: G + C is no longer a DAG",
            "tree structure = tawhid: |E| = |V| - 1",
            "cycle number: c = |E| - |V| + connected_components",
            "tawhid_score = 1 / (1 + n_cycles)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    @staticmethod
    def _has_cycle(edges: List[Tuple[int, int]], n_nodes: int) -> bool:
        """Detect directed cycle via DFS."""
        adj: Dict[int, List[int]] = {i: [] for i in range(n_nodes)}
        for u, v in edges:
            if 0 <= u < n_nodes and 0 <= v < n_nodes:
                adj[u].append(v)

        WHITE, GREY, BLACK = 0, 1, 2
        colour = [WHITE] * n_nodes

        def dfs(node: int) -> bool:
            colour[node] = GREY
            for nb in adj[node]:
                if colour[nb] == GREY:
                    return True
                if colour[nb] == WHITE and dfs(nb):
                    return True
            colour[node] = BLACK
            return False

        return any(colour[i] == WHITE and dfs(i) for i in range(n_nodes))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Analyse a directed graph for shirk (cycles).

        Parameters
        ----------
        inputs:
            n_nodes : int            — number of nodes V (default 4).
            edges   : List[List[int]]— directed edges as [u, v] pairs
                      (default tree: [(0,1),(0,2),(1,3)]).

        Returns
        -------
        dict with keys:
            n_nodes      : int.
            n_edges      : int.
            has_cycle    : bool — True if shirk pattern detected.
            is_tree      : bool — |E| = |V|-1 and no cycle.
            tawhid_score : float — 1/(1+cycle_count).
            is_dag       : bool.
        """
        n_nodes: int = max(1, int(inputs.get("n_nodes", 4)))
        raw_edges = inputs.get("edges", [[0, 1], [0, 2], [1, 3]])
        edges: List[Tuple[int, int]] = [
            (int(e[0]), int(e[1])) for e in raw_edges
        ]

        cycle_found = self._has_cycle(edges, n_nodes)
        is_dag = not cycle_found
        is_tree = (not cycle_found) and (len(edges) == n_nodes - 1)

        # Count independent cycles: c = |E| - |V| + 1 (for connected graph)
        n_cycles = max(0, len(edges) - n_nodes + 1) if cycle_found else 0
        tawhid_score = 1.0 / (1.0 + n_cycles)

        return {
            "n_nodes": n_nodes,
            "n_edges": len(edges),
            "has_cycle": cycle_found,
            "is_tree": is_tree,
            "tawhid_score": tawhid_score,
            "is_dag": is_dag,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        tree_r = self.compute({"n_nodes": 4, "edges": [[0, 1], [0, 2], [1, 3]]})
        checks.append({
            "name": "tree_no_cycle",
            "passed": tree_r["is_tree"] is True,
            "detail": "Tree is a valid tawhid DAG",
        })

        cycle_r = self.compute({
            "n_nodes": 3, "edges": [[0, 1], [1, 2], [2, 0]]
        })
        checks.append({
            "name": "cycle_detected",
            "passed": cycle_r["has_cycle"] is True,
            "detail": "Cyclic graph detected as shirk",
        })
        checks.append({
            "name": "tawhid_score_full_for_tree",
            "passed": abs(tree_r["tawhid_score"] - 1.0) < 1e-9,
            "detail": "Tawhid score is 1 for acyclic graph",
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

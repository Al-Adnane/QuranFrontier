#!/usr/bin/env python3
"""AlMuqaddimPrecursorOrdering: Al-Muqaddim as causal precedence partial order.

Al-Muqaddim (المقدم, The Expediter/One Who Brings Forward) is modelled as a
partial order relation a < b (a precedes b) on events. The Hasse diagram of
destiny represents the causal structure of divinely ordained events. Al-Muqaddim
expedites — moves events forward in the causal order.
"""
from typing import Any, Dict, List, Optional, Tuple
import math


class AlMuqaddimPrecursorOrdering:
    """Causal precedence model grounded in Al-Muqaddim (The Expediter).

    Islamic source: Quran Qaf:28 and Al-Hijr:5 — no nation advances its appointed
    time. Al-Muqaddim is formalised as a partial order (precedence relation) on
    events, satisfying transitivity and antisymmetry.
    """

    model_id = "QSM-604"
    islamic_source = "Quran Qaf:28; Al-Hijr:5 (Al-Muqaddim — expediter, causal precedence)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Muqaddim Precursor Ordering"
        self.framework = "Partial order, causal precedence, Hasse diagram, transitivity"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Partial order: (P, <=) satisfying reflexivity, antisymmetry, transitivity",
            "Precedence: a < b (a strictly precedes b in causal chain)",
            "Hasse diagram: directed acyclic graph representing the partial order",
            "Topological sort: linear extension consistent with causal order",
            "Al-Muqaddim: expedites events — moves them earlier in the order",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "a <= b AND b <= a => a = b  (antisymmetry)",
            "a <= b AND b <= c => a <= c  (transitivity)",
            "a <= a  (reflexivity)",
            "transitive_closure: a <* b if exists path a -> ... -> b",
            "rank(a) = max length of chain ending at a",
        ]

    def _topological_sort(self, nodes: List[int], edges: List[Tuple[int, int]]) -> List[int]:
        """Kahn's algorithm for topological sort."""
        from collections import defaultdict, deque
        in_degree = defaultdict(int)
        adj = defaultdict(list)
        for n in nodes:
            in_degree[n]  # ensure key exists
        for a, b in edges:
            adj[a].append(b)
            in_degree[b] += 1
        queue = deque([n for n in nodes if in_degree[n] == 0])
        order = []
        while queue:
            n = queue.popleft()
            order.append(n)
            for m in adj[n]:
                in_degree[m] -= 1
                if in_degree[m] == 0:
                    queue.append(m)
        return order

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Check partial order properties and compute topological sort.

        Parameters
        ----------
        inputs:
            nodes : List[int] — event nodes (default [0, 1, 2, 3]).
            edges : List[[int,int]] — precedence edges a < b (default [[0,1],[1,2],[0,3]]).

        Returns
        -------
        dict with keys:
            topological_order : linear extension of the partial order.
            n_nodes           : number of events.
            n_edges           : number of precedence relations.
            is_acyclic        : bool, True if no cycles (valid partial order).
            max_chain_length  : length of longest chain.
        """
        nodes = list(inputs.get("nodes", [0, 1, 2, 3]))
        raw_edges = inputs.get("edges", [[0, 1], [1, 2], [0, 3]])
        edges = [(int(e[0]), int(e[1])) for e in raw_edges]

        topo = self._topological_sort(nodes, edges)
        is_acyclic = len(topo) == len(nodes)

        # Compute longest chain via dynamic programming
        rank = {n: 0 for n in nodes}
        for a, b in edges:
            if rank[a] + 1 > rank[b]:
                rank[b] = rank[a] + 1
        # Multiple passes for transitivity
        for _ in range(len(nodes)):
            for a, b in edges:
                if rank[a] + 1 > rank[b]:
                    rank[b] = rank[a] + 1
        max_chain_length = max(rank.values()) + 1 if rank else 1

        return {
            "topological_order": topo,
            "n_nodes": len(nodes),
            "n_edges": len(edges),
            "is_acyclic": is_acyclic,
            "max_chain_length": max_chain_length,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"nodes": [0, 1, 2, 3], "edges": [[0, 1], [1, 2], [0, 3]]})
        checks.append({
            "name": "acyclic_dag",
            "passed": r["is_acyclic"] is True,
            "detail": "Default DAG is acyclic (valid partial order)",
        })

        checks.append({
            "name": "all_nodes_in_order",
            "passed": len(r["topological_order"]) == r["n_nodes"],
            "detail": "Topological sort includes all nodes",
        })

        checks.append({
            "name": "precedence_respected",
            "passed": r["topological_order"].index(0) < r["topological_order"].index(1),
            "detail": "Node 0 precedes node 1 in topological order",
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

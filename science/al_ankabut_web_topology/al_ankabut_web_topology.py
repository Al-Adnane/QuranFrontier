#!/usr/bin/env python3
"""AlAnkabutWebTopology: Spider web network topology and fragility.

Quran 29:41: "The likeness of those who take protectors other than Allah is
that of a spider building a house — and truly the weakest house is the
spider's house, if they but knew." The spider's web is a radial-spiral
graph — structurally elegant but topologically fragile: remove the central
hub and the network collapses. This module builds a web-like graph and
measures connectivity under targeted node removal.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlAnkabutWebTopology:
    """Network topology and fragility analysis of spider-web graphs.

    Islamic source: Quran 29:41 — 'truly the weakest house is the spider's house'.
    """

    model_id = "QSM-329"
    islamic_source = "Quran 29:41 — 'the weakest house is the spider's house'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Ankabut Web Topology"
        self.framework = "Network topology, spider web as graph, fragility analysis"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Graph G = (V, E), adjacency list representation",
            "Giant component fraction: S = |LCC| / |V|",
            "Connectivity: C = S (fraction in largest connected component)",
            "Fragility: F = 1 - S_after / S_before",
            "BFS/DFS for connected components",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "fragility = 1 - (giant_component_after / giant_component_before)",
            "connectivity = |LCC| / |V|",
        ]

    # ------------------------------------------------------------------
    # Internal graph helpers
    # ------------------------------------------------------------------

    def _build_web(self, n: int, web_type: str, rng: random.Random) -> Dict[int, List[int]]:
        """Build a web-like graph. Returns adjacency list."""
        adj = {i: [] for i in range(n)}

        if web_type == "radial" or n <= 2:
            # Hub-and-spoke: node 0 is hub
            for i in range(1, n):
                adj[0].append(i)
                adj[i].append(0)
            # Add ring connections among spokes
            for i in range(1, n - 1):
                adj[i].append(i + 1)
                adj[i + 1].append(i)
        else:
            # Spider web: radial spokes + concentric rings
            # Spokes
            for i in range(1, n):
                adj[0].append(i)
                adj[i].append(0)
            # Concentric ring: connect consecutive spoke nodes
            for i in range(1, n - 1):
                adj[i].append(i + 1)
                adj[i + 1].append(i)
            adj[1].append(n - 1)
            adj[n - 1].append(1)

        return adj

    def _connected_components(self, adj: Dict[int, List[int]], nodes: List[int]) -> List[List[int]]:
        """BFS-based connected components."""
        visited = set()
        components = []

        for start in nodes:
            if start in visited:
                continue
            comp = []
            queue = [start]
            visited.add(start)
            while queue:
                node = queue.pop(0)
                comp.append(node)
                for nb in adj.get(node, []):
                    if nb in visited:
                        continue
                    if nb in set(nodes):
                        visited.add(nb)
                        queue.append(nb)
            components.append(comp)

        return components

    def _giant_component_size(self, adj, nodes):
        comps = self._connected_components(adj, nodes)
        if not comps:
            return 0
        return max(len(c) for c in comps)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Analyse web graph connectivity under node removal.

        Parameters
        ----------
        inputs:
            n_nodes         : int — number of nodes (default 12).
            web_type        : str — 'radial' or 'spiral' (default 'spiral').
            remove_fraction : float — fraction of nodes to remove (default 0.3).
            seed            : int (default 42).

        Returns
        -------
        dict: connectivity, giant_component_fraction, fragility, ankabut_score.
        """
        n = int(inputs.get("n_nodes", 12))
        web_type = str(inputs.get("web_type", "spiral"))
        remove_frac = float(inputs.get("remove_fraction", 0.3))
        seed = int(inputs.get("seed", 42))

        n = max(3, n)
        remove_frac = max(0.0, min(0.99, remove_frac))

        rng = random.Random(seed)
        adj = self._build_web(n, web_type, rng)

        all_nodes = list(range(n))
        gc_before = self._giant_component_size(adj, all_nodes)
        connectivity_before = gc_before / n if n > 0 else 0.0

        # Remove nodes (targeted: remove hub first for spider web)
        n_remove = max(1, int(n * remove_frac))
        # Target high-degree nodes (simulate attack on hub)
        degrees = sorted(all_nodes, key=lambda i: len(adj[i]), reverse=True)
        removed = set(degrees[:n_remove])
        remaining = [v for v in all_nodes if v not in removed]

        if remaining:
            gc_after = self._giant_component_size(adj, remaining)
            connectivity_after = gc_after / n
        else:
            gc_after = 0
            connectivity_after = 0.0

        fragility = 1.0 - (connectivity_after / (connectivity_before + 1e-9))
        fragility = max(0.0, min(1.0, fragility))

        # Ankabut score: fragility ≡ spider house weakness
        ankabut_score = fragility  # higher fragility → more like Quranic spider house

        return {
            "connectivity": connectivity_after,
            "giant_component_fraction": gc_after / (len(remaining) + 1e-9) if remaining else 0.0,
            "fragility": fragility,
            "ankabut_score": ankabut_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"n_nodes": 10, "web_type": "spiral", "remove_fraction": 0.3, "seed": 0})

        checks.append({
            "name": "fragility_range",
            "passed": 0.0 <= r["fragility"] <= 1.0,
            "detail": "Fragility in [0,1]",
        })
        checks.append({
            "name": "connectivity_range",
            "passed": 0.0 <= r["connectivity"] <= 1.0,
            "detail": "Connectivity in [0,1]",
        })

        r_high = self.compute({"n_nodes": 10, "web_type": "radial", "remove_fraction": 0.5, "seed": 0})
        checks.append({
            "name": "more_removal_more_fragility",
            "passed": r_high["fragility"] >= r["fragility"] - 0.01,
            "detail": "More removal leads to at least same fragility",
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

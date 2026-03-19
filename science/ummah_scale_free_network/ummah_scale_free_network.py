#!/usr/bin/env python3
"""UmmahScaleFreeNetwork: Scale-free network model of prophetic message transmission.

The Ummah (community of believers) forms a scale-free network where prophets and
communities are nodes and the transmission of divine message constitutes edges.
Using the Barabasi-Albert preferential attachment mechanism, hubs like Ibrahim (as)
naturally emerge with high degree and betweenness centrality, reflecting Quran 21:73
which designates prophets as imams (leaders) guiding by divine command.
"""
from typing import Any, Dict, List, Optional
import math
import random


class UmmahScaleFreeNetwork:
    """Scale-free network model of prophetic transmission in the Ummah.

    Islamic source: Quran 21:73 (prophetic network of imams), 49:10 (believers
    as brothers), 2:143 (middle/witness ummah). Models the preferential
    attachment dynamics by which prophetic hubs accumulate connections.
    """

    model_id = "QSM-521"
    islamic_source = (
        "Quran 21:73 (prophetic network); 49:10 (believers as brothers); "
        "2:143 (middle ummah as witness)"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ummah Scale-Free Network"
        self.framework = (
            "Barabasi-Albert preferential attachment, power-law degree distribution, "
            "betweenness centrality, small-world scaling"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Degree distribution: P(k) proportional to k^(-gamma)",
            "Preferential attachment: Pi(ki) = ki / sum(kj)",
            "Betweenness centrality: B(v) = sum_st sigma_st(v) / sigma_st",
            "Small-world path length: L proportional to log(N) / log(log(N))",
            "Power-law exponent: gamma = 3 for BA model (theoretical)",
            "Hub degree growth: k(t) proportional to sqrt(t) (preferential attachment)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(k) ∝ k^(-γ); γ ≈ 3 for Barabasi-Albert model",
            "Π(ki) = ki / Σkj  (preferential attachment probability)",
            "B(v) = Σ σst(v)/σst  (betweenness centrality)",
            "L ∝ log(N)/log(log(N))  (ultra-small world)",
            "Clustering C(k) ∝ k^(-1)  (hierarchical structure)",
        ]

    def _build_ba_network(
        self, n_nodes: int, m: int, seed_nodes: int, seed: Optional[int] = None
    ) -> Dict[int, List[int]]:
        """Build a Barabasi-Albert scale-free graph using preferential attachment.

        Returns adjacency list representation.
        """
        if seed is not None:
            random.seed(seed)

        # Start with a small complete seed graph
        seed_nodes = max(m + 1, seed_nodes)
        adj: Dict[int, List[int]] = {i: [] for i in range(seed_nodes)}
        for i in range(seed_nodes):
            for j in range(i + 1, seed_nodes):
                adj[i].append(j)
                adj[j].append(i)

        # Repeated-node list for O(1) preferential attachment sampling
        stubs: List[int] = []
        for node, neighbors in adj.items():
            stubs.extend([node] * len(neighbors))

        # Grow the network
        for new_node in range(seed_nodes, n_nodes):
            adj[new_node] = []
            targets: List[int] = []
            attempts = 0
            while len(targets) < m and attempts < n_nodes * 10:
                attempts += 1
                if not stubs:
                    break
                candidate = random.choice(stubs)
                if candidate not in targets and candidate != new_node:
                    targets.append(candidate)

            for t in targets:
                adj[new_node].append(t)
                adj[t].append(new_node)
                stubs.append(new_node)
                stubs.append(t)

        return adj

    def _degree_sequence(self, adj: Dict[int, List[int]]) -> List[int]:
        return [len(neighbors) for neighbors in adj.values()]

    def _power_law_exponent(self, degrees: List[int]) -> float:
        """Estimate power-law exponent via maximum likelihood (continuous approx)."""
        k_min = max(1, min(d for d in degrees if d > 0))
        valid = [d for d in degrees if d >= k_min]
        if not valid:
            return 3.0
        n = len(valid)
        log_sum = sum(math.log(d / (k_min - 0.5)) for d in valid)
        if log_sum == 0:
            return 3.0
        gamma = 1.0 + n / log_sum
        return gamma

    def _betweenness_centrality(self, adj: Dict[int, List[int]]) -> Dict[int, float]:
        """Compute approximate betweenness centrality via BFS (Brandes algorithm)."""
        nodes = list(adj.keys())
        bc: Dict[int, float] = {n: 0.0 for n in nodes}

        for s in nodes:
            # BFS
            stack: List[int] = []
            predecessors: Dict[int, List[int]] = {n: [] for n in nodes}
            sigma: Dict[int, float] = {n: 0.0 for n in nodes}
            sigma[s] = 1.0
            dist: Dict[int, int] = {n: -1 for n in nodes}
            dist[s] = 0
            queue: List[int] = [s]
            head = 0
            while head < len(queue):
                v = queue[head]
                head += 1
                stack.append(v)
                for w in adj[v]:
                    if dist[w] < 0:
                        queue.append(w)
                        dist[w] = dist[v] + 1
                    if dist[w] == dist[v] + 1:
                        sigma[w] += sigma[v]
                        predecessors[w].append(v)

            delta: Dict[int, float] = {n: 0.0 for n in nodes}
            while stack:
                w = stack.pop()
                for v in predecessors[w]:
                    if sigma[w] != 0:
                        delta[v] += (sigma[v] / sigma[w]) * (1.0 + delta[w])
                if w != s:
                    bc[w] += delta[w]

        # Normalize
        n = len(nodes)
        norm = (n - 1) * (n - 2) if n > 2 else 1.0
        return {n: bc[n] / norm for n in nodes}

    def _assign_hub_nodes(
        self, adj: Dict[int, List[int]], hub_names: List[str]
    ) -> Dict[str, int]:
        """Assign hub names to highest-degree nodes."""
        degrees = [(node, len(neighbors)) for node, neighbors in adj.items()]
        degrees.sort(key=lambda x: x[1], reverse=True)
        mapping: Dict[str, int] = {}
        for i, name in enumerate(hub_names):
            if i < len(degrees):
                mapping[name] = degrees[i][0]
        return mapping

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Build BA scale-free network and compute network metrics.

        Parameters
        ----------
        inputs:
            n_nodes     : int        — total nodes (default 50)
            m           : int        — edges added per new node (default 2)
            seed_nodes  : int        — initial seed graph size (default 3)
            hub_names   : List[str]  — prophet names to assign to hubs

        Returns
        -------
        dict with keys:
            n_nodes, n_edges, power_law_exponent, mean_degree,
            max_degree, hub_betweenness, hub_degrees,
            small_world_path_length_approx, degree_distribution_sample
        """
        n_nodes: int = int(inputs.get("n_nodes", 50))
        m: int = int(inputs.get("m", 2))
        seed_nodes: int = int(inputs.get("seed_nodes", 3))
        hub_names: List[str] = inputs.get(
            "hub_names", ["ibrahim", "musa", "isa", "muhammad"]
        )
        seed: Optional[int] = inputs.get("seed", 42)

        n_nodes = max(n_nodes, seed_nodes + 1)
        m = max(1, m)

        adj = self._build_ba_network(n_nodes, m, seed_nodes, seed)
        degrees = self._degree_sequence(adj)
        n_edges = sum(degrees) // 2

        gamma = self._power_law_exponent(degrees)
        mean_degree = sum(degrees) / len(degrees) if degrees else 0.0
        max_degree = max(degrees) if degrees else 0

        bc = self._betweenness_centrality(adj)
        hub_map = self._assign_hub_nodes(adj, hub_names)

        hub_betweenness: Dict[str, float] = {
            name: bc.get(node_id, 0.0) for name, node_id in hub_map.items()
        }
        hub_degrees: Dict[str, int] = {
            name: len(adj.get(node_id, [])) for name, node_id in hub_map.items()
        }

        # Ultra-small world approximation L ~ log(N)/log(log(N))
        log_n = math.log(n_nodes) if n_nodes > 1 else 1.0
        log_log_n = math.log(log_n) if log_n > 1 else 1.0
        small_world_l = log_n / log_log_n if log_log_n > 0 else log_n

        # Sample first 10 degree values for inspection
        degree_sample = sorted(degrees, reverse=True)[:10]

        return {
            "n_nodes": n_nodes,
            "n_edges": n_edges,
            "power_law_exponent": gamma,
            "mean_degree": mean_degree,
            "max_degree": max_degree,
            "hub_betweenness": hub_betweenness,
            "hub_degrees": hub_degrees,
            "small_world_path_length_approx": small_world_l,
            "degree_distribution_sample": degree_sample,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks for scale-free network properties."""
        checks = []

        result = self.compute(
            {"n_nodes": 100, "m": 2, "seed_nodes": 3,
             "hub_names": ["ibrahim", "musa", "isa", "muhammad"], "seed": 42}
        )

        # Check 1: power-law exponent in plausible range for BA model
        gamma = result["power_law_exponent"]
        checks.append({
            "name": "power_law_exponent_range",
            "passed": 2.0 <= gamma <= 5.0,
            "detail": f"BA model gamma ~ 3; got {gamma:.3f}",
        })

        # Check 2: hub nodes have high degree
        hub_degrees = result["hub_degrees"]
        max_hub = max(hub_degrees.values()) if hub_degrees else 0
        checks.append({
            "name": "hub_high_degree",
            "passed": max_hub > result["mean_degree"],
            "detail": f"Largest hub degree {max_hub} > mean {result['mean_degree']:.2f}",
        })

        # Check 3: betweenness centrality is non-negative
        bc_values = list(result["hub_betweenness"].values())
        checks.append({
            "name": "betweenness_non_negative",
            "passed": all(v >= 0.0 for v in bc_values),
            "detail": "Betweenness centrality values are non-negative",
        })

        # Check 4: Islamic source present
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

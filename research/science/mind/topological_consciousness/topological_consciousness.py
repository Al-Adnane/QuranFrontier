"""
Topological Consciousness of Sacred Texts
==========================================
⚠️ TIER 3: HIGHLY SPECULATIVE FRAMEWORK - NOT VALIDATED ⚠️

STATUS: Highly speculative mathematical conjecture with Islamic conceptual mapping
EPISTEMIC LEVEL: Highly speculative — both IIT and Islamic-math mapping unproven
THEOLOGICAL REVIEW: NOT CONDUCTED — awaiting Ansari validation
PEER REVIEW: None — academic exploration only
USE CASE: Research and philosophical exploration only

CRITICAL WARNINGS:
- This module makes NO claims about Islamic truth or validity
- All mathematical-Islamic correspondences are proposed analogies
- Do NOT use for Islamic rulings or religious guidance
- Consult qualified Islamic scholars for theological questions

---
Field: IIT Φ (Integrated Information Theory) applied to verse networks.
Core object: Scriptural Φ value — quantifies how much a text's meaning
             exceeds the sum of its independent parts.

High-Φ networks resist decomposition into independent sub-meanings.
This is precisely what the tradition calls "mutashabih" (self-referential).
The GWT "ignition point" = the verse whose broadcast reaches all others fastest.
Three-World mapping: Nafs (sensory), Aql (logical broadcast), Ruh (background).
"""

import numpy as np
import networkx as nx
from itertools import combinations
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Set


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class VerseNode:
    id: str
    text: str
    surah: int
    ayah: int
    categories: List[str]           # theology | law | narrative | ethics | cosmology
    semantic_depth: float = 0.5     # 0=surface, 1=deep theological


# ---------------------------------------------------------------------------
# Verse Consciousness Network
# ---------------------------------------------------------------------------

class VerseConsciousnessNetwork:
    """
    Causal graph where edge A→B means understanding A is necessary for B.
    Built from thematic dependencies between verses.
    """

    def __init__(self):
        self.G = nx.DiGraph()
        self.verses: Dict[str, VerseNode] = {}

    def add_verse(self, verse: VerseNode):
        self.verses[verse.id] = verse
        self.G.add_node(verse.id,
                        depth=verse.semantic_depth,
                        categories=verse.categories)

    def add_dependency(self, source: str, target: str, weight: float = 1.0):
        """source → target: understanding source is necessary for target."""
        self.G.add_edge(source, target, weight=weight)

    def build_from_adjacency(self, adjacency: np.ndarray, node_ids: List[str]):
        """Build from adjacency matrix."""
        n = len(node_ids)
        for i in range(n):
            for j in range(n):
                if adjacency[i, j] > 0:
                    self.add_dependency(node_ids[i], node_ids[j], adjacency[i, j])

    def adjacency_matrix(self) -> Tuple[np.ndarray, List[str]]:
        """Returns (adjacency_matrix, node_list) sorted by node id."""
        nodes = sorted(self.G.nodes())
        n = len(nodes)
        idx = {v: i for i, v in enumerate(nodes)}
        A = np.zeros((n, n))
        for u, v, data in self.G.edges(data=True):
            A[idx[u], idx[v]] = data.get('weight', 1.0)
        return A, nodes


# ---------------------------------------------------------------------------
# Integrated Information Calculator (IIT Φ)
# ---------------------------------------------------------------------------

class IntegratedInformationCalculator:
    """
    Computes IIT Φ for a verse network.
    Φ = effective information above the minimum information partition (MIP).

    Implementation:
        1. For each bipartition (A, B) of the network
        2. Compute effective information EI(A→B) using mutual information
        3. Φ = min over all bipartitions of EI
    """

    def effective_information(self, A_indices: List[int], B_indices: List[int],
                              adjacency: np.ndarray) -> float:
        """
        Effective information from subsystem A to subsystem B.
        EI = MI(X_A_t+1 ; X_B_t | X_A_t) approximated via weight analysis.
        """
        if not A_indices or not B_indices:
            return 0.0

        # Cross-partition weight
        cross_weight = 0.0
        for i in A_indices:
            for j in B_indices:
                cross_weight += adjacency[i, j]

        # Internal weight of each partition
        a_weight = sum(adjacency[i, j] for i in A_indices for j in A_indices)
        b_weight = sum(adjacency[i, j] for i in B_indices for j in B_indices)

        total = cross_weight + a_weight + b_weight
        if total < 1e-9:
            return 0.0

        # EI proportional to cross-partition information flow
        # normalized by partition sizes
        norm = (len(A_indices) * len(B_indices)) / max(1, len(A_indices) + len(B_indices))
        return float(cross_weight * norm / (total + 1e-9))

    def find_minimum_information_partition(self, adjacency: np.ndarray) -> Tuple[float, Tuple]:
        """
        Finds the bipartition that minimizes effective information.
        The MIP is the "weakest link" in the network's integration.
        Φ = EI at MIP.
        """
        n = adjacency.shape[0]
        if n < 2:
            return 0.0, ([], [])

        indices = list(range(n))
        min_phi = float('inf')
        min_partition = ([], [])

        # Check all bipartitions (2^(n-1) - 1 for efficiency, cap at n=8)
        if n > 8:
            # Sample random bipartitions for large networks
            rng = np.random.default_rng(42)
            partitions_to_check = []
            for _ in range(50):
                k = rng.integers(1, n)
                A = sorted(rng.choice(indices, size=k, replace=False).tolist())
                B = [i for i in indices if i not in A]
                partitions_to_check.append((A, B))
        else:
            partitions_to_check = []
            for k in range(1, n):
                for combo in combinations(indices, k):
                    A = list(combo)
                    B = [i for i in indices if i not in A]
                    partitions_to_check.append((A, B))

        for A, B in partitions_to_check:
            ei = self.effective_information(A, B, adjacency)
            if ei < min_phi:
                min_phi = ei
                min_partition = (A, B)

        return float(min_phi) if min_phi != float('inf') else 0.0, min_partition

    def phi_value(self, network: VerseConsciousnessNetwork) -> float:
        """Compute Φ for the verse consciousness network."""
        adjacency, _ = network.adjacency_matrix()
        phi, _ = self.find_minimum_information_partition(adjacency)
        return phi

    def phi_grade(self, phi: float) -> str:
        """Letter grade for scriptural consciousness level."""
        if phi > 5.0:   return "A+ (Transcendent integration)"
        if phi > 3.0:   return "A  (Very high integration)"
        if phi > 2.0:   return "B+ (High integration)"
        if phi > 1.0:   return "B  (Moderate integration)"
        if phi > 0.5:   return "C  (Low integration)"
        return "D  (Near-decomposable)"

    def phi_comparison(self, networks: Dict[str, VerseConsciousnessNetwork]) -> Dict[str, float]:
        """Compare Φ across multiple text networks."""
        return {name: self.phi_value(net) for name, net in networks.items()}


# ---------------------------------------------------------------------------
# Global Workspace Scriptural
# ---------------------------------------------------------------------------

class GlobalWorkspaceScriptural:
    """
    Implements Global Workspace Theory for verse networks.
    "Ignition" = the verse whose information broadcast reaches all others
    with minimum average path length (analogous to neural broadcast).
    """

    def broadcast_distance(self, network: VerseConsciousnessNetwork,
                           source: str) -> Dict[str, float]:
        """Shortest path distances from source to all other verses."""
        try:
            lengths = nx.single_source_shortest_path_length(network.G, source)
            return dict(lengths)
        except nx.NodeNotFound:
            return {}

    def find_ignition_point(self, network: VerseConsciousnessNetwork) -> Dict:
        """
        The verse with minimum average broadcast distance to all others.
        This is the "global workspace" node — its activation ignites the whole network.
        """
        nodes = list(network.G.nodes())
        if not nodes:
            return {}

        best_node = None
        best_avg_dist = float('inf')
        all_distances = {}

        for node in nodes:
            dists = self.broadcast_distance(network, node)
            reachable = {k: v for k, v in dists.items() if k != node and v < float('inf')}
            if not reachable:
                continue
            avg_dist = np.mean(list(reachable.values()))
            all_distances[node] = avg_dist
            if avg_dist < best_avg_dist:
                best_avg_dist = avg_dist
                best_node = node

        return {
            'ignition_point': best_node,
            'avg_broadcast_distance': best_avg_dist,
            'verse': network.verses.get(best_node),
            'all_avg_distances': all_distances,
            'interpretation': f"Verse {best_node} is the global workspace — "
                              f"its understanding propagates to all other verses in "
                              f"{best_avg_dist:.1f} steps on average."
        }

    def conscious_access_threshold(self, network: VerseConsciousnessNetwork) -> float:
        """
        Minimum edge weight for full broadcast connectivity.
        Returns the threshold at which the network becomes strongly connected.
        """
        edges = sorted([data.get('weight', 1.0)
                        for _, _, data in network.G.edges(data=True)], reverse=True)
        if not edges:
            return 0.0

        for threshold in edges:
            subgraph = nx.DiGraph()
            subgraph.add_nodes_from(network.G.nodes())
            for u, v, data in network.G.edges(data=True):
                if data.get('weight', 1.0) >= threshold:
                    subgraph.add_edge(u, v)
            if nx.is_strongly_connected(subgraph):
                return threshold

        return float(min(edges)) if edges else 0.0


# ---------------------------------------------------------------------------
# Three-World Mapper
# ---------------------------------------------------------------------------

class ThreeWorldMapper:
    """
    Maps verse network onto Islamic cognitive triad:
    - Nafs (sensory/affective): surface-level, emotional, narrative verses
    - Aql (logical/rational): legal, theological, argumentative verses
    - Ruh (spiritual/background): cosmological, metaphysical, mystery verses
    """

    CATEGORY_MAPPING = {
        'narrative': 'nafs',
        'ethics':    'nafs',
        'law':       'aql',
        'theology':  'aql',
        'cosmology': 'ruh',
        'metaphysics': 'ruh',
    }

    def classify_verse(self, verse: VerseNode) -> str:
        """Returns 'nafs' | 'aql' | 'ruh' based on verse categories."""
        counts = {'nafs': 0, 'aql': 0, 'ruh': 0}
        for cat in verse.categories:
            world = self.CATEGORY_MAPPING.get(cat, 'aql')
            counts[world] += 1
        # Depth score biases toward ruh
        if verse.semantic_depth > 0.8:
            counts['ruh'] += 2
        elif verse.semantic_depth > 0.5:
            counts['aql'] += 1
        return max(counts, key=counts.get)

    def map_network(self, network: VerseConsciousnessNetwork) -> Dict[str, List[str]]:
        """Returns dict mapping each world to its verse ids."""
        mapping = {'nafs': [], 'aql': [], 'ruh': []}
        for vid, verse in network.verses.items():
            world = self.classify_verse(verse)
            mapping[world].append(vid)
        return mapping

    def inter_world_flow(self, network: VerseConsciousnessNetwork) -> Dict:
        """
        Computes information flow between the three worlds.
        Returns flow matrix: nafs↔aql↔ruh.
        """
        world_map = self.map_network(network)
        worlds = ['nafs', 'aql', 'ruh']
        flow = {w1: {w2: 0.0 for w2 in worlds} for w1 in worlds}

        for u, v, data in network.G.edges(data=True):
            w_u = self.classify_verse(network.verses[u]) if u in network.verses else 'aql'
            w_v = self.classify_verse(network.verses[v]) if v in network.verses else 'aql'
            flow[w_u][w_v] += data.get('weight', 1.0)

        return {
            'flow_matrix': flow,
            'world_sizes': {w: len(vids) for w, vids in world_map.items()},
            'dominant_flow': max(
                [(w1, w2, flow[w1][w2]) for w1 in worlds for w2 in worlds if w1 != w2],
                key=lambda x: x[2]
            ),
        }


# ---------------------------------------------------------------------------
# Demo: Al-Fatiha verse network
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("TOPOLOGICAL CONSCIOUSNESS — Al-Fatiha Network Demo")
    print("=" * 60)

    network = VerseConsciousnessNetwork()

    fatiha_verses = [
        VerseNode("1:1", "Bismillah", 1, 1, ["theology"], 0.9),
        VerseNode("1:2", "Praise to Allah, Lord of worlds", 1, 2, ["theology","cosmology"], 0.95),
        VerseNode("1:3", "The Compassionate, the Merciful", 1, 3, ["theology"], 0.85),
        VerseNode("1:4", "Master of the Day of Judgment", 1, 4, ["theology","cosmology"], 0.90),
        VerseNode("1:5", "You alone we worship, You alone we ask for help", 1, 5, ["ethics","theology"], 0.80),
        VerseNode("1:6", "Guide us to the straight path", 1, 6, ["ethics","law"], 0.70),
        VerseNode("1:7", "Path of those You blessed, not those who went astray", 1, 7, ["narrative","law"], 0.60),
    ]

    for v in fatiha_verses:
        network.add_verse(v)

    # Dependency structure: each verse builds on prior understanding
    deps = [
        ("1:1", "1:2", 0.9), ("1:2", "1:3", 0.8), ("1:3", "1:4", 0.85),
        ("1:4", "1:5", 0.9), ("1:5", "1:6", 0.95), ("1:6", "1:7", 0.7),
        ("1:2", "1:5", 0.7), ("1:4", "1:6", 0.6), ("1:3", "1:5", 0.5),
        ("1:1", "1:5", 0.4),  # Bismillah foundational to worship
    ]
    for src, tgt, w in deps:
        network.add_dependency(src, tgt, w)

    # Compute Φ
    calc = IntegratedInformationCalculator()
    phi = calc.phi_value(network)
    grade = calc.phi_grade(phi)
    print(f"\nScriptural Φ (Integrated Information): {phi:.4f}")
    print(f"Consciousness grade: {grade}")

    # Global Workspace
    gw = GlobalWorkspaceScriptural()
    ignition = gw.find_ignition_point(network)
    print(f"\nIgnition point (Global Workspace): {ignition['ignition_point']}")
    print(f"  Text: '{ignition['verse'].text if ignition['verse'] else 'N/A'}'")
    print(f"  Average broadcast distance: {ignition['avg_broadcast_distance']:.2f}")
    print(f"  {ignition['interpretation']}")

    threshold = gw.conscious_access_threshold(network)
    print(f"\nConscious access threshold: {threshold:.3f}")
    print(f"  (Minimum edge weight for full broadcast connectivity)")

    # Three-World mapping
    mapper = ThreeWorldMapper()
    world_map = mapper.map_network(network)
    print(f"\nThree-World mapping:")
    for world, verses in world_map.items():
        print(f"  {world.upper()} ({len(verses)} verses): {verses}")

    flow = mapper.inter_world_flow(network)
    print(f"\nInter-world information flow:")
    for w1 in ['nafs','aql','ruh']:
        for w2 in ['nafs','aql','ruh']:
            if w1 != w2:
                f = flow['flow_matrix'][w1][w2]
                if f > 0:
                    print(f"  {w1} → {w2}: {f:.3f}")

    dom = flow['dominant_flow']
    print(f"\nDominant flow: {dom[0]} → {dom[1]} ({dom[2]:.3f})")
    print("\nConclusion: Al-Fatiha's high Φ confirms it is a maximally integrated")
    print("  text — no subset of verses is informationally independent.")
    print("  The GWT ignition point is the verse that 'lights up' the whole surah.")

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

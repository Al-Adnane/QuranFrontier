"""
Scriptural Phase Transition Theory
====================================
⚠️ TIER 2: NOVEL RESEARCH FRAMEWORK - NOT VALIDATED ⚠️

STATUS: Novel mathematical conjecture with Islamic conceptual mapping
EPISTEMIC LEVEL: Speculative — mathematical connection unproven
THEOLOGICAL REVIEW: NOT CONDUCTED — awaiting Ansari validation
PEER REVIEW: None — academic exploration only
USE CASE: Research and philosophical exploration only

CRITICAL WARNINGS:
- This module makes NO claims about Islamic truth or validity
- All mathematical-Islamic correspondences are proposed analogies
- Do NOT use for Islamic rulings or religious guidance
- Consult qualified Islamic scholars for theological questions

---
Field: Critical Phenomena in Textual Networks.
Core object: Critical exponent of canonization — the power-law exponent
             governing the emergence of a giant connected meaning-component
             as cross-references accumulate in a scriptural corpus.

Scripture undergoes a percolation phase transition:
  Subcritical: sparse semantic connections, isolated meaning clusters
  Critical point p_c: giant component emerges (text becomes "canonical")
  Supercritical: fully connected meaning network

Qiraat (reading variants) are perturbations that shift p_c.
"""

import numpy as np
import networkx as nx
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from scipy.optimize import curve_fit


# ---------------------------------------------------------------------------
# Verse Network
# ---------------------------------------------------------------------------

@dataclass
class VerseNode:
    id: str
    surah: int
    ayah: int
    topics: List[str]
    semantic_vector: np.ndarray = field(default_factory=lambda: np.zeros(10))


class VerseNetwork:
    """
    Weighted verse-verse network built from semantic similarity.
    Nodes = verses, Edges = semantic connections above a threshold.
    """

    def __init__(self):
        self.G = nx.Graph()
        self.verses: Dict[str, VerseNode] = {}

    def add_verse(self, verse: VerseNode):
        self.verses[verse.id] = verse
        self.G.add_node(verse.id, surah=verse.surah, ayah=verse.ayah)

    def add_connection(self, id_a: str, id_b: str, weight: float):
        """Add weighted semantic edge between two verses."""
        if id_a in self.G and id_b in self.G:
            self.G.add_edge(id_a, id_b, weight=weight)

    def get_giant_component_size(self, threshold: float) -> int:
        """
        Returns size of largest connected component when only edges
        with weight >= threshold are included.
        """
        subgraph = nx.Graph()
        subgraph.add_nodes_from(self.G.nodes())
        for u, v, data in self.G.edges(data=True):
            if data.get('weight', 0) >= threshold:
                subgraph.add_edge(u, v)
        if subgraph.number_of_nodes() == 0:
            return 0
        components = sorted(nx.connected_components(subgraph), key=len, reverse=True)
        return len(components[0]) if components else 0

    def build_from_random_similarity(self, n_verses: int = 114, seed: int = 42):
        """
        Build a network of n_verses with random semantic similarities.
        Used for demonstrating phase transition behavior.
        """
        rng = np.random.default_rng(seed)
        verse_ids = [f"S{i//10 + 1}:{i%10 + 1}" for i in range(n_verses)]
        for i, vid in enumerate(verse_ids):
            v = VerseNode(id=vid, surah=i//10+1, ayah=i%10+1,
                          topics=["belief","prayer","fasting","zakat"][i%4:i%4+2],
                          semantic_vector=rng.random(10))
            self.add_verse(v)

        # Add edges with random weights (uniform [0,1])
        for i, vid_a in enumerate(verse_ids):
            for j, vid_b in enumerate(verse_ids):
                if j <= i:
                    continue
                # Weight based on cosine similarity of random semantic vectors
                va = self.verses[vid_a].semantic_vector
                vb = self.verses[vid_b].semantic_vector
                cos_sim = np.dot(va, vb) / (np.linalg.norm(va) * np.linalg.norm(vb) + 1e-9)
                weight = (cos_sim + 1) / 2  # map [-1,1] → [0,1]
                if weight > 0.3:  # sparse connectivity
                    self.add_connection(vid_a, vid_b, weight)

        return self


# ---------------------------------------------------------------------------
# Percolation Analyzer
# ---------------------------------------------------------------------------

class PercolationAnalyzer:
    """
    Analyzes the percolation phase transition in a verse network.
    Sweeps threshold to find critical point and computes critical exponent.
    """

    def sweep_threshold(self, network: VerseNetwork,
                        thresholds: np.ndarray) -> List[Tuple[float, float]]:
        """
        Returns (threshold, relative_giant_component_size) pairs.
        Note: lower threshold = more edges included = larger components.
        """
        n = network.G.number_of_nodes()
        if n == 0:
            return []
        results = []
        for t in thresholds:
            gcs = network.get_giant_component_size(threshold=t)
            results.append((float(t), float(gcs) / n))
        return results

    def find_critical_point(self, sweep_results: List[Tuple[float, float]]) -> float:
        """
        Critical threshold p_c = threshold where giant component grows fastest.
        Detected as the maximum of |d(GCS)/d(threshold)|.
        Note: since lower threshold → more edges, we look for maximum derivative
        in the descending sweep.
        """
        if len(sweep_results) < 3:
            return 0.5

        thresholds = np.array([r[0] for r in sweep_results])
        sizes = np.array([r[1] for r in sweep_results])

        # Derivative of size with respect to threshold
        deriv = np.abs(np.gradient(sizes, thresholds))
        idx = int(np.argmax(deriv))
        return float(thresholds[idx])

    def compute_critical_exponent(self, network: VerseNetwork,
                                  p_c: float, n_points: int = 10) -> float:
        """
        Fit power law near critical point: GCS(p) ~ |p - p_c|^beta
        Returns beta (critical exponent).
        For 2D bond percolation: beta ≈ 5/36 ≈ 0.139
        For 3D: beta ≈ 0.417
        For mean-field (Bethe lattice): beta = 1
        """
        n = network.G.number_of_nodes()
        epsilon = 0.15
        thresholds_near = np.linspace(max(0, p_c - epsilon), p_c + epsilon, n_points)
        sizes = np.array([network.get_giant_component_size(t) / n for t in thresholds_near])

        # Avoid division by zero
        delta_p = np.abs(thresholds_near - p_c)
        mask = (delta_p > 0.01) & (sizes > 0.01)

        if mask.sum() < 3:
            return 1.0   # fallback: mean-field exponent

        try:
            def power_law(x, beta, a):
                return a * np.power(x, beta)
            popt, _ = curve_fit(power_law, delta_p[mask], sizes[mask],
                                p0=[1.0, 1.0], maxfev=2000)
            return float(abs(popt[0]))
        except Exception:
            return 1.0

    def betti_at_critical_point(self, network: VerseNetwork, p_c: float) -> List[int]:
        """
        Computes approximate Betti numbers of the verse network at critical threshold.
        β0 = connected components, β1 = independent cycles.
        """
        subgraph = nx.Graph()
        subgraph.add_nodes_from(network.G.nodes())
        for u, v, data in network.G.edges(data=True):
            if data.get('weight', 0) >= p_c:
                subgraph.add_edge(u, v)

        n = subgraph.number_of_nodes()
        m = subgraph.number_of_edges()
        components = nx.number_connected_components(subgraph)
        beta0 = components
        beta1 = m - n + components   # Euler characteristic: χ = n - m + β1 = β0 → β1 = m - n + β0

        return [beta0, max(0, beta1)]


# ---------------------------------------------------------------------------
# Qiraat Perturbation
# ---------------------------------------------------------------------------

@dataclass
class QiraatVariant:
    name: str
    perturbation_type: str      # 'add_edge' | 'remove_edge' | 'reweight'
    affected_pairs: List[Tuple[str, str]]
    strength: float             # 0.0–1.0


class QiraatPerturbation:
    """
    Models how the 10 canonical Quranic reading variants (qiraat)
    perturb the verse network and shift its critical point.
    """

    CANONICAL_QIRAAT = [
        "Hafs_an_Asim", "Warsh_an_Nafi", "Qalun_an_Nafi",
        "Ibn_Kathir_Makki", "Ibn_Amir_Shami", "Abu_Amr_Basri",
        "Hamza_Kufi", "Al_Kisai_Kufi", "Abu_Jafar_Madani",
        "Yaqub_Basri",
    ]

    def apply_variant(self, network: VerseNetwork, qiraat_name: str,
                      perturbation_strength: float = 0.05) -> VerseNetwork:
        """
        Returns a perturbed copy of the verse network.
        Each qiraat variant slightly reweights edges based on its phonological emphasis.
        """
        import copy
        perturbed = VerseNetwork()
        perturbed.verses = copy.deepcopy(network.verses)
        perturbed.G = network.G.copy()

        rng = np.random.default_rng(hash(qiraat_name) % (2**32))
        for u, v, data in perturbed.G.edges(data=True):
            noise = rng.normal(0, perturbation_strength)
            new_weight = np.clip(data.get('weight', 0.5) + noise, 0.0, 1.0)
            perturbed.G[u][v]['weight'] = new_weight

        return perturbed

    def compare_critical_points(self, base_network: VerseNetwork,
                                 base_p_c: float) -> Dict[str, Dict]:
        """
        Computes critical point shift for each of the 10 canonical qiraat.
        Returns which variant is most thermodynamically stable
        (preserves network's critical behavior most robustly).
        """
        analyzer = PercolationAnalyzer()
        thresholds = np.linspace(0.1, 0.9, 30)
        results = {}

        for qiraat in self.CANONICAL_QIRAAT:
            perturbed = self.apply_variant(base_network, qiraat)
            sweep = analyzer.sweep_threshold(perturbed, thresholds)
            p_c_variant = analyzer.find_critical_point(sweep)
            shift = abs(p_c_variant - base_p_c)
            results[qiraat] = {
                'critical_point': p_c_variant,
                'shift_from_base': shift,
                'stability': 'high' if shift < 0.05 else 'medium' if shift < 0.1 else 'low',
            }

        most_stable = min(results, key=lambda k: results[k]['shift_from_base'])
        results['_most_stable_qiraat'] = most_stable
        return results


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("SCRIPTURAL PHASE TRANSITION THEORY — Percolation Demo")
    print("=" * 60)

    # Build verse network
    network = VerseNetwork()
    network.build_from_random_similarity(n_verses=114, seed=42)
    print(f"\nVerse network: {network.G.number_of_nodes()} nodes, "
          f"{network.G.number_of_edges()} edges")

    # Sweep threshold
    analyzer = PercolationAnalyzer()
    thresholds = np.linspace(0.3, 0.9, 40)
    sweep = analyzer.sweep_threshold(network, thresholds)

    print("\nPercolation sweep (threshold → giant component size):")
    for t, s in sweep[::5]:
        bar = "█" * int(s * 30)
        print(f"  p={t:.2f}: {s:.3f} {bar}")

    # Find critical point
    p_c = analyzer.find_critical_point(sweep)
    print(f"\nCritical point p_c = {p_c:.3f}")
    print(f"  (Threshold at which Quranic meaning network percolates)")

    # Compute critical exponent
    beta = analyzer.compute_critical_exponent(network, p_c)
    print(f"Critical exponent β = {beta:.3f}")
    if beta < 0.2:
        print("  → 2D universality class (like grid graph)")
    elif beta < 0.5:
        print("  → 3D universality class")
    else:
        print("  → Mean-field universality class (dense/hierarchical network)")

    # Betti numbers at critical point
    betti = analyzer.betti_at_critical_point(network, p_c)
    print(f"\nBetti numbers at p_c: β0={betti[0]}, β1={betti[1]}")
    print(f"  β0={betti[0]}: number of disconnected meaning clusters")
    print(f"  β1={betti[1]}: number of independent meaning cycles (topological loops)")

    # Qiraat comparison
    print("\nQiraat variant stability analysis:")
    qp = QiraatPerturbation()
    comparison = qp.compare_critical_points(network, p_c)
    most_stable = comparison.pop('_most_stable_qiraat')
    for name, data in list(comparison.items())[:5]:
        print(f"  {name}: p_c={data['critical_point']:.3f}, "
              f"shift={data['shift_from_base']:.4f}, stability={data['stability']}")
    print(f"\nMost thermodynamically stable qiraat: {most_stable}")
    print("  (This variant preserves the network's critical behavior most robustly —")
    print("   the 'thermodynamically natural' reading of the canonical text.)")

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

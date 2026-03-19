"""
Tropical Jurisprudence
=======================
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
Field: Tropical geometry applied to legal proof paths in Islamic jurisprudence.
Core object: Tropical legal semiring (ℝ∪{∞}, ⊕, ⊗) where:

    a ⊕ b = min(a, b)   [OR: take the easier proof path]
    a ⊗ b = a + b        [AND: concatenate proof steps]

Tropical polynomial = shortest proof path (min-plus optimization).
Tropical variety = set of rulings where two proof paths are equally valid.

Fiqh applications:
  - Tropical Farwa: the minimum-cost proof tree for a fatwa
  - Newton-Puiseux series: proof paths near singular points (contested rulings)
  - Tropical Grassmannian: the space of all valid qiyas (analogical) arguments
  - Amoeba of a ruling: projection of the proof variety onto real space

Central theorem: The tropical variety of a ruling equals the
  spine of the space of valid fatwa proof trees — the "skeleton"
  of legal argument space.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
import heapq


# Tropical arithmetic operators
def trop_add(a: float, b: float) -> float:
    """Tropical addition: a ⊕ b = min(a, b)."""
    return min(a, b)


def trop_mul(a: float, b: float) -> float:
    """Tropical multiplication: a ⊗ b = a + b."""
    return a + b


def trop_pow(a: float, n: int) -> float:
    """Tropical power: a^⊗n = n*a."""
    return n * a


INF = float("inf")


@dataclass
class LegalArgument:
    """A single step in a legal proof."""
    id: str
    source: str          # quran | sunnah | ijma | qiyas
    content: str         # description of the argument
    cost: float          # proof difficulty (tropical weight)
    certainty: float     # 0-1 certainty level


@dataclass
class FatwaProofTree:
    """A complete legal proof for a fatwa as a min-plus tree."""
    conclusion: str
    arguments: List[LegalArgument]
    tropical_weight: float   # total cost = Σ costs (tropical product)
    is_valid: bool


class TropicalLegalSemiring:
    """
    The tropical semiring (ℝ∪{∞}, min, +) applied to legal proof construction.
    """

    def matrix_mul(self, A: np.ndarray, B: np.ndarray) -> np.ndarray:
        """
        Tropical matrix multiplication: C[i,j] = min_k (A[i,k] + B[k,j])
        = all-pairs shortest paths via Bellman-Ford in proof space.
        """
        n, m = A.shape[0], A.shape[1]
        p = B.shape[1]
        C = np.full((n, p), INF)
        for i in range(n):
            for k in range(m):
                for j in range(p):
                    val = trop_mul(A[i,k], B[k,j])
                    C[i,j] = trop_add(C[i,j], val)
        return C

    def matrix_pow(self, A: np.ndarray, n: int) -> np.ndarray:
        """Tropical matrix power A^⊗n = A ⊗ A ⊗ ... n times."""
        result = A.copy()
        for _ in range(n - 1):
            result = self.matrix_mul(result, A)
        return result

    def tropical_polynomial(self, coeffs: List[float], x: float) -> float:
        """
        Tropical polynomial p(x) = min_i (a_i + i*x)
        = minimum over all monomial values.
        """
        return min(a + i * x for i, a in enumerate(coeffs))

    def newton_polygon(self, coeffs: List[float]) -> List[Tuple[int, float]]:
        """
        Newton polygon of a tropical polynomial.
        Vertices = breakpoints of the piecewise-linear function.
        Each breakpoint = a ruling where two proof paths have equal cost.
        """
        vertices = []
        n = len(coeffs)
        for i in range(n):
            if coeffs[i] < INF:
                vertices.append((i, coeffs[i]))

        if len(vertices) < 2:
            return vertices

        # Convex hull of vertices (lower convex hull)
        hull = [vertices[0]]
        for p in vertices[1:]:
            while len(hull) >= 2:
                # Check if last point is above the line from hull[-2] to p
                p1, p2, p3 = hull[-2], hull[-1], p
                cross = (p2[0]-p1[0])*(p3[1]-p1[1]) - (p2[1]-p1[1])*(p3[0]-p1[0])
                if cross >= 0:
                    hull.pop()
                else:
                    break
            hull.append(p)
        return hull


class FiqhProofGraph:
    """
    The legal proof graph G where:
    - Nodes = legal propositions (potential rulings, intermediary conclusions)
    - Edges = valid proof steps with tropical (difficulty) weights
    The shortest path in tropical sense = the simplest valid proof.
    """

    def __init__(self):
        self.nodes: List[str] = []
        self.edges: Dict[str, List[Tuple[str, float, str]]] = {}  # source → [(dest, cost, type)]
        self.node_idx: Dict[str, int] = {}

    def add_node(self, node_id: str):
        if node_id not in self.node_idx:
            self.node_idx[node_id] = len(self.nodes)
            self.nodes.append(node_id)
            self.edges[node_id] = []

    def add_edge(self, from_node: str, to_node: str, cost: float, proof_type: str = "qiyas"):
        self.add_node(from_node)
        self.add_node(to_node)
        self.edges[from_node].append((to_node, cost, proof_type))

    def shortest_proof_dijkstra(self, source: str, target: str) -> Tuple[float, List[str]]:
        """
        Find shortest (min-cost) proof path via Dijkstra = tropical shortest path.
        In tropical geometry: this is the tropical Farwa — minimal proof tree.
        """
        if source not in self.node_idx or target not in self.node_idx:
            return INF, []

        dist = {n: INF for n in self.nodes}
        prev = {n: None for n in self.nodes}
        dist[source] = 0.0
        pq = [(0.0, source)]

        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            if u == target:
                break
            for v, w, _ in self.edges.get(u, []):
                alt = dist[u] + w
                if alt < dist[v]:
                    dist[v] = alt
                    prev[v] = u
                    heapq.heappush(pq, (alt, v))

        # Reconstruct path
        path = []
        node = target
        while node is not None:
            path.append(node)
            node = prev[node]
        path.reverse()

        return dist[target], path

    def all_pairs_shortest_proof(self) -> np.ndarray:
        """
        Tropical distance matrix D[i,j] = min proof cost from i to j.
        = Tropical matrix power of the adjacency matrix.
        """
        n = len(self.nodes)
        A = np.full((n, n), INF)
        np.fill_diagonal(A, 0)

        for u, neighbors in self.edges.items():
            i = self.node_idx[u]
            for v, w, _ in neighbors:
                j = self.node_idx[v]
                A[i, j] = min(A[i, j], w)

        semiring = TropicalLegalSemiring()

        # Floyd-Warshall in tropical semiring
        D = A.copy()
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    D[i, j] = trop_add(D[i, j], trop_mul(D[i, k], D[k, j]))

        return D

    def tropical_variety(self, ruling_pair: Tuple[str, str]) -> Dict:
        """
        The tropical variety at a contested ruling = set of parameter values
        where two competing proof paths have equal tropical (minimum) weight.
        This is the 'fair disagreement locus' in proof space.
        """
        s1, s2 = ruling_pair
        D = self.all_pairs_shortest_proof()
        n = len(self.nodes)

        # Perturb edge weights and find when s1's path = s2's path
        variety_points = []
        for perturbation in np.linspace(-2, 2, 20):
            # Shift all qiyas edges by perturbation
            A = np.full((n, n), INF)
            np.fill_diagonal(A, 0)
            for u, neighbors in self.edges.items():
                i = self.node_idx[u]
                for v, w, ptype in neighbors:
                    j = self.node_idx[v]
                    w_perturbed = w + (perturbation if ptype == "qiyas" else 0)
                    A[i, j] = min(A[i, j], w_perturbed)

            # Shortest paths with perturbation
            D_p = A.copy()
            for k in range(n):
                for i in range(n):
                    for j in range(n):
                        D_p[i, j] = trop_add(D_p[i,j], trop_mul(D_p[i,k], D_p[k,j]))

            idx1 = self.node_idx.get(s1, -1)
            idx2 = self.node_idx.get(s2, -1)
            if idx1 >= 0 and idx2 >= 0:
                # Check if shortest paths to all targets become equal
                row1 = D_p[idx1, :]
                row2 = D_p[idx2, :]
                diff = float(np.mean(np.abs(row1[row1 < INF] - row2[row2 < INF])))
                variety_points.append({"perturbation": float(perturbation), "path_diff": diff})

        min_diff_point = min(variety_points, key=lambda x: x["path_diff"]) if variety_points else {}

        return {
            "ruling_pair": ruling_pair,
            "variety_exists": min_diff_point.get("path_diff", INF) < 0.5,
            "variety_parameter": min_diff_point.get("perturbation", None),
            "min_path_difference": min_diff_point.get("path_diff", INF),
        }


def _build_sample_proof_graph() -> FiqhProofGraph:
    """Build a sample fiqh proof graph for demonstration."""
    G = FiqhProofGraph()

    # Nodes: Quran/Sunnah as axioms, rulings as conclusions
    propositions = [
        "Q_2:275",          # Quranic verse on riba
        "Q_5:1",            # Verse on contracts
        "S_prohibition_gharar",  # Hadith on uncertainty
        "S_bay_salam",      # Hadith on futures contracts
        "ijma_riba_haram",  # Scholarly consensus
        "ruling_riba_haram",      # Target ruling
        "ruling_futures_mubah",   # Competing ruling
        "ruling_options_makruh",  # Options contracts
        "qiyas_from_riba",        # Analogical step
    ]
    for p in propositions:
        G.add_node(p)

    # Proof edges with tropical weights (lower = easier/cheaper proof)
    G.add_edge("Q_2:275",           "ijma_riba_haram",     0.5,  "nass")
    G.add_edge("Q_2:275",           "ruling_riba_haram",   1.0,  "nass")
    G.add_edge("S_prohibition_gharar", "ruling_futures_mubah", 2.0, "sunnah")
    G.add_edge("S_prohibition_gharar", "ruling_options_makruh", 1.5, "sunnah")
    G.add_edge("ijma_riba_haram",   "ruling_riba_haram",   0.3,  "ijma")
    G.add_edge("Q_5:1",             "ruling_futures_mubah", 3.0, "nass")
    G.add_edge("Q_5:1",             "qiyas_from_riba",     2.5,  "nass")
    G.add_edge("qiyas_from_riba",   "ruling_futures_mubah", 1.5, "qiyas")
    G.add_edge("qiyas_from_riba",   "ruling_options_makruh",1.0, "qiyas")
    G.add_edge("S_bay_salam",       "ruling_futures_mubah", 0.8, "sunnah")

    return G


if __name__ == "__main__":
    print("=" * 60)
    print("TROPICAL JURISPRUDENCE — Min-Plus Proof Path Demo")
    print("=" * 60)

    semiring = TropicalLegalSemiring()

    print("\n1. Tropical arithmetic:")
    print(f"  3 ⊕ 5 = min(3,5) = {trop_add(3,5)}")
    print(f"  3 ⊗ 5 = 3+5 = {trop_mul(3,5)}")
    print(f"  0 is ⊗-identity: 0 ⊗ 7 = {trop_mul(0,7)}")
    print(f"  ∞ is ⊕-identity: ∞ ⊕ 7 = {trop_add(INF,7)}")

    print("\n2. Tropical polynomial (min-cost proof):")
    # Polynomial: 3 ⊕ (2 ⊗ x) ⊕ (0 ⊗ x²) = min(3, 2+x, 0+2x)
    coeffs = [3.0, 2.0, 0.0]
    print("  p(x) = min(3, 2+x, 2x) — competing proof paths:")
    for x in [0.5, 1.0, 1.5, 2.0, 3.0]:
        val = semiring.tropical_polynomial(coeffs, x)
        print(f"    p({x}) = {val:.2f}")

    newton_verts = semiring.newton_polygon(coeffs)
    print(f"\n  Newton polygon vertices (breakpoints = contested rulings): {newton_verts}")

    print("\n3. Fiqh proof graph (shortest proof paths):")
    G = _build_sample_proof_graph()

    rulings = [
        ("Q_2:275", "ruling_riba_haram"),
        ("Q_5:1",   "ruling_futures_mubah"),
        ("S_prohibition_gharar", "ruling_options_makruh"),
        ("Q_2:275", "ruling_futures_mubah"),
    ]

    for src, tgt in rulings:
        cost, path = G.shortest_proof_dijkstra(src, tgt)
        path_str = " → ".join(path) if cost < INF else "NO PATH"
        print(f"\n  {src} ──→ {tgt}:")
        print(f"    Tropical cost: {cost:.2f}")
        print(f"    Proof path: {path_str}")

    print("\n4. Tropical variety (contested ruling locus):")
    variety = G.tropical_variety(("ruling_riba_haram", "ruling_futures_mubah"))
    print(f"  Contested pair: riba_haram ↔ futures_mubah")
    print(f"  Variety exists: {variety['variety_exists']}")
    print(f"  Equal-cost parameter: {variety['variety_parameter']}")
    print(f"  Min path difference: {variety['min_path_difference']:.4f}")

    print("\n5. All-pairs proof distance matrix:")
    D = G.all_pairs_shortest_proof()
    nodes = G.nodes[:5]
    print(f"  (First 5 nodes: {nodes})")
    print("  D[i,j] = min proof cost:")
    for i in range(min(4, len(G.nodes))):
        row = [f"{D[i,j]:.1f}" if D[i,j] < 99 else "∞" for j in range(min(4, len(G.nodes)))]
        print(f"    {G.nodes[i][:20]:<22}: {row}")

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

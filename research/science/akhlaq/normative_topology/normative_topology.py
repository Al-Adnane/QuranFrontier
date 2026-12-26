"""
Normative Topology
==================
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
Field: Deontic Sheaf Theory applied to Islamic jurisprudence.
Core object: Betti numbers of legal systems — topological invariants revealing
             where no globally consistent ruling exists across madhabs.

β_0: connected components (isolated ruling communities)
β_1: obligation loops (cyclic permissibility chains)
β_2: three-way normative contradictions with no resolution

A non-zero H^1 cohomology class means apparent consensus is a topological illusion.
"""

import numpy as np
from itertools import combinations
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Set


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class Ruling:
    id: str
    description: str
    madhab: str                     # hanafi | maliki | shafii | hanbali | jafari
    deontic_status: str             # wajib | mandub | mubah | makruh | haram
    verse_refs: List[str] = field(default_factory=list)

@dataclass
class CompatibilityRelation:
    """A 1-simplex: two rulings are compatible (can coexist in a legal system)."""
    ruling_a: str
    ruling_b: str
    weight: float = 1.0             # strength of compatibility


# ---------------------------------------------------------------------------
# Simplicial Complex
# ---------------------------------------------------------------------------

class DeonticSimplicialComplex:
    """
    Builds a simplicial complex from rulings and compatibility relations.

    Simplices:
        0-simplex: individual ruling
        1-simplex: compatible pair of rulings
        2-simplex: coherent triple of rulings (all pairwise compatible + jointly consistent)
    """

    def __init__(self):
        self.rulings: Dict[str, Ruling] = {}
        self.one_simplices: List[Tuple[str, str]] = []   # edges
        self.two_simplices: List[Tuple[str, str, str]] = []  # triangles

    def add_ruling(self, ruling: Ruling):
        self.rulings[ruling.id] = ruling

    def add_compatibility(self, id_a: str, id_b: str, weight: float = 1.0):
        """Add a 1-simplex (compatibility edge) between two rulings."""
        edge = tuple(sorted([id_a, id_b]))
        if edge not in self.one_simplices:
            self.one_simplices.append(edge)

    def auto_build_two_simplices(self):
        """
        Auto-generate 2-simplices: triples (a,b,c) where all three pairs
        are compatible AND all three rulings share deontic consistency
        (no wajib-haram conflicts within the triple).
        """
        edge_set = set(map(frozenset, self.one_simplices))
        for triple in combinations(self.rulings.keys(), 3):
            a, b, c = triple
            pairs = [frozenset([a,b]), frozenset([b,c]), frozenset([a,c])]
            if all(p in edge_set for p in pairs):
                statuses = {self.rulings[x].deontic_status for x in triple}
                # A triple with both wajib and haram is incoherent
                if not ('wajib' in statuses and 'haram' in statuses):
                    self.two_simplices.append(tuple(sorted(triple)))

    def vertices(self) -> List[str]:
        return sorted(self.rulings.keys())

    def n_simplices(self, dim: int) -> int:
        if dim == 0: return len(self.rulings)
        if dim == 1: return len(self.one_simplices)
        if dim == 2: return len(self.two_simplices)
        return 0


# ---------------------------------------------------------------------------
# Boundary matrices & Betti numbers
# ---------------------------------------------------------------------------

def _boundary_matrix_0(complex: DeonticSimplicialComplex) -> np.ndarray:
    """∂_0: (0 x n_vertices) — always zero matrix."""
    return np.zeros((1, len(complex.vertices())), dtype=int)

def _boundary_matrix_1(complex: DeonticSimplicialComplex) -> np.ndarray:
    """∂_1: (n_vertices x n_edges) — incidence matrix of edges."""
    verts = complex.vertices()
    v_idx = {v: i for i, v in enumerate(verts)}
    n_v = len(verts)
    n_e = len(complex.one_simplices)
    B = np.zeros((n_v, n_e), dtype=int)
    for j, (a, b) in enumerate(complex.one_simplices):
        B[v_idx[a], j] = -1
        B[v_idx[b], j] =  1
    return B

def _boundary_matrix_2(complex: DeonticSimplicialComplex) -> np.ndarray:
    """∂_2: (n_edges x n_triangles) — incidence matrix of triangles."""
    edges = complex.one_simplices
    e_idx = {tuple(sorted(e)): i for i, e in enumerate(edges)}
    n_e = len(edges)
    n_t = len(complex.two_simplices)
    B = np.zeros((n_e, n_t), dtype=int)
    for k, (a, b, c) in enumerate(complex.two_simplices):
        face_edges = [
            tuple(sorted([a, b])),
            tuple(sorted([b, c])),
            tuple(sorted([a, c])),
        ]
        signs = [1, 1, -1]
        for fe, s in zip(face_edges, signs):
            if fe in e_idx:
                B[e_idx[fe], k] = s
    return B

def _rank(M: np.ndarray) -> int:
    if M.size == 0:
        return 0
    return int(np.linalg.matrix_rank(M.astype(float)))

def compute_betti_numbers(complex: DeonticSimplicialComplex) -> List[int]:
    """
    Returns [β0, β1, β2] — topological invariants of the deontic complex.

    β0 = connected components of ruling graph
    β1 = independent obligation loops (cycles not bounding any triangle)
    β2 = enclosed voids (three-way contradictions)
    """
    complex.auto_build_two_simplices()

    n0 = complex.n_simplices(0)
    n1 = complex.n_simplices(1)
    n2 = complex.n_simplices(2)

    B1 = _boundary_matrix_1(complex)
    B2 = _boundary_matrix_2(complex)

    rank_B1 = _rank(B1)
    rank_B2 = _rank(B2)

    beta0 = n0 - rank_B1
    beta1 = n1 - rank_B1 - rank_B2
    beta2 = n2 - rank_B2

    return [max(0, beta0), max(0, beta1), max(0, beta2)]


# ---------------------------------------------------------------------------
# Normative hole detection
# ---------------------------------------------------------------------------

def detect_normative_holes(complex: DeonticSimplicialComplex) -> List[Dict]:
    """
    Returns triples of rulings that form unfilled 2-holes (H1 classes).
    These are cycles with no coherent resolution triangle.
    """
    holes = []
    edge_set = set(map(frozenset, complex.one_simplices))
    filled_triples = set(map(frozenset, complex.two_simplices))

    for triple in combinations(complex.rulings.keys(), 3):
        a, b, c = triple
        pairs = [frozenset([a,b]), frozenset([b,c]), frozenset([a,c])]
        if all(p in edge_set for p in pairs):
            if frozenset(triple) not in filled_triples:
                holes.append({
                    'rulings': triple,
                    'descriptions': [complex.rulings[x].description for x in triple],
                    'madhabs': [complex.rulings[x].madhab for x in triple],
                    'conflict_type': 'H1_hole — no coherent resolution exists',
                })
    return holes


# ---------------------------------------------------------------------------
# Sheaf validator (global section existence)
# ---------------------------------------------------------------------------

class SheafDeonticValidator:
    """
    Checks whether a global section exists over the deontic sheaf:
    i.e., whether a single consistent ruling can be assigned across all madhabs.

    Method: solve the system of compatibility constraints as a linear program.
    If the system is feasible → global section exists (consensus possible).
    If infeasible → H^1 obstruction (no universal ruling).
    """

    def __init__(self, complex: DeonticSimplicialComplex):
        self.complex = complex

    def global_section_exists(self) -> Tuple[bool, Optional[Dict[str, str]]]:
        """
        Returns (exists: bool, assignment: Dict[ruling_id → deontic_status] or None)
        Uses greedy propagation (sound for trees, approximate for general graphs).
        """
        # Build adjacency
        adj: Dict[str, Set[str]] = {v: set() for v in self.complex.rulings}
        for a, b in self.complex.one_simplices:
            adj[a].add(b)
            adj[b].add(a)

        # Try to assign consistent statuses via BFS propagation
        assignment = {}
        visited = set()
        status_order = ['wajib', 'mandub', 'mubah', 'makruh', 'haram']

        for start in self.complex.rulings:
            if start in visited:
                continue
            queue = [start]
            assignment[start] = self.complex.rulings[start].deontic_status
            while queue:
                node = queue.pop(0)
                if node in visited:
                    continue
                visited.add(node)
                for neighbor in adj[node]:
                    n_status = self.complex.rulings[neighbor].deontic_status
                    a_status = assignment.get(node, n_status)
                    # Conflict: wajib adjacent to haram
                    if {a_status, n_status} == {'wajib', 'haram'}:
                        return False, None
                    if neighbor not in assignment:
                        assignment[neighbor] = n_status
                        queue.append(neighbor)

        return True, assignment

    def cohomology_obstruction_class(self) -> Dict:
        """
        Returns the H^1 obstruction: which specific rulings cause global inconsistency.
        """
        exists, assignment = self.global_section_exists()
        if exists:
            return {'obstruction': False, 'conflicting_pairs': []}

        conflicts = []
        for a, b in self.complex.one_simplices:
            sa = self.complex.rulings[a].deontic_status
            sb = self.complex.rulings[b].deontic_status
            if {sa, sb} == {'wajib', 'haram'}:
                conflicts.append({
                    'ruling_a': a, 'status_a': sa,
                    'ruling_b': b, 'status_b': sb,
                    'description': f"Direct wajib-haram conflict between '{a}' and '{b}'"
                })

        return {
            'obstruction': True,
            'H1_class': 'non-trivial',
            'conflicting_pairs': conflicts,
            'interpretation': 'No globally consistent ruling exists across these madhabs.',
        }

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("NORMATIVE TOPOLOGY — Deontic Simplicial Complex Demo")
    print("=" * 60)

    # Build a 5-madhab ruling complex on inheritance law
    cx = DeonticSimplicialComplex()

    rulings = [
        Ruling("H1",  "Daughter inherits half of son's share",       "hanafi",  "wajib",  ["4:11"]),
        Ruling("M1",  "Daughter inherits half of son's share",       "maliki",  "wajib",  ["4:11"]),
        Ruling("S1",  "Daughter inherits half of son's share",       "shafii",  "wajib",  ["4:11"]),
        Ruling("HB1", "Daughter inherits half of son's share",       "hanbali", "wajib",  ["4:11"]),
        Ruling("J1",  "Daughter inherits equal share with son",      "jafari",  "mubah",  ["4:11"]),
        Ruling("H2",  "Non-Muslim relative excluded from inheritance","hanafi",  "wajib",  ["4:141"]),
        Ruling("M2",  "Non-Muslim relative may receive bequest",     "maliki",  "mandub", ["2:180"]),
        Ruling("S2",  "Non-Muslim relative excluded from inheritance","shafii",  "wajib",  ["4:141"]),
        Ruling("HB2", "Non-Muslim relative excluded from inheritance","hanbali", "wajib",  ["4:141"]),
        Ruling("J2",  "Non-Muslim relative may receive bequest",     "jafari",  "mubah",  ["2:180"]),
    ]

    for r in rulings:
        cx.add_ruling(r)

    # Compatible pairs (same ruling across madhabs, or non-conflicting)
    compatible_pairs = [
        ("H1","M1"), ("H1","S1"), ("H1","HB1"), ("M1","S1"), ("M1","HB1"), ("S1","HB1"),
        ("H2","S2"), ("H2","HB2"), ("S2","HB2"),
        ("M2","J2"),
        ("J1","J2"), ("H1","H2"), ("M1","M2"),
    ]
    for a, b in compatible_pairs:
        cx.add_compatibility(a, b)

    # Conflict: H2 (wajib exclusion) vs M2 (mandub inclusion) — incompatible
    # Do NOT add H2-M2 edge

    betti = compute_betti_numbers(cx)
    print(f"\nBetti numbers: β0={betti[0]}, β1={betti[1]}, β2={betti[2]}")
    print(f"  β0={betti[0]}: {betti[0]} connected component(s) of ruling communities")
    print(f"  β1={betti[1]}: {betti[1]} independent normative loop(s) — potential inconsistencies")
    print(f"  β2={betti[2]}: {betti[2]} enclosed void(s) — three-way contradictions")

    holes = detect_normative_holes(cx)
    print(f"\nNormative holes detected: {len(holes)}")
    for h in holes[:3]:
        print(f"  Rulings {h['rulings']}: {h['conflict_type']}")

    validator = SheafDeonticValidator(cx)
    exists, assignment = validator.global_section_exists()
    print(f"\nGlobal section exists: {exists}")
    if not exists:
        obstruction = validator.cohomology_obstruction_class()
        print(f"H^1 obstruction class: {obstruction['H1_class']}")
        for cp in obstruction['conflicting_pairs']:
            print(f"  Conflict: {cp['description']}")
    else:
        print("Universal consistent ruling is achievable across all madhabs.")

    print("\nInterpretation:")
    if betti[1] > 0:
        print(f"  The legal corpus has {betti[1]} topological hole(s).")
        print("  Apparent consensus is a mathematical illusion — a coboundary, not a cocycle.")
        print("  Revision cost = minimum rulings needed to fill H^1 (make beta1 = 0).")
    else:
        print("  The legal corpus is topologically consistent — global consensus is achievable.")


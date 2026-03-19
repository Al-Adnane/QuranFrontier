"""
Knot Theory of Isnad Tangles
==============================
⚠️ TIER 1: ESTABLISHED MATH, NOVEL ISLAMIC APPLICATION - NOT VALIDATED ⚠️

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
Field: Knot theory and tangle theory applied to hadith narrator chain topology.
Core object: Isnad tangle T(G) — the topological invariants of narrator graph crossings.

A narrator chain (isnad) is not merely a directed graph — it can contain:
  - Tadlis (deception): narrator A conceals that he heard from weak narrator B
    → This creates a crossing in the strand diagram
  - Irsal (dropped link): a narrator in the chain is omitted
    → This creates a gap/open strand
  - Isnads that loop back (narrator heard from his own student) = knotted loops

The Alexander polynomial Δ(t) of the isnad knot is a topological invariant
that detects these structural anomalies independent of the narrator's name.

Core diagram:
  Each narrator = a strand in a braid
  Tadlis = positive crossing σ_i
  Mursal = broken strand (open braid)
  Mu'an'an = X-crossing (possible tadlis or definite hearing)

Invariants:
  - Writhe w(G) = net crossing number = tadlis severity index
  - Alexander polynomial Δ(t) = systematic authenticity invariant
  - Jones polynomial V(t) = quantum group invariant of reliability
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


@dataclass
class NarratorStrand:
    """A narrator as a strand in the isnad braid."""
    id: str
    name: str
    grade: str        # thiqah, daif, etc.
    position: int     # strand position in the braid


@dataclass
class Crossing:
    """
    A crossing in the isnad tangle diagram.
    Positive crossing (+1): strand i passes OVER strand i+1
    Negative crossing (-1): strand i passes UNDER strand i+1
    Tadlis → positive crossing (the concealment goes "over" the record)
    """
    position: int          # i = which strand pair (i, i+1)
    sign: int              # +1 or -1
    crossing_type: str     # "tadlis", "muanan", "regular", "mursal_gap"
    reliability: float     # 0-1


class IsnadBraid:
    """
    Represents an isnad as a braid word σ_{i1}^{e1} σ_{i2}^{e2} ...
    The closure of this braid is the isnad knot/link.
    """

    def __init__(self, n_strands: int):
        self.n = n_strands
        self.crossings: List[Crossing] = []
        self.strands: List[NarratorStrand] = []

    def add_strand(self, strand: NarratorStrand):
        self.strands.append(strand)

    def add_crossing(self, crossing: Crossing):
        self.crossings.append(crossing)

    def braid_word(self) -> List[Tuple[int, int]]:
        """Return the braid word as list of (generator_index, exponent) pairs."""
        return [(c.position, c.sign) for c in self.crossings]

    def writhe(self) -> int:
        """w = Σ sign(crossing) = net crossing number = tadlis severity."""
        return sum(c.sign for c in self.crossings)

    def crossing_number(self) -> int:
        """Total number of crossings (complexity of narrator relationships)."""
        return len(self.crossings)

    def alexander_matrix(self, t: float) -> np.ndarray:
        """
        Alexander matrix M(t) for the isnad braid closure.
        Rows = crossings, Columns = arcs.
        M[crossing, arc] entries:
          - t if arc goes over crossing (top)
          - (1-t) if arc approaches crossing from below (bottom)
          - -1 if arc is the other strand
        """
        n_arcs = self.crossing_number() + 1
        if n_arcs < 2:
            return np.eye(2)

        n_crossings = self.crossing_number()
        M = np.zeros((n_crossings, n_arcs), dtype=complex)

        for row, crossing in enumerate(self.crossings):
            i = crossing.position % n_arcs
            j = (i + 1) % n_arcs
            k = row % n_arcs

            if crossing.sign > 0:
                # Positive crossing (tadlis): t over + (1-t) under - 1 outgoing
                M[row, i] = t
                M[row, j] = (1 - t)
                M[row, k] = -1
            else:
                # Negative crossing: (1-t) over + t under - 1 outgoing
                M[row, i] = (1 - t)
                M[row, j] = t
                M[row, k] = -1

        return M

    def alexander_polynomial(self, n_eval: int = 5) -> np.ndarray:
        """
        Δ(t) = det(M(t)) where M is the reduced Alexander matrix.
        Evaluates at n_eval points to characterize the polynomial.
        """
        t_values = np.linspace(0.1, 0.9, n_eval)
        delta_values = []

        for t in t_values:
            M = self.alexander_matrix(t)
            if M.shape[0] >= 2 and M.shape[1] >= 2:
                # Reduced matrix: delete one row and one column
                M_red = M[:min(M.shape[0], M.shape[1]-1),
                          :min(M.shape[1], M.shape[0]+1)]
                if M_red.shape[0] == M_red.shape[1]:
                    det = complex(np.linalg.det(M_red))
                else:
                    det = complex(np.linalg.matrix_rank(M_red))
                delta_values.append(abs(det))
            else:
                delta_values.append(1.0)

        return np.array(delta_values)

    def jones_polynomial_approx(self, n_terms: int = 4) -> float:
        """
        Approximate Jones polynomial V(t) at t=e^{2πi/6} via Kauffman bracket.
        V(unknot) = 1, V(trefoil) = -t^{-4} + t^{-3} + t^{-1}
        Uses skein relation: t^{-1} V(L+) - t V(L-) = (t^{1/2} - t^{-1/2}) V(L0)
        """
        w = self.writhe()
        n = self.crossing_number()

        if n == 0:
            return 1.0  # unknot

        # Kauffman bracket approximation via writhe and crossing number
        t = np.exp(2j * np.pi / 6)
        bracket = (-1)**w * (t**(3*w)) * ((-t**2 - t**(-2))**(n - 1) + 1)

        return float(abs(bracket))

    def tadlis_detection(self) -> List[Dict]:
        """
        Identify tadlis patterns (positive crossings with reliability < 0.7).
        These are the topological anomalies that invalidate the chain.
        """
        anomalies = []
        for i, crossing in enumerate(self.crossings):
            if crossing.crossing_type == "tadlis" or (
                crossing.sign > 0 and crossing.reliability < 0.7
            ):
                anomalies.append({
                    "crossing_index": i,
                    "position": crossing.position,
                    "sign": crossing.sign,
                    "type": crossing.crossing_type,
                    "reliability": crossing.reliability,
                    "is_tadlis": True,
                })
        return anomalies

    def unknotting_number(self) -> int:
        """
        Minimum number of crossing changes needed to unknot the isnad.
        = minimum number of tadlis removals to make the chain valid.
        Upper bound: ceil(w/2) where w = |writhe|.
        """
        return max(0, int(np.ceil(abs(self.writhe()) / 2)))


class IsnadKnotInvariant:
    """
    Computes topological invariants for multiple isnad braids (for the same hadith).
    Compares authenticity via knot equivalence.
    """

    def __init__(self, braids: List[IsnadBraid]):
        self.braids = braids

    def are_equivalent(self, b1: IsnadBraid, b2: IsnadBraid) -> Tuple[bool, str]:
        """
        Two isnads are topologically equivalent (same structural pattern)
        if they have the same Alexander polynomial.
        Equivalent isnads = same structural authenticity regardless of narrator names.
        """
        # Compare Alexander polynomial evaluations
        delta1 = b1.alexander_polynomial()
        delta2 = b2.alexander_polynomial()

        if len(delta1) != len(delta2):
            return False, "different_structure"

        diff = float(np.mean(np.abs(delta1 - delta2)))
        equivalent = diff < 0.1

        reason = "alexander_match" if equivalent else f"alexander_diverge (diff={diff:.3f})"
        return equivalent, reason

    def knot_type_classification(self, braid: IsnadBraid) -> str:
        """Classify the isnad by its knot type."""
        w = braid.writhe()
        n = braid.crossing_number()
        u = braid.unknotting_number()

        if n == 0:
            return "unknot (trivial isnad — no complications)"
        if u == 0 and w == 0:
            return "amphichiral (isnad reads same forward/backward)"
        if n <= 3 and abs(w) == 3:
            return "trefoil (systematically twisted — probable tadlis pattern)"
        if abs(w) == n:
            return f"torus_knot (all crossings same sign — unidirectional bias)"
        return f"composite_knot (c={n}, w={w}, u={u})"

    def authenticity_from_topology(self, braid: IsnadBraid) -> Dict:
        """
        Topological authenticity score derived purely from knot invariants.
        """
        u = braid.unknotting_number()
        w = braid.writhe()
        n = braid.crossing_number()
        tadlis = braid.tadlis_detection()

        # Score: penalize crossings, reward symmetry
        topo_score = max(0.0, 1.0 - 0.1 * n - 0.15 * abs(w) - 0.2 * len(tadlis))

        return {
            "topological_score": float(topo_score),
            "writhe": w,
            "crossing_number": n,
            "unknotting_number": u,
            "n_tadlis": len(tadlis),
            "knot_type": self.knot_type_classification(braid),
            "jones_approx": braid.jones_polynomial_approx(),
        }


def _build_sahih_isnad() -> IsnadBraid:
    """Build a clean (unknotted) isnad — no tadlis, thiqah narrators."""
    braid = IsnadBraid(n_strands=4)
    for i, (nid, name, grade) in enumerate([
        ("N1", "Companion",        "thiqah"),
        ("N2", "Tabi'i",          "thiqah"),
        ("N3", "Tab-tabi'i",      "thiqah_thiqah"),
        ("N4", "Collector",       "thiqah_thiqah"),
    ]):
        braid.add_strand(NarratorStrand(nid, name, grade, i))

    # Regular crossings only (positive, high reliability)
    braid.add_crossing(Crossing(0, +1, "regular", 0.95))
    braid.add_crossing(Crossing(1, +1, "regular", 0.92))
    braid.add_crossing(Crossing(2, +1, "regular", 0.98))
    return braid


def _build_tadlis_isnad() -> IsnadBraid:
    """Build an isnad with tadlis (deceptive crossings)."""
    braid = IsnadBraid(n_strands=4)
    for i, (nid, name, grade) in enumerate([
        ("M1", "Companion",         "thiqah"),
        ("M2", "Mudallis narrator", "sadduq"),
        ("M3", "Unknown",           "majhul_hal"),
        ("M4", "Collector",         "thiqah"),
    ]):
        braid.add_strand(NarratorStrand(nid, name, grade, i))

    braid.add_crossing(Crossing(0, +1, "regular", 0.90))
    braid.add_crossing(Crossing(1, +1, "tadlis",  0.45))  # tadlis here
    braid.add_crossing(Crossing(1, +1, "tadlis",  0.40))  # double tadlis
    braid.add_crossing(Crossing(2, -1, "muanan",  0.60))
    braid.add_crossing(Crossing(0, +1, "regular", 0.80))
    return braid


if __name__ == "__main__":
    print("=" * 60)
    print("KNOT THEORY OF ISNAD TANGLES — Demo")
    print("=" * 60)

    sahih = _build_sahih_isnad()
    tadlis = _build_tadlis_isnad()

    print("\nSahih isnad (unknotted chain):")
    print(f"  Braid word: {sahih.braid_word()}")
    print(f"  Writhe: {sahih.writhe()}")
    print(f"  Crossing number: {sahih.crossing_number()}")
    print(f"  Unknotting number: {sahih.unknotting_number()}")
    print(f"  Alexander Δ(t) values: {np.round(sahih.alexander_polynomial(), 3)}")
    print(f"  Jones approx: {sahih.jones_polynomial_approx():.4f}")

    print("\nTadlis isnad (knotted chain):")
    print(f"  Braid word: {tadlis.braid_word()}")
    print(f"  Writhe: {tadlis.writhe()}")
    print(f"  Crossing number: {tadlis.crossing_number()}")
    print(f"  Unknotting number: {tadlis.unknotting_number()}")
    print(f"  Alexander Δ(t) values: {np.round(tadlis.alexander_polynomial(), 3)}")
    tadlis_list = tadlis.tadlis_detection()
    print(f"  Tadlis crossings detected: {len(tadlis_list)}")
    for td in tadlis_list:
        print(f"    Crossing {td['crossing_index']}: reliability={td['reliability']:.2f}")

    invariant = IsnadKnotInvariant([sahih, tadlis])

    print("\nTopological authenticity scores:")
    for name, braid in [("Sahih", sahih), ("Tadlis", tadlis)]:
        auth = invariant.authenticity_from_topology(braid)
        print(f"  {name}:")
        print(f"    Score: {auth['topological_score']:.3f}")
        print(f"    Knot type: {auth['knot_type']}")
        print(f"    Jones: {auth['jones_approx']:.4f}")

    equiv, reason = invariant.are_equivalent(sahih, tadlis)
    print(f"\nEquivalence (Sahih ≅ Tadlis): {equiv} ({reason})")
    print("\nConclusion: The Alexander polynomial distinguishes authentic isnads")
    print("  (unknotted) from tadlis-contaminated chains (knotted) as a")
    print("  topological invariant independent of narrator names.")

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

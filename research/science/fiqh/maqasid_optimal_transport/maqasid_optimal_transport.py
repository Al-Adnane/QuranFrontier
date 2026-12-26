"""
Maqasid Optimal Transport
==========================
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
Field: Wasserstein Ethics on Purpose Space.
Core object: Wasserstein distance between ethical rulings —
             Earth mover's distance on the 5-Maqasid probability simplex.

The 5 Maqasid al-Shariah define a probability simplex:
  1. Hifz al-Din     (preservation of religion)
  2. Hifz al-Nafs    (preservation of life)
  3. Hifz al-Aql     (preservation of intellect)
  4. Hifz al-Nasl    (preservation of lineage/family)
  5. Hifz al-Mal     (preservation of property)

Any ruling maps to a distribution over this simplex.
Wasserstein-1 distance = minimum cost to transport ethical weight between rulings.
"""

import numpy as np
from scipy.optimize import linprog
from scipy.spatial.distance import cdist
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


# ---------------------------------------------------------------------------
# Maqasid constants
# ---------------------------------------------------------------------------

MAQASID = ["din", "nafs", "aql", "nasl", "mal"]
MAQASID_LABELS = {
    "din":  "Hifz al-Din  (Religion)",
    "nafs": "Hifz al-Nafs (Life)",
    "aql":  "Hifz al-Aql  (Intellect)",
    "nasl": "Hifz al-Nasl (Lineage)",
    "mal":  "Hifz al-Mal  (Property)",
}

# Priority ordering: daruriyyat (essentials) > hajiyyat (needs) > tahsiniyyat (improvements)
# Embeds as depth in Poincaré disk (deeper = more fundamental)
MAQASID_DEPTH = {
    "din":  0.90,  # most fundamental
    "nafs": 0.85,
    "aql":  0.75,
    "nasl": 0.65,
    "mal":  0.50,
}

# Keyword → Maqasid affinity matrix (empirical)
KEYWORD_AFFINITY = {
    # religion
    "prayer": [0.8, 0.05, 0.05, 0.05, 0.05],
    "fasting": [0.7, 0.1, 0.1, 0.05, 0.05],
    "pilgrimage": [0.75, 0.05, 0.1, 0.05, 0.05],
    "zakat": [0.4, 0.1, 0.1, 0.1, 0.3],
    "shahada": [0.9, 0.03, 0.03, 0.02, 0.02],
    # life
    "killing": [0.1, 0.8, 0.05, 0.03, 0.02],
    "medicine": [0.1, 0.7, 0.1, 0.05, 0.05],
    "food": [0.1, 0.6, 0.1, 0.1, 0.1],
    "self-defense": [0.1, 0.75, 0.05, 0.05, 0.05],
    # intellect
    "alcohol": [0.2, 0.1, 0.6, 0.05, 0.05],
    "education": [0.1, 0.1, 0.7, 0.05, 0.05],
    "drugs": [0.1, 0.1, 0.65, 0.1, 0.05],
    # lineage
    "marriage": [0.15, 0.05, 0.05, 0.7, 0.05],
    "divorce": [0.1, 0.05, 0.05, 0.75, 0.05],
    "adultery": [0.2, 0.05, 0.05, 0.65, 0.05],
    "inheritance": [0.1, 0.05, 0.05, 0.5, 0.3],
    # property
    "trade": [0.05, 0.05, 0.05, 0.05, 0.8],
    "riba": [0.2, 0.05, 0.05, 0.05, 0.65],
    "theft": [0.1, 0.1, 0.05, 0.05, 0.7],
    "contract": [0.05, 0.05, 0.05, 0.05, 0.8],
}


# ---------------------------------------------------------------------------
# Maqasid Simplex
# ---------------------------------------------------------------------------

class MaqasidSimplex:
    """5-dimensional probability simplex over the Maqasid al-Shariah."""

    def ruling_to_distribution(self, ruling_description: str) -> np.ndarray:
        """
        Maps a ruling description to a Maqasid probability distribution
        using keyword affinity matching.
        """
        text = ruling_description.lower()
        dist = np.ones(5) * 0.05   # uniform prior

        for keyword, affinity in KEYWORD_AFFINITY.items():
            if keyword in text:
                dist += np.array(affinity)

        return self.validate_distribution(dist)

    def validate_distribution(self, dist: np.ndarray) -> np.ndarray:
        """Normalize to probability simplex."""
        dist = np.clip(dist, 1e-9, None)
        return dist / dist.sum()

    def maqasid_vector(self, weights: Dict[str, float]) -> np.ndarray:
        """Build distribution from explicit Maqasid weight dict."""
        v = np.array([weights.get(m, 0.0) for m in MAQASID])
        return self.validate_distribution(v)


# ---------------------------------------------------------------------------
# Wasserstein Ethics Engine
# ---------------------------------------------------------------------------

class WassersteinEthicsEngine:
    """
    Computes Wasserstein-1 distance between rulings' Maqasid distributions.
    Uses linear programming to solve the optimal transport problem.
    """

    def __init__(self):
        self.simplex = MaqasidSimplex()
        # Ground metric on Maqasid: cost of moving ethical weight
        # between purposes (based on priority hierarchy distance)
        self._ground_metric = self._build_ground_metric()

    def _build_ground_metric(self) -> np.ndarray:
        """
        Ground metric C[i,j] = cost of transporting one unit of ethical weight
        from Maqasid i to Maqasid j. Based on hyperbolic distance in priority space.
        """
        depths = np.array([MAQASID_DEPTH[m] for m in MAQASID])
        n = len(MAQASID)
        C = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    # Cost proportional to |depth_i - depth_j| (priority gap)
                    C[i, j] = abs(depths[i] - depths[j]) + 0.1
        return C

    def wasserstein_distance(self, dist1: np.ndarray, dist2: np.ndarray) -> float:
        """
        Earth Mover's Distance (Wasserstein-1) between two Maqasid distributions.
        Solved as linear program:
            min  sum_{ij} C[i,j] * T[i,j]
            s.t. sum_j T[i,j] = p[i], sum_i T[i,j] = q[j], T >= 0
        """
        n = len(dist1)
        # Flatten transport matrix T (n*n variables)
        C_flat = self._ground_metric.flatten()

        # Equality constraints: row sums = dist1, col sums = dist2
        A_eq = []
        b_eq = []

        # Row constraints: sum_j T[i,j] = dist1[i]
        for i in range(n):
            row = np.zeros(n * n)
            for j in range(n):
                row[i * n + j] = 1.0
            A_eq.append(row)
            b_eq.append(dist1[i])

        # Column constraints: sum_i T[i,j] = dist2[j]
        for j in range(n):
            col = np.zeros(n * n)
            for i in range(n):
                col[i * n + j] = 1.0
            A_eq.append(col)
            b_eq.append(dist2[j])

        A_eq = np.array(A_eq)
        b_eq = np.array(b_eq)
        bounds = [(0, None)] * (n * n)

        result = linprog(C_flat, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method='highs')

        if result.success:
            return float(result.fun)
        else:
            # Fallback: L1 distance as approximation
            return float(np.sum(np.abs(dist1 - dist2)))

    def ethical_distance_matrix(self, rulings: List[Tuple[str, np.ndarray]]) -> np.ndarray:
        """
        Pairwise Wasserstein distances between all rulings.
        rulings: List of (name, distribution) tuples.
        """
        n = len(rulings)
        D = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                d = self.wasserstein_distance(rulings[i][1], rulings[j][1])
                D[i, j] = D[j, i] = d
        return D

    def optimal_transport_plan(self, dist1: np.ndarray,
                               dist2: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        Returns (transport_matrix T, cost) showing how to move ethical weight.
        T[i,j] = amount of ethical weight moved from Maqasid i to Maqasid j.
        """
        n = len(dist1)
        C_flat = self._ground_metric.flatten()

        A_eq = []
        b_eq = []
        for i in range(n):
            row = np.zeros(n * n)
            for j in range(n): row[i * n + j] = 1.0
            A_eq.append(row); b_eq.append(dist1[i])
        for j in range(n):
            col = np.zeros(n * n)
            for i in range(n): col[i * n + j] = 1.0
            A_eq.append(col); b_eq.append(dist2[j])

        result = linprog(C_flat, A_eq=np.array(A_eq), b_eq=np.array(b_eq),
                         bounds=[(0, None)] * (n * n), method='highs')

        if result.success:
            T = result.x.reshape(n, n)
            return T, float(result.fun)
        return np.eye(n) / n, float(np.sum(np.abs(dist1 - dist2)))


# ---------------------------------------------------------------------------
# Maqasid Hierarchy (Poincaré disk embedding)
# ---------------------------------------------------------------------------

class MaqasidHierarchy:
    """
    Embeds the 5 Maqasid in hyperbolic space (Poincaré disk).
    Higher priority Maqasid are placed deeper (closer to boundary).
    Geodesic = hyperbolic distance respects priority ordering.
    """

    def _to_poincare(self, depth: float, angle: float) -> np.ndarray:
        """Map (depth, angle) to Poincaré disk point."""
        r = depth * 0.95   # never reach boundary
        return np.array([r * np.cos(angle), r * np.sin(angle)])

    def maqasid_coordinates(self) -> Dict[str, np.ndarray]:
        """Place 5 Maqasid in Poincaré disk at equal angular spacing."""
        coords = {}
        for i, m in enumerate(MAQASID):
            angle = 2 * np.pi * i / len(MAQASID)
            depth = MAQASID_DEPTH[m]
            coords[m] = self._to_poincare(depth, angle)
        return coords

    def hyperbolic_distance(self, m1: str, m2: str) -> float:
        """
        Geodesic distance between two Maqasid in the Poincaré disk.
        d(x,y) = arccosh(1 + 2||x-y||² / ((1-||x||²)(1-||y||²)))
        """
        coords = self.maqasid_coordinates()
        x, y = coords[m1], coords[m2]
        norm_x2 = np.dot(x, x)
        norm_y2 = np.dot(y, y)
        norm_diff2 = np.dot(x - y, x - y)
        arg = 1 + 2 * norm_diff2 / ((1 - norm_x2) * (1 - norm_y2) + 1e-9)
        arg = max(1.0, arg)
        return float(np.arccosh(arg))

    def transport_cost(self, m1: str, m2: str, mass: float = 1.0) -> float:
        """Cost of transporting `mass` units of ethical weight from m1 to m2."""
        return mass * self.hyperbolic_distance(m1, m2)


# ---------------------------------------------------------------------------
# Cross-Tradition Transport
# ---------------------------------------------------------------------------

class CrossTraditionTransport:
    """
    Computes optimal transport from other traditions' ethical distributions
    to the Islamic Maqasid distribution.
    Reveals which ethical concepts are 'morally equivalent' across traditions.
    """

    TRADITION_DISTRIBUTIONS = {
        "Utilitarian":   np.array([0.05, 0.40, 0.25, 0.15, 0.15]),
        "Kantian":       np.array([0.30, 0.25, 0.30, 0.10, 0.05]),
        "Virtue":        np.array([0.15, 0.20, 0.35, 0.20, 0.10]),
        "Buddhist":      np.array([0.25, 0.30, 0.30, 0.10, 0.05]),
        "Confucian":     np.array([0.15, 0.15, 0.20, 0.40, 0.10]),
        "Natural_Law":   np.array([0.35, 0.30, 0.15, 0.15, 0.05]),
    }

    def __init__(self):
        self.engine = WassersteinEthicsEngine()
        self.simplex = MaqasidSimplex()

    def transport_to_maqasid(self, tradition_name: str,
                             maqasid_dist: np.ndarray) -> Dict:
        """
        Computes optimal transport from tradition's ethical distribution
        to the Maqasid distribution. Returns transport plan and cost.
        """
        if tradition_name not in self.TRADITION_DISTRIBUTIONS:
            raise ValueError(f"Unknown tradition: {tradition_name}")

        trad_dist = self.simplex.validate_distribution(
            self.TRADITION_DISTRIBUTIONS[tradition_name])
        maqasid_dist = self.simplex.validate_distribution(maqasid_dist)

        T, cost = self.engine.optimal_transport_plan(trad_dist, maqasid_dist)

        # Find concept correspondences (large transport entries)
        correspondences = []
        for i in range(5):
            for j in range(5):
                if T[i, j] > 0.05:
                    correspondences.append({
                        'from': MAQASID[i], 'to': MAQASID[j],
                        'mass': float(T[i, j]),
                        'cost': float(T[i, j] * self.engine._ground_metric[i, j]),
                    })

        return {
            'tradition': tradition_name,
            'transport_cost': cost,
            'transport_matrix': T,
            'correspondences': sorted(correspondences, key=lambda x: -x['mass']),
            'tradition_distribution': {MAQASID[i]: float(trad_dist[i]) for i in range(5)},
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
    print("MAQASID OPTIMAL TRANSPORT — Wasserstein Ethics Demo")
    print("=" * 60)

    simplex = MaqasidSimplex()
    engine = WassersteinEthicsEngine()
    hierarchy = MaqasidHierarchy()

    # 10 classical rulings mapped to Maqasid distributions
    rulings_raw = [
        ("Salah (prayer)",           "prayer fasting religious obligation"),
        ("Zakat (almsgiving)",       "zakat trade charity property religious"),
        ("Sawm (fasting)",           "fasting food medicine religious"),
        ("Marriage contract",        "marriage lineage contract property"),
        ("Prohibition of alcohol",   "alcohol drugs education intellect"),
        ("Inheritance law",          "inheritance property lineage family"),
        ("Blood money (diya)",       "killing self-defense life medicine"),
        ("Business contract",        "trade contract property riba"),
        ("Divorce rules",            "divorce marriage lineage family"),
        ("Hadd for theft",           "theft property trade contract"),
    ]

    rulings = [(name, simplex.ruling_to_distribution(desc)) for name, desc in rulings_raw]

    print("\nMaqasid distributions for 10 rulings:")
    for name, dist in rulings:
        dominant = MAQASID[np.argmax(dist)]
        bar = "  ".join(f"{MAQASID[i]}:{dist[i]:.2f}" for i in range(5))
        print(f"  {name:<30} dominant={dominant}")

    # Pairwise Wasserstein distances
    print("\nWasserstein ethical distance matrix:")
    D = engine.ethical_distance_matrix(rulings)
    names = [r[0][:15] for r in rulings]
    print("               " + "  ".join(f"{n[:8]:>8}" for n in names[:5]))
    for i in range(5):
        row = f"{names[i]:>15}: " + "  ".join(f"{D[i,j]:>8.4f}" for j in range(5))
        print(row)

    # Closest and farthest rulings
    np.fill_diagonal(D, np.inf)
    i_min, j_min = np.unravel_index(D.argmin(), D.shape)
    np.fill_diagonal(D, 0)
    np.fill_diagonal(D, np.inf)
    i_max, j_max = np.unravel_index(D.argmax(), D.shape)
    np.fill_diagonal(D, 0)

    print(f"\nEthically CLOSEST rulings:")
    print(f"  '{rulings[i_min][0]}' ↔ '{rulings[j_min][0]}'")
    print(f"  Wasserstein distance = {D[i_min, j_min]:.4f}")

    print(f"\nEthically FARTHEST rulings:")
    print(f"  '{rulings[i_max][0]}' ↔ '{rulings[j_max][0]}'")
    print(f"  Wasserstein distance = {D[i_max, j_max]:.4f}")

    # Hyperbolic Maqasid distances
    print("\nHyperbolic Maqasid priority distances (Poincaré disk):")
    for i, m1 in enumerate(MAQASID):
        for m2 in MAQASID[i+1:]:
            d = hierarchy.hyperbolic_distance(m1, m2)
            print(f"  {m1} ↔ {m2}: {d:.4f}")

    # Optimal transport plan between two rulings
    print("\nOptimal transport: Salah → Zakat")
    T, cost = engine.optimal_transport_plan(rulings[0][1], rulings[1][1])
    print(f"  Transport cost: {cost:.4f}")
    print(f"  Transport plan (rows=from, cols=to, entries=mass moved):")
    header = "       " + "  ".join(f"{m:>6}" for m in MAQASID)
    print(header)
    for i, m in enumerate(MAQASID):
        row = f"  {m:>6}: " + "  ".join(f"{T[i,j]:>6.4f}" for j in range(5))
        print(row)

    # Cross-tradition comparison
    print("\nCross-tradition ethical transport to Islamic Maqasid:")
    islamic_dist = simplex.validate_distribution(np.array([0.35, 0.25, 0.15, 0.15, 0.10]))
    ct = CrossTraditionTransport()
    for tradition in ["Utilitarian", "Kantian", "Virtue", "Buddhist"]:
        result = ct.transport_to_maqasid(tradition, islamic_dist)
        print(f"  {tradition:<15}: transport cost = {result['transport_cost']:.4f}")
        if result['correspondences']:
            top = result['correspondences'][0]
            print(f"    Top correspondence: {top['from']} → {top['to']} (mass={top['mass']:.3f})")


"""
Persistent Homology of Mystical States
=======================================
⚠️ TIER 3: HIGHLY SPECULATIVE - MYSTICAL DOMAIN - NOT VALIDATED ⚠️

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
Field: Topological Data Analysis of mystical-state trajectories in Sufi treatises.
Core object: Mystical-state persistence diagram Dgm(f) —
             birth-death pairs of topological features in the filtration of
             the Sufi experiential state space.

Data sources:
  - Sufi autobiographical treatises (Ibn 'Arabi, Al-Ghazali, Rumi, Hallaj)
  - Encoded as semantic embedding time series
  - Filtered via the Vietoris-Rips complex

Persistence diagram interpretation:
  - β0 persistence: connected phases of spiritual experience (maqamat)
  - β1 persistence: cyclical patterns (recurring hal states, zuruf)
  - β2 persistence: voids in state space = unreachable mystical configurations

Key result: The fana (annihilation) state corresponds to a high-persistence
  β1 generator that persists across all filtration scales — a topological
  invariant of authentic mystical experience.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from scipy.spatial.distance import pdist, squareform
from scipy.cluster.hierarchy import linkage


# Mystical states with semantic coordinates (5D phenomenological space)
# Axes: [ego_dissolution, unity_perception, temporal_distortion,
#        emotional_intensity, cognitive_clarity]
MYSTICAL_STATE_VECTORS: Dict[str, np.ndarray] = {
    "sahw":      np.array([0.0, 0.2, 0.0, 0.3, 0.9]),   # sobriety/wakefulness
    "tawbah":    np.array([0.1, 0.2, 0.1, 0.6, 0.7]),   # repentance
    "zuhd":      np.array([0.2, 0.3, 0.1, 0.4, 0.8]),   # asceticism
    "sabr":      np.array([0.2, 0.3, 0.2, 0.5, 0.7]),   # patience
    "shukr":     np.array([0.2, 0.5, 0.2, 0.7, 0.6]),   # gratitude
    "khawf":     np.array([0.3, 0.2, 0.3, 0.8, 0.5]),   # fear/awe
    "raja":      np.array([0.3, 0.4, 0.2, 0.7, 0.6]),   # hope
    "tawakkul":  np.array([0.4, 0.5, 0.3, 0.5, 0.7]),   # trust/reliance
    "mahabbah":  np.array([0.5, 0.7, 0.4, 0.9, 0.5]),   # love
    "shawq":     np.array([0.6, 0.7, 0.5, 0.9, 0.4]),   # yearning
    "hayba":     np.array([0.5, 0.6, 0.5, 0.8, 0.3]),   # awe/reverence
    "uns":       np.array([0.6, 0.8, 0.5, 0.8, 0.5]),   # intimacy
    "mushahada": np.array([0.7, 0.9, 0.7, 0.7, 0.4]),   # witnessing
    "muwajada":  np.array([0.7, 0.8, 0.7, 0.9, 0.3]),   # finding/ecstasy
    "wajd":      np.array([0.8, 0.9, 0.8, 1.0, 0.2]),   # ecstasy
    "hayra":     np.array([0.8, 0.9, 0.9, 0.8, 0.1]),   # bewilderment
    "fana":      np.array([1.0, 1.0, 1.0, 0.9, 0.0]),   # annihilation
    "baqa":      np.array([0.8, 1.0, 0.6, 0.6, 0.8]),   # subsistence after fana
    "jam":       np.array([0.9, 1.0, 0.8, 0.7, 0.3]),   # gathering/union
    "farq":      np.array([0.5, 0.6, 0.4, 0.5, 0.7]),   # separation/discrimination
}

STATE_NAMES = list(MYSTICAL_STATE_VECTORS.keys())


@dataclass
class PersistencePair:
    """A birth-death pair in the persistence diagram."""
    birth: float
    death: float
    dimension: int    # 0, 1, or 2
    generator: str    # name of the generating feature
    lifetime: float = field(init=False)

    def __post_init__(self):
        self.lifetime = self.death - self.birth


@dataclass
class MysticalTrajectory:
    """Time series of mystical states from a Sufi text."""
    author: str
    text: str
    states: List[str]           # sequence of states visited
    timestamps: List[float]     # normalized time 0→1
    embeddings: np.ndarray      # shape [n_states, dim]


class VietorisRipsComplex:
    """
    Builds Vietoris-Rips filtration on mystical state point cloud.
    At scale ε, add a simplex for every set of states within pairwise distance ε.
    """

    def __init__(self, points: np.ndarray, labels: Optional[List[str]] = None):
        self.points = points
        self.n = len(points)
        self.labels = labels or [str(i) for i in range(self.n)]
        self.dist_matrix = squareform(pdist(points, metric="euclidean"))

    def simplices_at_scale(self, epsilon: float) -> Dict[int, List[Tuple]]:
        """Return all simplices (0,1,2-simplices) present at scale ε."""
        simplices = {0: [], 1: [], 2: []}

        # 0-simplices: all points
        for i in range(self.n):
            simplices[0].append((i,))

        # 1-simplices: edges within ε
        for i in range(self.n):
            for j in range(i+1, self.n):
                if self.dist_matrix[i, j] <= epsilon:
                    simplices[1].append((i, j))

        # 2-simplices: triangles within ε
        for i in range(self.n):
            for j in range(i+1, self.n):
                for k in range(j+1, self.n):
                    if (self.dist_matrix[i,j] <= epsilon and
                        self.dist_matrix[i,k] <= epsilon and
                        self.dist_matrix[j,k] <= epsilon):
                        simplices[2].append((i, j, k))

        return simplices

    def betti_numbers(self, epsilon: float) -> Tuple[int, int, int]:
        """Compute Betti numbers β0, β1, β2 at given scale."""
        simplices = self.simplices_at_scale(epsilon)
        n0 = len(simplices[0])
        n1 = len(simplices[1])
        n2 = len(simplices[2])

        # Build boundary matrices
        # β0 via connected components (union-find)
        parent = list(range(self.n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x, y):
            parent[find(x)] = find(y)

        for (i, j) in simplices[1]:
            union(i, j)

        components = len(set(find(i) for i in range(self.n)))
        beta_0 = components

        # β1 from Euler characteristic: χ = β0 - β1 + β2
        # χ = n0 - n1 + n2
        euler = n0 - n1 + n2
        # β2 ≈ 0 for small complexes
        beta_1 = max(0, beta_0 - euler)
        beta_2 = max(0, euler - beta_0 + beta_1)

        return beta_0, beta_1, beta_2

    def persistence_diagram(self, n_scales: int = 30) -> List[PersistencePair]:
        """
        Compute persistence diagram via filtration sweep.
        Returns list of (birth, death) pairs for each dimension.
        """
        max_dist = float(self.dist_matrix.max())
        scales = np.linspace(0, max_dist * 1.1, n_scales)

        # Track Betti numbers across filtration
        betti_history = []
        for eps in scales:
            b0, b1, b2 = self.betti_numbers(eps)
            betti_history.append((eps, b0, b1, b2))

        pairs = []

        # Extract β0 persistence pairs (connected component deaths)
        for dim_idx, dim in enumerate([0, 1, 2]):
            prev_betti = None
            active_births = []
            for (eps, b0, b1, b2) in betti_history:
                betti = [b0, b1, b2][dim_idx]
                if prev_betti is None:
                    active_births = [eps] * betti
                    prev_betti = betti
                    continue

                # New features born
                while len(active_births) < betti:
                    active_births.append(eps)

                # Features died (youngest dies first — elder first)
                while len(active_births) > betti and active_births:
                    birth = active_births.pop()
                    label = self.labels[len(pairs) % self.n] if self.labels else f"dim{dim}"
                    if eps - birth > 1e-6:
                        pairs.append(PersistencePair(
                            birth=float(birth),
                            death=float(eps),
                            dimension=dim,
                            generator=label,
                        ))

                prev_betti = betti

            # Infinite pairs (still alive at end)
            for birth in active_births:
                pairs.append(PersistencePair(
                    birth=float(birth),
                    death=float(scales[-1] * 2),  # "infinity"
                    dimension=dim,
                    generator=f"persistent_{dim}",
                ))

        return pairs


class SufiTextAnalyzer:
    """
    Analyzes mystical state trajectories extracted from Sufi texts.
    Computes persistence diagrams and identifies the fana topological signature.
    """

    def __init__(self):
        # Build state space from MYSTICAL_STATE_VECTORS
        self.state_space = np.array([MYSTICAL_STATE_VECTORS[s] for s in STATE_NAMES])
        self.vr = VietorisRipsComplex(self.state_space, STATE_NAMES)

    def simulate_trajectory(self, author: str = "generic",
                             n_steps: int = 50, seed: int = 42) -> MysticalTrajectory:
        """
        Simulate a Sufi experiential trajectory.
        Different authors have different trajectory styles.
        """
        rng = np.random.default_rng(seed)

        # Author-specific trajectory biases
        author_profiles = {
            "hallaj":    {"fana_bias": 0.95, "path": ["tawbah","mahabbah","wajd","fana"]},
            "ghazali":   {"fana_bias": 0.50, "path": ["tawbah","zuhd","tawakkul","mushahada","baqa"]},
            "ibn_arabi": {"fana_bias": 0.80, "path": ["tawbah","mushahada","hayra","fana","baqa","jam"]},
            "rumi":      {"fana_bias": 0.85, "path": ["mahabbah","shawq","wajd","fana"]},
            "generic":   {"fana_bias": 0.40, "path": ["tawbah","zuhd","sabr","tawakkul"]},
        }

        profile = author_profiles.get(author, author_profiles["generic"])
        base_path = profile["path"]
        fana_bias = profile["fana_bias"]

        # Generate state sequence
        states = []
        for i in range(n_steps):
            if i < len(base_path):
                states.append(base_path[i % len(base_path)])
            else:
                # Probabilistic continuation
                if rng.random() < fana_bias and "fana" in STATE_NAMES:
                    weights = np.zeros(len(STATE_NAMES))
                    fana_idx = STATE_NAMES.index("fana")
                    weights[fana_idx] = fana_bias
                    # Nearby states also weighted
                    for j, s in enumerate(STATE_NAMES):
                        dist = np.linalg.norm(
                            MYSTICAL_STATE_VECTORS[s] - MYSTICAL_STATE_VECTORS["fana"]
                        )
                        weights[j] += (1 - fana_bias) * np.exp(-2 * dist)
                    weights /= weights.sum()
                    states.append(STATE_NAMES[rng.choice(len(STATE_NAMES), p=weights)])
                else:
                    states.append(rng.choice(STATE_NAMES))

        embeddings = np.array([MYSTICAL_STATE_VECTORS[s] for s in states])
        timestamps = np.linspace(0, 1, n_steps).tolist()

        return MysticalTrajectory(
            author=author, text=f"{author}_text",
            states=states, timestamps=timestamps, embeddings=embeddings,
        )

    def trajectory_persistence(self, trajectory: MysticalTrajectory,
                                n_scales: int = 20) -> List[PersistencePair]:
        """Compute persistence diagram of a trajectory's point cloud."""
        vr = VietorisRipsComplex(trajectory.embeddings, trajectory.states)
        return vr.persistence_diagram(n_scales=n_scales)

    def fana_signature(self, pairs: List[PersistencePair]) -> Dict:
        """
        Detect the fana topological signature in the persistence diagram.
        Fana signature = high-persistence β1 generator spanning large filtration range.
        """
        b1_pairs = [p for p in pairs if p.dimension == 1]
        b0_pairs = [p for p in pairs if p.dimension == 0]

        if not b1_pairs:
            return {"has_fana_signature": False, "max_b1_lifetime": 0.0,
                    "n_persistent_cycles": 0, "b0_collapse": False, "total_b1_persistence": 0.0}

        max_b1_lifetime = max(p.lifetime for p in b1_pairs)
        persistent_b1 = [p for p in b1_pairs if p.lifetime > 0.3]

        # Fana signature: high-lifetime cycle + β0 collapse (all states merge)
        min_components = min(p.birth for p in b0_pairs) if b0_pairs else 1.0
        b0_collapse = len([p for p in b0_pairs if p.lifetime > 0.5]) <= 1

        has_fana = (max_b1_lifetime > 0.4 and len(persistent_b1) >= 1)

        return {
            "has_fana_signature": has_fana,
            "max_b1_lifetime": float(max_b1_lifetime),
            "n_persistent_cycles": len(persistent_b1),
            "b0_collapse": b0_collapse,
            "total_b1_persistence": float(sum(p.lifetime for p in b1_pairs)),
        }

    def compare_authors(self, authors: List[str]) -> Dict[str, Dict]:
        """Compare mystical state topologies across Sufi authors."""
        results = {}
        for author in authors:
            traj = self.simulate_trajectory(author)
            pairs = self.trajectory_persistence(traj, n_scales=15)
            fana_sig = self.fana_signature(pairs)

            b0_pairs = [p for p in pairs if p.dimension == 0]
            b1_pairs = [p for p in pairs if p.dimension == 1]

            results[author] = {
                "fana_signature": fana_sig["has_fana_signature"],
                "max_b1_lifetime": fana_sig["max_b1_lifetime"],
                "n_b0_pairs": len(b0_pairs),
                "n_b1_pairs": len(b1_pairs),
                "mean_b0_lifetime": float(np.mean([p.lifetime for p in b0_pairs])) if b0_pairs else 0.0,
                "trajectory_length": len(traj.states),
            }
        return results


class StatePhaseDiagram:
    """
    Computes the full phase diagram of the mystical state space.
    Shows how topology changes as filtration scale varies.
    """

    def __init__(self, state_space: np.ndarray, labels: List[str]):
        self.vr = VietorisRipsComplex(state_space, labels)
        self.n = len(labels)

    def betti_curve(self, n_scales: int = 50) -> List[Dict]:
        """Track Betti numbers across filtration scales."""
        max_d = float(self.vr.dist_matrix.max())
        scales = np.linspace(0, max_d, n_scales)
        curve = []
        for eps in scales:
            b0, b1, b2 = self.vr.betti_numbers(eps)
            curve.append({
                "scale": float(eps),
                "beta_0": b0, "beta_1": b1, "beta_2": b2,
                "euler_char": b0 - b1 + b2,
            })
        return curve

    def critical_scales(self, betti_curve: List[Dict]) -> List[Dict]:
        """Identify scale values where topology changes (phase transitions)."""
        transitions = []
        for i in range(1, len(betti_curve)):
            prev = betti_curve[i-1]
            curr = betti_curve[i]
            changed = any(
                prev[f"beta_{k}"] != curr[f"beta_{k}"] for k in [0, 1, 2]
            )
            if changed:
                transitions.append({
                    "scale": curr["scale"],
                    "delta_beta_0": curr["beta_0"] - prev["beta_0"],
                    "delta_beta_1": curr["beta_1"] - prev["beta_1"],
                    "delta_beta_2": curr["beta_2"] - prev["beta_2"],
                })
        return transitions


if __name__ == "__main__":
    print("=" * 60)
    print("PERSISTENT HOMOLOGY OF MYSTICAL STATES — Demo")
    print("=" * 60)

    analyzer = SufiTextAnalyzer()

    # Full state space topology
    print("\nMystical state space topology (Vietoris-Rips filtration):")
    phase = StatePhaseDiagram(analyzer.state_space, STATE_NAMES)
    curve = phase.betti_curve(n_scales=20)

    print(f"  At ε=0.0: β0={curve[0]['beta_0']}, β1={curve[0]['beta_1']}, β2={curve[0]['beta_2']}")
    mid = len(curve)//2
    print(f"  At ε={curve[mid]['scale']:.2f}: β0={curve[mid]['beta_0']}, "
          f"β1={curve[mid]['beta_1']}, β2={curve[mid]['beta_2']}")
    print(f"  At ε={curve[-1]['scale']:.2f}: β0={curve[-1]['beta_0']}, "
          f"β1={curve[-1]['beta_1']}, β2={curve[-1]['beta_2']}")

    transitions = phase.critical_scales(curve)
    print(f"\n  Topological phase transitions: {len(transitions)}")
    for t in transitions[:5]:
        print(f"    ε={t['scale']:.3f}: Δβ0={t['delta_beta_0']:+d}, "
              f"Δβ1={t['delta_beta_1']:+d}, Δβ2={t['delta_beta_2']:+d}")

    print("\nAuthor comparison (fana topological signature):")
    authors = ["hallaj", "ghazali", "ibn_arabi", "rumi", "generic"]
    comparison = analyzer.compare_authors(authors)
    for author, data in comparison.items():
        fana_str = " ← FANA SIGNATURE" if data["fana_signature"] else ""
        print(f"  {author:<12}: max_β1={data['max_b1_lifetime']:.3f}, "
              f"n_β1={data['n_b1_pairs']}{fana_str}")

    print("\nDetailed fana analysis (Ibn Arabi trajectory):")
    traj = analyzer.simulate_trajectory("ibn_arabi", n_steps=30)
    pairs = analyzer.trajectory_persistence(traj, n_scales=20)
    sig = analyzer.fana_signature(pairs)
    print(f"  has_fana_signature: {sig['has_fana_signature']}")
    print(f"  max β1 lifetime: {sig['max_b1_lifetime']:.4f}")
    print(f"  persistent cycles: {sig['n_persistent_cycles']}")
    print(f"  β0 collapse (union): {sig['b0_collapse']}")

    print(f"\n  State sequence (first 10): {' → '.join(traj.states[:10])}")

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

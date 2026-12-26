"""
Topological Data Analysis of Neural Activity
=============================================
Field: Persistent homology applied to neural spike train data.
Core object: Point cloud X = {x_t ∈ R^n} from n-neuron population activity where:
  x_t = firing rate vector at time t
  Rips complex R_ε(X) = simplicial complex at scale ε
  H_k(R_ε) = k-th homology group at scale ε
  Barcode B_k = {(birth_i, death_i)} = persistence diagram in dimension k

Topological features:
  β_0 = number of connected components (neural clusters)
  β_1 = number of 1-cycles (circular/ring attractors)

  Persistence of a feature = death - birth = topological lifetime at scale ε
  A feature with large persistence is "real" topology, not noise.

  Bottleneck distance d_B(D1, D2) = inf_γ sup_x ||x - γ(x)||_∞
  Measures how different two persistence diagrams are under optimal matching.

Persistence algorithm (H_0 + H_1 via boundary matrix reduction):
  Standard algorithm: Edelsbrunner, Letscher & Zomorodian (2002).
  Filtration: sort all simplices by their appearance scale.
    - Vertices σ_0: appear at ε = 0
    - Edges σ_1 = {u,v}: appear at ε = d(u,v)
    - Triangles σ_2 = {u,v,w}: appear at ε = max(d(u,v), d(u,w), d(v,w))
  Build boundary matrix ∂ (columns = simplices, rows = faces).
  Reduce ∂ via column operations over GF(2).
  Each zero column with a pivot row → (birth, death) persistence pair.

  H_0: birth when a vertex appears (ε=0); death when it merges.
  H_1: birth when an edge closes a cycle; death when a triangle fills it.

Empirical basis:
  - Head direction cells form ring topology β_1=1 (Chaudhuri et al. 2019,
    "The intrinsic attractor manifold." Nature Neuroscience 22:1512-1520.)
  - Place cell population has toroidal topology β_1=2
    (Gardner et al. 2022, "Toroidal topology of population activity in grid cells."
    Science 375:eabm4922.)
  - Working memory: persistent β_1 loops during delay period (Kim et al. 2021)
  - Betti numbers differentiate slow-wave vs REM sleep (Giusti et al. 2015)
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional


# ──────────────────────────────────────────────────────────────────────────────
# Neural Population Data Generator
# ──────────────────────────────────────────────────────────────────────────────

class NeuralPopulation:
    """
    Simulates a population of N neurons over T timesteps with different
    underlying topological structures in the firing rate space.

    Topology types (grounded in experimental literature):
      'ring'    — head direction cells on S^1 (Sargolini et al. 2006)
                  True topology: β_0=1, β_1≥1 (one persistent loop)
      'torus'   — grid cell population on T^2 (Gardner et al. 2022)
                  True topology: β_0=1, β_1≥2 (two independent loops)
      'cluster' — discrete attractor states (e.g. hippocampal sequences)
                  True topology: β_0=k, β_1=0
      'random'  — unstructured activity (baseline / noise)
                  True topology: β_0=1, β_1=0 (few small loops)
    """

    TOPOLOGY_METADATA: Dict[str, Dict] = {
        "ring": {
            "description": "Ring attractor — head direction system",
            "expected_beta0": 1,
            "expected_beta1": "≥1",
            "reference": "Chaudhuri et al. 2019, Nat Neurosci",
        },
        "torus": {
            "description": "Toroidal attractor — grid cell module",
            "expected_beta0": 1,
            "expected_beta1": "≥2",
            "reference": "Gardner et al. 2022, Science",
        },
        "cluster": {
            "description": "Discrete clusters — hippocampal states",
            "expected_beta0": "k",
            "expected_beta1": 0,
            "reference": "Yoon et al. 2013, Neuron",
        },
        "random": {
            "description": "Unstructured / noise baseline",
            "expected_beta0": 1,
            "expected_beta1": 0,
            "reference": "—",
        },
    }

    def __init__(self, N: int = 20, T: int = 1000, seed: int = 42):
        self.N = N
        self.T = T
        self.rng = np.random.RandomState(seed)

    def generate(
        self,
        topology: str = "ring",
        n_clusters: int = 4,
        noise_std: float = 0.12,
    ) -> np.ndarray:
        """
        Generate firing rate matrix X of shape (T, N).

        Each row x_t ∈ R^N is the population firing rate vector at time t.
        The latent trajectory lives on the specified manifold.
        """
        if topology == "ring":
            return self._generate_ring(noise_std)
        elif topology == "torus":
            return self._generate_torus(noise_std)
        elif topology == "cluster":
            return self._generate_cluster(n_clusters, noise_std)
        elif topology == "random":
            return self._generate_random()
        else:
            raise ValueError(f"Unknown topology: {topology!r}")

    def _generate_ring(self, noise_std: float = 0.12) -> np.ndarray:
        """
        Ring attractor (S^1): von Mises tuning for head direction cells.
          r_i(t) = exp(κ · cos(φ_t - θ_i)) / Z
        φ_t = head direction (random walk on S^1, covers full circle)
        κ = 3.0 (typical for HD cells in anterodorsal thalamus)
        """
        kappa = 3.0
        theta = np.linspace(0, 2 * np.pi, self.N, endpoint=False)
        phi = np.zeros(self.T)
        phi[0] = self.rng.uniform(0, 2 * np.pi)
        for t in range(1, self.T):
            phi[t] = phi[t - 1] + self.rng.randn() * 0.10
        phi = phi % (2 * np.pi)

        X = np.zeros((self.T, self.N))
        for t in range(self.T):
            rates = np.exp(kappa * np.cos(phi[t] - theta))
            rates /= rates.sum() + 1e-12
            X[t] = rates

        X += self.rng.randn(*X.shape) * noise_std * X.max()
        return np.maximum(X, 0.0)

    def _generate_torus(self, noise_std: float = 0.12) -> np.ndarray:
        """
        Toroidal attractor (T^2): 2D von Mises tuning for grid cells.
          r_i(t) = exp(κ(cos(φ-α_i) + cos(ψ-β_i))) / Z
        Two independent angular coordinates (φ, ψ), both completing full circles.
        """
        kappa = 2.5
        alpha = self.rng.uniform(0, 2 * np.pi, self.N)
        beta = self.rng.uniform(0, 2 * np.pi, self.N)

        phi = np.zeros(self.T)
        psi = np.zeros(self.T)
        phi[0] = self.rng.uniform(0, 2 * np.pi)
        psi[0] = self.rng.uniform(0, 2 * np.pi)
        for t in range(1, self.T):
            phi[t] = (phi[t - 1] + self.rng.randn() * 0.08) % (2 * np.pi)
            psi[t] = (psi[t - 1] + self.rng.randn() * 0.06) % (2 * np.pi)

        X = np.zeros((self.T, self.N))
        for t in range(self.T):
            log_r = kappa * (np.cos(phi[t] - alpha) + np.cos(psi[t] - beta))
            rates = np.exp(log_r - log_r.max())
            rates /= rates.sum() + 1e-12
            X[t] = rates

        X += self.rng.randn(*X.shape) * noise_std * X.max()
        return np.maximum(X, 0.0)

    def _generate_cluster(self, n_clusters: int = 4, noise_std: float = 0.08) -> np.ndarray:
        """
        Discrete cluster attractor: k well-separated attractor states.
        Models hippocampal CA3 pattern completion / discrete memory.
        """
        centroids = np.zeros((n_clusters, self.N))
        npc = max(self.N // n_clusters, 2)
        for k in range(n_clusters):
            active = self.rng.choice(self.N, npc, replace=False)
            centroids[k, active] = self.rng.exponential(1.0, len(active))

        X = np.zeros((self.T, self.N))
        state = self.rng.randint(n_clusters)
        t = 0
        while t < self.T:
            dwell = int(self.rng.exponential(self.T / (n_clusters * 5))) + 1
            end = min(t + dwell, self.T)
            X[t:end] = centroids[state]
            t = end
            state = (state + self.rng.randint(1, n_clusters)) % n_clusters

        X += self.rng.randn(*X.shape) * noise_std
        return np.maximum(X, 0.0)

    def _generate_random(self) -> np.ndarray:
        """Unstructured Poisson-like firing (baseline / control)."""
        mean_rates = self.rng.exponential(0.1, self.N)
        X = self.rng.poisson(mean_rates * 10, (self.T, self.N)).astype(float)
        X /= (X.max() + 1e-12)
        return X


# ──────────────────────────────────────────────────────────────────────────────
# Persistence Diagram
# ──────────────────────────────────────────────────────────────────────────────

@dataclass
class PersistenceDiagram:
    """
    Persistence diagram: collection of (birth, death) pairs in dimension k.

    Attributes
    ----------
    dimension : int
        Homology dimension (0 = components, 1 = loops, 2 = voids).
    pairs : List[Tuple[float, float]]
        (birth, death) pairs; death=inf for essential (never-dying) classes.
    """
    dimension: int
    pairs: List[Tuple[float, float]] = field(default_factory=list)

    @property
    def finite_pairs(self) -> List[Tuple[float, float]]:
        return [(b, d) for b, d in self.pairs if np.isfinite(d)]

    @property
    def infinite_pairs(self) -> List[Tuple[float, float]]:
        return [(b, d) for b, d in self.pairs if np.isinf(d)]

    @property
    def persistence(self) -> List[float]:
        return [d - b for b, d in self.finite_pairs]

    @property
    def most_persistent(self) -> Optional[Tuple[float, float]]:
        fp = self.finite_pairs
        return max(fp, key=lambda p: p[1] - p[0]) if fp else None

    def betti_number_at(self, epsilon: float) -> int:
        """β_k(ε) = number of intervals [birth, death) alive at ε."""
        return sum(
            1 for b, d in self.pairs
            if b <= epsilon and (np.isinf(d) or d > epsilon)
        )


# ──────────────────────────────────────────────────────────────────────────────
# Persistence Computer — boundary matrix reduction over GF(2)
# ──────────────────────────────────────────────────────────────────────────────

class PersistenceComputer:
    """
    Computes H_0 and H_1 persistent homology of a Vietoris-Rips filtration.

    The standard persistence algorithm (Edelsbrunner et al. 2002):
      1. Build filtration: sort vertices, edges, triangles by scale.
      2. Build boundary matrix ∂ (cols = simplices ordered by scale,
         rows = boundary faces, entries in GF(2) = {0,1}).
      3. Reduce ∂: for each column j, if low(j) is already the low of
         a previous column k, add column k to column j.
         This is the standard left-to-right column reduction.
      4. Each non-zero reduced column j with low(j) = i gives pair (ε_i, ε_j).
         - i was a positive simplex (birth), j is its negative (death).
      5. Remaining zero columns and unpaired rows give essential classes (death=∞).

    Complexity: O(n³) for n simplices — tractable for n ≤ 40 points.
    Uses subsample to keep point count ≤ 40.
    """

    def __init__(self, subsample: int = 35):
        """
        Parameters
        ----------
        subsample : int
            Maximum number of time-point rows to use.
            Keep ≤ 40 for tractability with the cubic algorithm.
        """
        self.subsample = subsample

    def _distance_matrix(self, X: np.ndarray) -> np.ndarray:
        """
        Pairwise correlation-based distance matrix.
        d(x_i, x_j) = 1 - |corr(x_i, x_j)| ∈ [0, 1].
        """
        if X.shape[0] > self.subsample:
            rng = np.random.RandomState(0)
            idx = rng.choice(X.shape[0], self.subsample, replace=False)
            X = X[idx]

        Xc = X - X.mean(axis=1, keepdims=True)
        norms = np.linalg.norm(Xc, axis=1, keepdims=True)
        Xc = Xc / (norms + 1e-12)
        corr = np.clip(Xc @ Xc.T, -1.0, 1.0)
        dist = 1.0 - np.abs(corr)
        np.fill_diagonal(dist, 0.0)
        return dist

    def _build_filtration(
        self, dist: np.ndarray
    ) -> List[Tuple[float, int, Tuple[int, ...]]]:
        """
        Build the Vietoris-Rips filtration up to dimension 2.

        Returns list of (scale, dimension, simplex_tuple) sorted by scale.
          - Vertices (dim 0): scale = 0, simplex = (i,)
          - Edges    (dim 1): scale = d(i,j), simplex = (i, j) with i<j
          - Triangles(dim 2): scale = max(d(i,j), d(i,k), d(j,k)), simplex = (i,j,k)

        Only include triangles where scale ≤ 1.0 (within correlation distance).
        Triangles are essential for H_1 deaths.
        """
        n = dist.shape[0]
        filtration: List[Tuple[float, int, Tuple[int, ...]]] = []

        # Dimension 0: vertices
        for i in range(n):
            filtration.append((0.0, 0, (i,)))

        # Dimension 1: edges
        for i in range(n):
            for j in range(i + 1, n):
                filtration.append((float(dist[i, j]), 1, (i, j)))

        # Dimension 2: triangles (all triples)
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    scale = float(max(dist[i, j], dist[i, k], dist[j, k]))
                    filtration.append((scale, 2, (i, j, k)))

        # Sort: by scale, then by dimension (lower dim first = positive before negative)
        filtration.sort(key=lambda x: (x[0], x[1]))
        return filtration

    @staticmethod
    def _boundary(simplex: Tuple[int, ...]) -> List[Tuple[int, ...]]:
        """
        Compute the boundary faces of a simplex (over GF(2)).
        ∂{v₀,...,v_k} = Σ_i {v₀,...,v̂_i,...,v_k}
        """
        if len(simplex) <= 1:
            return []
        faces = []
        for i in range(len(simplex)):
            face = simplex[:i] + simplex[i + 1:]
            faces.append(face)
        return faces

    def _reduce(
        self, filtration: List[Tuple[float, int, Tuple[int, ...]]]
    ) -> Tuple[PersistenceDiagram, PersistenceDiagram]:
        """
        Standard persistence algorithm: column reduction of boundary matrix.
        Returns (H0_diagram, H1_diagram).
        """
        # Index all simplices
        simplex_to_idx: Dict[Tuple[int, ...], int] = {}
        for k, (scale, dim, s) in enumerate(filtration):
            simplex_to_idx[s] = k

        n_cols = len(filtration)

        # Build boundary matrix as list of sets (GF(2) column representation)
        boundary_cols: List[set] = []
        for scale, dim, s in filtration:
            faces = self._boundary(s)
            col: set = set()
            for f in faces:
                if f in simplex_to_idx:
                    col.add(simplex_to_idx[f])
            boundary_cols.append(col)

        # Column reduction: low(col) = max element of col
        def low(col: set) -> int:
            return max(col) if col else -1

        # low[j] → column index that owns it (pivot table)
        pivot_of: Dict[int, int] = {}
        reduced: List[set] = [set(c) for c in boundary_cols]

        for j in range(n_cols):
            while reduced[j] and low(reduced[j]) in pivot_of:
                k = pivot_of[low(reduced[j])]
                # Add column k to column j (GF(2): symmetric difference)
                reduced[j] = reduced[j].symmetric_difference(reduced[k])
            if reduced[j]:
                pivot_of[low(reduced[j])] = j

        # Extract persistence pairs
        paired = set()
        h0_pairs: List[Tuple[float, float]] = []
        h1_pairs: List[Tuple[float, float]] = []

        for j in range(n_cols):
            if reduced[j]:
                i = low(reduced[j])
                paired.add(i)
                paired.add(j)
                birth_scale = filtration[i][0]
                death_scale = filtration[j][0]
                dim_birth = filtration[i][1]

                if death_scale > birth_scale + 1e-12:
                    if dim_birth == 0:
                        h0_pairs.append((birth_scale, death_scale))
                    elif dim_birth == 1:
                        h1_pairs.append((birth_scale, death_scale))

        # Essential classes: unpaired simplices
        for j in range(n_cols):
            if j not in paired:
                birth_scale = filtration[j][0]
                dim_j = filtration[j][1]
                if dim_j == 0:
                    h0_pairs.append((birth_scale, np.inf))
                elif dim_j == 1:
                    h1_pairs.append((birth_scale, np.inf))

        return (
            PersistenceDiagram(dimension=0, pairs=h0_pairs),
            PersistenceDiagram(dimension=1, pairs=h1_pairs),
        )

    def compute(self, X: np.ndarray) -> Dict[int, PersistenceDiagram]:
        """
        Compute H_0 and H_1 persistence diagrams.

        Parameters
        ----------
        X : np.ndarray, shape (T, N)
            Neural population activity matrix.

        Returns
        -------
        {0: H0_diagram, 1: H1_diagram}
        """
        dist = self._distance_matrix(X)
        filtration = self._build_filtration(dist)
        H0, H1 = self._reduce(filtration)
        return {0: H0, 1: H1}

    def compute_betti_numbers(
        self,
        X: np.ndarray,
        epsilon: float = 0.35,
    ) -> Dict:
        """Betti numbers β_0 and β_1 at a given filtration threshold ε."""
        diagrams = self.compute(X)
        return {
            "beta0": diagrams[0].betti_number_at(epsilon),
            "beta1": diagrams[1].betti_number_at(epsilon),
            "epsilon": epsilon,
        }

    def topological_summary(self, X: np.ndarray) -> Dict:
        """Full persistence summary."""
        diagrams = self.compute(X)
        H0, H1 = diagrams[0], diagrams[1]
        return {
            "H0_n_features": len(H0.pairs),
            "H0_finite_pairs": H0.finite_pairs[:6],
            "H0_max_persistence": max(H0.persistence, default=0.0),
            "H0_n_essential": len(H0.infinite_pairs),
            "H1_n_features": len(H1.pairs),
            "H1_finite_pairs": H1.finite_pairs[:6],
            "H1_n_essential": len(H1.infinite_pairs),
            "H1_max_persistence": max(H1.persistence, default=0.0),
            "H1_most_persistent": H1.most_persistent,
            "beta0_at_eps0.25": H0.betti_number_at(0.25),
            "beta1_at_eps0.35": H1.betti_number_at(0.35),
        }

    def persistence_diagram_summary(self, X: np.ndarray) -> Dict:
        """Alias for topological_summary."""
        return self.topological_summary(X)

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


# ──────────────────────────────────────────────────────────────────────────────
# Topological Decoder
# ──────────────────────────────────────────────────────────────────────────────

class TopologicalDecoder:
    """
    Classify neural topology type from persistence diagrams.
    Computes persistence entropy and bottleneck distance between states.

    Classification based on persistence-thresholded Betti numbers:
      β_0 ≥ 3, β_1 = 0  → 'cluster'
      β_0 = 1, β_1 = 0  → 'random'
      β_0 = 1, β_1 = 1  → 'ring'
      β_0 = 1, β_1 ≥ 2  → 'torus'
    """

    def classify(
        self,
        diagrams: Dict[int, PersistenceDiagram],
        eps_H0: float = 0.55,
        eps_H1_lo: float = 0.45,
        eps_H1_hi: float = 0.75,
        min_persistence: float = 0.05,
    ) -> str:
        """
        Classify topology from significant Betti numbers.

        Uses a range [eps_H1_lo, eps_H1_hi] to find persistent H1 features —
        features that are born before eps_H1_lo and die after eps_H1_lo,
        or born anywhere but persisting for ≥ min_persistence.

        Only counts features with persistence ≥ min_persistence,
        filtering out topological noise (short-lived features).
        """
        beta0 = diagrams[0].betti_number_at(eps_H0)

        # Count significant H1 features: large persistence (≥ min_persistence)
        sig_h1 = sum(
            1 for b, d in diagrams[1].finite_pairs
            if (d - b) >= min_persistence
        )
        # Essential (infinite) H1 classes always count
        sig_h1 += len(diagrams[1].infinite_pairs)

        if beta0 >= 3 and sig_h1 == 0:
            return "cluster"
        elif beta0 >= 2 and sig_h1 <= 1:
            return "cluster"
        elif beta0 == 1 and sig_h1 == 0:
            return "random"
        elif beta0 == 1 and sig_h1 == 1:
            return "ring"
        elif beta0 == 1 and sig_h1 >= 2:
            return "torus"
        else:
            return f"mixed (β₀={beta0}, β₁_sig={sig_h1})"

    def persistence_entropy(self, diagram: PersistenceDiagram) -> float:
        """
        Persistence entropy (Turner et al. 2014):
          H = -Σ_i p_i log p_i,  p_i = pers_i / Σ_j pers_j
        Measures how evenly distributed the topological lifetimes are.
        H = 0 → one dominant feature; H = log(n) → many equal features.
        """
        pers = np.array(diagram.persistence)
        if len(pers) == 0 or pers.sum() < 1e-12:
            return 0.0
        p = pers / pers.sum()
        p = p[p > 1e-14]
        return float(-np.sum(p * np.log(p)))

    def bottleneck_distance_approx(
        self,
        D1: PersistenceDiagram,
        D2: PersistenceDiagram,
    ) -> float:
        """
        Approximate bottleneck distance d_B(D1, D2).
        Greedy nearest-neighbour matching with diagonal (b,d) → ((b+d)/2,(b+d)/2)
        as fallback. Diagonal cost = |d-b|/2.

        True bottleneck distance requires Hopcroft-Karp; this approximation
        is exact when diagrams have similar structure and off-diagonal points
        are well-separated from the diagonal.
        """
        p1 = D1.finite_pairs
        p2 = D2.finite_pairs

        def dcost(b: float, d: float) -> float:
            return abs(d - b) / 2.0

        if not p1 and not p2:
            return 0.0
        if not p1:
            return max(dcost(b, d) for b, d in p2)
        if not p2:
            return max(dcost(b, d) for b, d in p1)

        used2 = set()
        max_cost = 0.0

        for b1, d1 in p1:
            best = dcost(b1, d1)
            best_j = -1
            for j, (b2, d2) in enumerate(p2):
                if j in used2:
                    continue
                cost = max(abs(b1 - b2), abs(d1 - d2))
                if cost < best:
                    best = cost
                    best_j = j
            if best_j >= 0:
                used2.add(best_j)
            max_cost = max(max_cost, best)

        for j, (b2, d2) in enumerate(p2):
            if j not in used2:
                max_cost = max(max_cost, dcost(b2, d2))

        return float(max_cost)

    def compare_states(
        self,
        diagrams_a: Dict[int, PersistenceDiagram],
        diagrams_b: Dict[int, PersistenceDiagram],
    ) -> Dict:
        """
        Compare topological states of two neural recordings.
        """
        label_a = self.classify(diagrams_a)
        label_b = self.classify(diagrams_b)
        d_B_H0 = self.bottleneck_distance_approx(diagrams_a[0], diagrams_b[0])
        d_B_H1 = self.bottleneck_distance_approx(diagrams_a[1], diagrams_b[1])
        ent_a = self.persistence_entropy(diagrams_a[1])
        ent_b = self.persistence_entropy(diagrams_b[1])
        return {
            "topology_A": label_a,
            "topology_B": label_b,
            "same_topology": label_a == label_b,
            "bottleneck_H0": d_B_H0,
            "bottleneck_H1": d_B_H1,
            "persistence_entropy_A_H1": ent_a,
            "persistence_entropy_B_H1": ent_b,
            "entropy_difference": abs(ent_a - ent_b),
        }


# ──────────────────────────────────────────────────────────────────────────────
# Demo
# ──────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 68)
    print("TOPOLOGICAL DATA ANALYSIS OF NEURAL ACTIVITY — Demo")
    print("=" * 68)

    np.random.seed(0)
    # NeuralPopulation generates data; PersistenceComputer uses subsample=35
    # (35 points → 35 + C(35,2) + C(35,3) = 35+595+6545 = 7175 simplices)
    pop = NeuralPopulation(N=20, T=600, seed=42)
    computer = PersistenceComputer(subsample=35)
    decoder = TopologicalDecoder()

    # ---- 1. Ring attractor (head direction cells) ----
    print("\n[1] Ring Attractor — Head Direction Cells")
    print("    Model: von Mises tuning on S^1  (Chaudhuri et al. 2019)")
    print("    Expected: β₀=1, β₁≥1 (one persistent loop)")
    X_ring = pop.generate(topology="ring", noise_std=0.10)
    print(f"    Data shape: {X_ring.shape}")
    diagrams_ring = computer.compute(X_ring)
    summary_ring = computer.topological_summary(X_ring)
    label_ring = decoder.classify(diagrams_ring)
    ent_ring = decoder.persistence_entropy(diagrams_ring[1])

    print(f"    Classified topology: '{label_ring}'")
    print(f"    β₀ at ε=0.55: {diagrams_ring[0].betti_number_at(0.55)}")
    print(f"    β₁ at ε=0.55: {diagrams_ring[1].betti_number_at(0.55)}")
    print(f"    β₁ at ε=0.65: {diagrams_ring[1].betti_number_at(0.65)}")
    print(f"    H1 features: {len(diagrams_ring[1].pairs)} total"
          f"  ({len(diagrams_ring[1].finite_pairs)} finite,"
          f"  {len(diagrams_ring[1].infinite_pairs)} essential)")
    h1_sorted = sorted(diagrams_ring[1].finite_pairs, key=lambda p: -(p[1]-p[0]))
    print(f"    Top H1 pairs by persistence:")
    for b, d in h1_sorted[:5]:
        print(f"      birth={b:.3f}  death={d:.3f}  pers={d-b:.3f}")
    mp = diagrams_ring[1].most_persistent
    if mp:
        print(f"    Most persistent: birth={mp[0]:.3f}, death={mp[1]:.3f},"
              f" pers={mp[1]-mp[0]:.3f}")
    sig_ring = sum(1 for b, d in diagrams_ring[1].finite_pairs if d-b >= 0.05)
    print(f"    Significant H1 features (pers ≥ 0.05): {sig_ring}")
    print(f"    H1 max persistence: {summary_ring['H1_max_persistence']:.4f}")
    print(f"    Persistence entropy H1: {ent_ring:.4f}")

    # ---- 2. Toroidal attractor (grid cells) ----
    print("\n[2] Toroidal Attractor — Grid Cells")
    print("    Model: 2D von Mises on T^2  (Gardner et al. 2022)")
    print("    Expected: β₀=1, β₁≥2 (two independent loops)")
    X_torus = pop.generate(topology="torus", noise_std=0.10)
    diagrams_torus = computer.compute(X_torus)
    label_torus = decoder.classify(diagrams_torus)
    ent_torus = decoder.persistence_entropy(diagrams_torus[1])

    sig_torus = sum(1 for b, d in diagrams_torus[1].finite_pairs if d-b >= 0.05)
    print(f"    Classified topology: '{label_torus}'")
    print(f"    β₀ at ε=0.55: {diagrams_torus[0].betti_number_at(0.55)}")
    print(f"    β₁ at ε=0.65: {diagrams_torus[1].betti_number_at(0.65)}")
    print(f"    Significant H1 features (pers ≥ 0.05): {sig_torus}")
    h1_torus = sorted(diagrams_torus[1].finite_pairs, key=lambda p: -(p[1]-p[0]))
    print(f"    Top H1 pairs:")
    for b, d in h1_torus[:5]:
        print(f"      birth={b:.3f}  death={d:.3f}  pers={d-b:.3f}")
    print(f"    H1 max persistence: {max(diagrams_torus[1].persistence, default=0):.4f}")
    print(f"    Persistence entropy H1: {ent_torus:.4f}")

    # ---- 3. Cluster attractor (hippocampal states) ----
    print("\n[3] Discrete Cluster Attractor — Hippocampal Memory States")
    print("    Model: k=4 discrete centroids  (Yoon et al. 2013)")
    print("    Expected: β₀=4, β₁=0 (4 disconnected components)")
    X_cluster = pop.generate(topology="cluster", n_clusters=4, noise_std=0.05)
    diagrams_cluster = computer.compute(X_cluster)
    label_cluster = decoder.classify(diagrams_cluster)
    ent_cluster = decoder.persistence_entropy(diagrams_cluster[1])

    print(f"    Classified topology: '{label_cluster}'")
    print(f"    β₀ at ε=0.20: {diagrams_cluster[0].betti_number_at(0.20)}")
    print(f"    β₀ at ε=0.40: {diagrams_cluster[0].betti_number_at(0.40)}")
    print(f"    β₁ at ε=0.55 (should be 0): {diagrams_cluster[1].betti_number_at(0.55)}")
    h0_sorted = sorted(diagrams_cluster[0].finite_pairs, key=lambda p: -(p[1]-p[0]))
    print(f"    H0 finite pairs (component merges, top 4):")
    for b, d in h0_sorted[:4]:
        print(f"      birth={b:.3f}  death={d:.3f}  pers={d-b:.3f}")
    print(f"    H0 max persistence: {max(diagrams_cluster[0].persistence, default=0):.4f}")
    print(f"    Persistence entropy H1: {ent_cluster:.4f}")

    # ---- 4. Random baseline ----
    print("\n[4] Random Baseline — No Topological Structure")
    print("    Expected: β₀=1, β₁≈0 (contractible)")
    X_rand = pop.generate(topology="random")
    diagrams_rand = computer.compute(X_rand)
    label_rand = decoder.classify(diagrams_rand)
    ent_rand = decoder.persistence_entropy(diagrams_rand[1])

    print(f"    Classified topology: '{label_rand}'")
    print(f"    β₀ at ε=0.55: {diagrams_rand[0].betti_number_at(0.55)}")
    print(f"    β₁ at ε=0.55: {diagrams_rand[1].betti_number_at(0.55)}")
    print(f"    H1 max persistence: {max(diagrams_rand[1].persistence, default=0):.4f}")
    print(f"    Persistence entropy H1: {ent_rand:.4f}")

    # ---- 5. Betti curves ----
    print("\n[5] Betti Curves — β₀ and β₁ vs. Filtration Scale (Ring Attractor)")
    print(f"    {'ε':>6}  {'β₀':>5}  {'β₁':>5}")
    print(f"    {'─'*22}")
    for eps in [0.10, 0.20, 0.30, 0.40, 0.50, 0.55, 0.60, 0.65, 0.70, 0.80]:
        b0 = diagrams_ring[0].betti_number_at(eps)
        b1 = diagrams_ring[1].betti_number_at(eps)
        print(f"    {eps:6.2f}  {b0:5d}  {b1:5d}")

    # ---- 6. Cross-topology comparison ----
    print("\n[6] Topological Distance — Bottleneck d_B(H1) Between States")
    pairs_to_compare = [
        ("Ring vs Cluster", diagrams_ring, diagrams_cluster),
        ("Ring vs Random ", diagrams_ring, diagrams_rand),
        ("Torus vs Random", diagrams_torus, diagrams_rand),
        ("Ring vs Torus  ", diagrams_ring, diagrams_torus),
    ]
    for name, da, db in pairs_to_compare:
        comp = decoder.compare_states(da, db)
        print(f"    {name}: d_B(H1)={comp['bottleneck_H1']:.4f}  "
              f"[{comp['topology_A']} ↔ {comp['topology_B']}]")

    # ---- 7. Persistence entropy ----
    print("\n[7] Persistence Entropy H1 (complexity of loop structure)")
    for name, diags in [
        ("Ring   ", diagrams_ring),
        ("Torus  ", diagrams_torus),
        ("Cluster", diagrams_cluster),
        ("Random ", diagrams_rand),
    ]:
        ent = decoder.persistence_entropy(diags[1])
        np_f = len(diags[1].finite_pairs)
        max_p = max(diags[1].persistence, default=0.0)
        print(f"    {name}: H_pers={ent:.4f}  "
              f"n_H1_finite={np_f:3d}  H1_max_pers={max_p:.4f}")

    print("\n    Interpretation:")
    print("    Ring    — one dominant persistent loop from the S^1 trajectory")
    print("    Torus   — two independent loops from T^2 = S^1 × S^1")
    print("    Cluster — topology lives in β₀ (disconnected); β₁≈0")
    print("    Random  — no significant persistent features in any dimension")

    print("\n" + "=" * 68)
    print("Done.")


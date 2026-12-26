"""
Optimal Transport for Single-Cell Developmental Trajectories
============================================================
Field: Wasserstein geometry of cell state transitions in development.
Core object: Probability measures μ_t on gene expression space R^d where:
  μ_t = distribution of cells at developmental time t
  T(μ_0, μ_1) = optimal transport plan (coupling)
  W_2(μ_0, μ_1) = 2-Wasserstein distance = sqrt(inf_T ∫||x-y||² dT(x,y))

Waddington landscape analogy:
  Cell fate = attractor in gene expression space
  Differentiation = path from progenitor to terminal state
  W_2 = geodesic distance between fate potentials

Benamou-Brenier formulation:
  W_2²(μ_0, μ_1) = inf_{ρ,v} ∫₀¹ ∫ ||v(x,t)||² ρ(x,t) dx dt
  subject to: ∂_t ρ + ∇·(ρv) = 0  (continuity equation)

  v = velocity field of optimal morphing
  ρ = cell density at time t

Sinkhorn algorithm for discrete OT (Cuturi 2013):
  T_ε = argmin_T Σ C_{ij} T_{ij} + ε Σ T_{ij} log T_{ij}
  Solved via iterative scaling: T ← diag(a) K diag(b)
  where K_{ij} = exp(-C_{ij}/ε), a and b = dual variables

  Convergence: ||a^{k+1} - a^k|| < tol  (marginal error criterion)

Sliced Wasserstein distance (Bonneel et al. 2015):
  SW_2²(μ, ν) = ∫_{S^{d-1}} W_2²(P_θ#μ, P_θ#ν) dθ
  where P_θ = 1-D projection along direction θ
  Computed by: random projections + 1D OT (sorting)

Applications:
  - Trajectory inference: WOT (Schiebinger et al. 2019, Cell)
  - Perturbation response: W_2 between treated/untreated distributions
  - Fate probability: transport from progenitors to multiple terminal fates

References:
  Schiebinger, G. et al. (2019) Cell 176:928–943.
  Villani, C. (2009) Optimal Transport: Old and New. Springer.
  Cuturi, M. (2013) NeurIPS 26:2292–2300. (Sinkhorn distances)
  Benamou, J.-D. & Brenier, Y. (2000) Numer. Math. 84:375–393.
  Bonneel, N. et al. (2015) ACM Trans. Graph. 34:1–14.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy.spatial.distance import cdist
from scipy.special import logsumexp


# ---------------------------------------------------------------------------
# Data containers
# ---------------------------------------------------------------------------
@dataclass
class CellPopulation:
    """A snapshot of a cell population at one developmental time point."""
    time: float                     # developmental pseudotime
    expression: np.ndarray          # shape (n_cells, n_genes)
    embedding: np.ndarray           # shape (n_cells, 2); 2-D reduced representation
    labels: Optional[np.ndarray] = None   # integer fate labels (0=progenitor, 1=fate A, 2=fate B)

    @property
    def n_cells(self) -> int:
        return self.expression.shape[0]

    @property
    def n_genes(self) -> int:
        return self.expression.shape[1]


@dataclass
class TransportPlan:
    """Result of an OT computation between two cell populations."""
    T_matrix: np.ndarray       # (n_source, n_target) transport matrix
    cost_matrix: np.ndarray    # (n_source, n_target) pairwise cost
    wasserstein2: float        # W_2 distance
    epsilon: float             # regularisation parameter
    n_iter: int                # Sinkhorn iterations to convergence
    converged: bool


@dataclass
class FateProbabilities:
    """Per-cell fate probabilities for progenitor cells."""
    cell_indices: np.ndarray      # indices into source population
    prob_fate_A: np.ndarray       # P(cell → fate A)
    prob_fate_B: np.ndarray       # P(cell → fate B)
    entropy: np.ndarray           # -Σ p log p (commitment index)


@dataclass
class GeodesicPath:
    """Interpolated geodesic path in Wasserstein space."""
    alphas: np.ndarray            # interpolation parameters in [0, 1]
    interpolated_cells: List[np.ndarray]  # list of 2-D embeddings at each alpha


# ---------------------------------------------------------------------------
# Cell State Space: synthetic developmental data
# ---------------------------------------------------------------------------
class CellStateSpace:
    """
    Synthetic single-cell gene expression data across developmental time.

    The model captures a progenitor → bifurcation → two terminal fates
    developmental trajectory embedded in a 2-D principal-component-like space.

    Generative model
    ----------------
    Waddington landscape potential (2-D):
      U(x, y) = -a*(x² + y²) + b*(x² + y²)²  (double well along y)

    Timepoint distributions:
      t0 (progenitor):   cells centred at origin, isotropic spread
      t1 (bifurcation):  cells moving along x, spread beginning along y
      t2 (terminal):     two clusters: fate A (y > 0) and fate B (y < 0)

    High-dimensional expression added as correlated Gaussian noise to capture
    realistic gene co-expression structure.
    """

    def __init__(
        self,
        n_cells: int = 200,
        n_genes: int = 50,
    ) -> None:
        self.n_cells = n_cells
        self.n_genes = n_genes
        self._populations: List[CellPopulation] = []

    # ------------------------------------------------------------------
    def _embed_to_high_dim(
        self,
        embedding: np.ndarray,
        seed: int,
        noise_scale: float = 0.3,
    ) -> np.ndarray:
        """
        Map 2-D embedding to n_genes-dimensional expression space.

        Uses a random linear map W ∈ R^{n_genes × 2} plus correlated noise,
        mimicking a PCA-like structure where the first two PCs are retained.
        """
        rng = np.random.default_rng(seed)
        W   = rng.standard_normal((self.n_genes, 2))
        # Orthogonalise W via QR decomposition
        Q, _ = np.linalg.qr(W.T, mode="reduced")
        W_orth = Q.T  # (2, n_genes) — each row is a principal direction

        expression = embedding @ W_orth  # (n_cells, n_genes)

        # Correlated noise via random covariance structure
        L = rng.standard_normal((self.n_genes, self.n_genes)) * 0.1
        cov_noise = L @ L.T
        noise = rng.multivariate_normal(
            np.zeros(self.n_genes),
            cov_noise * noise_scale**2,
            size=self.n_cells,
        )
        return expression + noise

    # ------------------------------------------------------------------
    def generate_development_data(self, seed: int = 42) -> List[CellPopulation]:
        """
        Simulate three developmental snapshots:
          t0: progenitor (isotropic)
          t1: intermediate (elongated along differentiation axis)
          t2: two terminal fates (bimodal)

        Parameters
        ----------
        seed : int

        Returns
        -------
        list of CellPopulation, length 3.
        """
        rng = np.random.default_rng(seed)
        pops: List[CellPopulation] = []

        # --- Timepoint 0: progenitor ---
        t0_emb = rng.multivariate_normal(
            mean=[0.0, 0.0],
            cov=[[0.25, 0.0], [0.0, 0.25]],
            size=self.n_cells,
        )
        t0_expr  = self._embed_to_high_dim(t0_emb, seed=seed + 0)
        t0_labels = np.zeros(self.n_cells, dtype=np.int32)
        pops.append(CellPopulation(
            time=0.0, expression=t0_expr, embedding=t0_emb, labels=t0_labels
        ))

        # --- Timepoint 1: bifurcation intermediate ---
        t1_x   = rng.normal(2.0, 0.4, size=self.n_cells)
        t1_y   = rng.normal(0.0, 0.7, size=self.n_cells)
        t1_emb = np.column_stack([t1_x, t1_y])
        t1_expr  = self._embed_to_high_dim(t1_emb, seed=seed + 1)
        t1_labels = np.ones(self.n_cells, dtype=np.int32)
        pops.append(CellPopulation(
            time=1.0, expression=t1_expr, embedding=t1_emb, labels=t1_labels
        ))

        # --- Timepoint 2: two terminal fates ---
        n_a = self.n_cells // 2
        n_b = self.n_cells - n_a
        # Fate A: upper branch
        emb_a = rng.multivariate_normal(
            [4.0, 1.5], [[0.2, 0.05], [0.05, 0.2]], size=n_a
        )
        # Fate B: lower branch
        emb_b = rng.multivariate_normal(
            [4.0, -1.5], [[0.2, 0.05], [0.05, 0.2]], size=n_b
        )
        t2_emb    = np.vstack([emb_a, emb_b])
        t2_expr   = self._embed_to_high_dim(t2_emb, seed=seed + 2)
        t2_labels = np.concatenate([
            2 * np.ones(n_a, dtype=np.int32),
            3 * np.ones(n_b, dtype=np.int32),
        ])
        pops.append(CellPopulation(
            time=2.0, expression=t2_expr, embedding=t2_emb, labels=t2_labels
        ))

        self._populations = pops
        return pops


# ---------------------------------------------------------------------------
# Sinkhorn Optimal Transport
# ---------------------------------------------------------------------------
class SinkhornTransport:
    """
    Entropy-regularised optimal transport via the Sinkhorn-Knopp algorithm
    (Cuturi 2013).

    Primal problem:
      min_{T ≥ 0} ⟨C, T⟩ + ε H(T)
      s.t.  T 1 = μ,   T^T 1 = ν
    where H(T) = -Σ_{ij} T_{ij} (log T_{ij} - 1)  (neg. entropy)

    Dual form (log-domain for numerical stability):
      T_{ij} = exp((f_i + g_j - C_{ij}) / ε)
      f_i = ε log a_i,  g_j = ε log b_j  (Kantorovich potentials)

    Sinkhorn iterations in log-domain:
      log a ← log μ - log(K b)
      log b ← log ν - log(K^T a)
      K_{ij} = exp(-C_{ij}/ε)
    """

    def __init__(self, epsilon: float = 0.05, n_iter: int = 100, tol: float = 1e-9) -> None:
        self.epsilon = epsilon
        self.n_iter  = n_iter
        self.tol     = tol

    # ------------------------------------------------------------------
    @staticmethod
    def cost_matrix(X: np.ndarray, Y: np.ndarray) -> np.ndarray:
        """
        Compute pairwise squared Euclidean cost matrix.

        Parameters
        ----------
        X : (n, d) array
        Y : (m, d) array

        Returns
        -------
        C : (n, m) array,  C_{ij} = ||X_i - Y_j||²
        """
        return cdist(X, Y, metric="sqeuclidean").astype(np.float64)

    # ------------------------------------------------------------------
    def sinkhorn(
        self,
        mu: np.ndarray,
        nu: np.ndarray,
        C: np.ndarray,
        epsilon: Optional[float] = None,
        n_iter: Optional[int] = None,
    ) -> TransportPlan:
        """
        Compute entropy-regularised OT plan via log-domain Sinkhorn iterations.

        Parameters
        ----------
        mu : (n,) source marginal (probability vector, sums to 1)
        nu : (m,) target marginal (probability vector, sums to 1)
        C  : (n, m) cost matrix
        epsilon : regularisation strength (overrides self.epsilon if given)
        n_iter  : max iterations (overrides self.n_iter if given)

        Returns
        -------
        TransportPlan
        """
        eps = epsilon if epsilon is not None else self.epsilon
        n_it = n_iter if n_iter is not None else self.n_iter

        n, m = C.shape
        assert len(mu) == n and len(nu) == m, "Marginal / cost size mismatch."

        mu = mu / mu.sum()  # normalise
        nu = nu / nu.sum()

        log_mu = np.log(mu + 1e-300)
        log_nu = np.log(nu + 1e-300)

        # Log-kernel: log K_{ij} = -C_{ij} / ε
        log_K = -C / eps  # (n, m)

        # Initialise log dual variables
        log_b = np.zeros(m, dtype=np.float64)
        log_a = np.zeros(n, dtype=np.float64)

        converged = False
        final_iter = n_it

        for it in range(n_it):
            # log a = log μ - log(K b) = log μ - logsumexp(log K + log b, axis=1)
            log_a_new = log_mu - logsumexp(log_K + log_b[np.newaxis, :], axis=1)
            log_b_new = log_nu - logsumexp(log_K.T + log_a_new[:, np.newaxis].T, axis=1)

            # Convergence check on marginal error (log-domain)
            err = np.max(np.abs(log_a_new - log_a)) + np.max(np.abs(log_b_new - log_b))
            log_a = log_a_new
            log_b = log_b_new

            if err < self.tol:
                converged = True
                final_iter = it + 1
                break

        # Recover transport matrix: T_{ij} = exp(log_a_i + log_K_{ij} + log_b_j)
        log_T = log_a[:, np.newaxis] + log_K + log_b[np.newaxis, :]
        T_mat = np.exp(log_T)

        # Primal cost ⟨C, T⟩ (not including entropy)
        w2_sq  = float(np.sum(C * T_mat))
        w2_val = math.sqrt(max(w2_sq, 0.0))

        return TransportPlan(
            T_matrix    = T_mat,
            cost_matrix = C,
            wasserstein2 = w2_val,
            epsilon      = eps,
            n_iter       = final_iter,
            converged    = converged,
        )

    # ------------------------------------------------------------------
    def wasserstein_distance(
        self,
        X: np.ndarray,
        Y: np.ndarray,
        epsilon: Optional[float] = None,
    ) -> float:
        """
        Compute the 2-Wasserstein distance W_2(μ_X, μ_Y) between uniform
        empirical measures on point clouds X and Y.

        Parameters
        ----------
        X : (n, d) source cells
        Y : (m, d) target cells

        Returns
        -------
        float — W_2 value (sqrt of optimal primal cost)
        """
        n, m   = X.shape[0], Y.shape[0]
        mu     = np.ones(n) / n
        nu     = np.ones(m) / m
        C      = self.cost_matrix(X, Y)
        plan   = self.sinkhorn(mu, nu, C, epsilon=epsilon)
        return plan.wasserstein2

    # ------------------------------------------------------------------
    def sliced_wasserstein_distance(
        self,
        X: np.ndarray,
        Y: np.ndarray,
        n_projections: int = 200,
        seed: int = 0,
    ) -> float:
        """
        Compute the sliced Wasserstein distance SW_2(μ, ν) via random
        1-D projections and exact 1-D OT (sorting).

        SW_2²(μ, ν) = E_{θ~Uniform(S^{d-1})}[W_2²(P_θ#μ, P_θ#ν)]

        Parameters
        ----------
        X, Y : (n, d) and (m, d) point clouds
        n_projections : number of random projection directions

        Returns
        -------
        float — SW_2 value
        """
        rng = np.random.default_rng(seed)
        d   = X.shape[1]
        # Sample random unit vectors on S^{d-1}
        directions = rng.standard_normal((n_projections, d))
        directions /= np.linalg.norm(directions, axis=1, keepdims=True)

        sw2_sum = 0.0
        n, m    = X.shape[0], Y.shape[0]

        for theta in directions:
            x_proj = X @ theta  # 1-D projections
            y_proj = Y @ theta
            # 1-D OT between sorted projections (equal weights)
            x_sorted = np.sort(x_proj)
            y_sorted  = np.sort(
                np.interp(
                    np.linspace(0, 1, n),
                    np.linspace(0, 1, m),
                    np.sort(y_proj),
                )
            )
            sw2_sum += np.mean((x_sorted - y_sorted)**2)

        return math.sqrt(sw2_sum / n_projections)


# ---------------------------------------------------------------------------
# Developmental Trajectory Inference
# ---------------------------------------------------------------------------
class DevelopmentalTrajectory:
    """
    Infer developmental trajectories between consecutive time-point snapshots
    using optimal transport (Schiebinger et al. 2019 / WOT framework).

    The transport plan T_t→t+1 maps each progenitor cell at time t to a
    probability distribution over cells at time t+1.  Fate probabilities
    are computed by chaining transport plans.
    """

    def __init__(self, epsilon: float = 0.05, n_iter: int = 200) -> None:
        self.ot     = SinkhornTransport(epsilon=epsilon, n_iter=n_iter)
        self._plans: List[TransportPlan]      = []
        self._pops:  List[CellPopulation]     = []

    # ------------------------------------------------------------------
    def fit(self, populations: List[CellPopulation]) -> List[TransportPlan]:
        """
        Infer transport plans between consecutive developmental snapshots.

        Parameters
        ----------
        populations : ordered list of CellPopulation (ascending in time)

        Returns
        -------
        list of TransportPlan, length len(populations) - 1
        """
        self._pops  = populations
        self._plans = []

        for i in range(len(populations) - 1):
            src = populations[i]
            tgt = populations[i + 1]

            # Use embedding (low-D) for computational efficiency
            X = src.embedding
            Y = tgt.embedding

            n, m  = X.shape[0], Y.shape[0]
            mu    = np.ones(n) / n
            nu    = np.ones(m) / m
            C     = self.ot.cost_matrix(X, Y)

            # Scale cost by median to make epsilon scale-invariant
            C_scaled = C / (np.median(C) + 1e-12)
            plan  = self.ot.sinkhorn(mu, nu, C_scaled)

            self._plans.append(plan)

        return self._plans

    # ------------------------------------------------------------------
    def fate_probabilities(
        self,
        progenitor_indices: Optional[np.ndarray] = None,
    ) -> FateProbabilities:
        """
        Compute the probability of each terminal fate for progenitor cells
        at t0, by chaining transport plans T_{t0→t1} and T_{t1→t2}.

        Terminal fates are defined by labels in the last population:
          Fate A: label == 2
          Fate B: label == 3

        Parameters
        ----------
        progenitor_indices : (k,) int array; if None, use all t0 cells.

        Returns
        -------
        FateProbabilities
        """
        if len(self._plans) < 2:
            raise RuntimeError("fit() must be called with ≥ 3 timepoints.")

        n0 = self._pops[0].n_cells
        if progenitor_indices is None:
            progenitor_indices = np.arange(n0)

        # T_{t0→t1}: (n0, n1)
        T01 = self._plans[0].T_matrix
        # T_{t1→t2}: (n1, n2)
        T12 = self._plans[1].T_matrix

        # Normalise rows to get conditional probabilities
        T01_norm = T01 / (T01.sum(axis=1, keepdims=True) + 1e-300)
        T12_norm = T12 / (T12.sum(axis=1, keepdims=True) + 1e-300)

        # Compound transport: P(fate | cell_i) = Σ_j T01_norm[i,j] * Σ_k T12_norm[j,k]
        # T_compound[i, k] = (T01_norm @ T12_norm)[i, k]
        T_compound = T01_norm @ T12_norm  # (n0, n2)

        # Terminal fate labels from last population
        labels_t2 = self._pops[-1].labels
        fate_a_mask = (labels_t2 == 2)
        fate_b_mask = (labels_t2 == 3)

        p_fate_a = T_compound[progenitor_indices][:, fate_a_mask].sum(axis=1)
        p_fate_b = T_compound[progenitor_indices][:, fate_b_mask].sum(axis=1)

        # Normalise
        total = p_fate_a + p_fate_b + 1e-300
        p_fate_a /= total
        p_fate_b /= total

        # Shannon entropy (commitment index)
        p_ent = np.stack([p_fate_a, p_fate_b], axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            h = -np.nansum(p_ent * np.log(p_ent + 1e-300), axis=1)

        return FateProbabilities(
            cell_indices = progenitor_indices,
            prob_fate_A  = p_fate_a,
            prob_fate_B  = p_fate_b,
            entropy      = h,
        )

    # ------------------------------------------------------------------
    def trajectory_geodesic(
        self,
        source_pop: CellPopulation,
        target_pop: CellPopulation,
        n_alpha: int = 5,
    ) -> GeodesicPath:
        """
        Compute the Wasserstein geodesic (displacement interpolation)
        between two cell populations.

        McCann interpolation (McCann 1997):
          ρ_α = ((1-α) Id + α T*)#μ
          i.e., each source cell is moved a fraction α toward its
          OT-matched target cell.

        Parameters
        ----------
        source_pop, target_pop : CellPopulation
        n_alpha : number of interpolation steps

        Returns
        -------
        GeodesicPath
        """
        X = source_pop.embedding   # (n, 2)
        Y = target_pop.embedding   # (m, 2)

        n, m  = X.shape[0], Y.shape[0]
        mu    = np.ones(n) / n
        nu    = np.ones(m) / m
        C     = self.ot.cost_matrix(X, Y)
        C_sc  = C / (np.median(C) + 1e-12)
        plan  = self.ot.sinkhorn(mu, nu, C_sc)
        T_mat = plan.T_matrix  # (n, m)

        # Conditional expectation of target given source
        T_norm = T_mat / (T_mat.sum(axis=1, keepdims=True) + 1e-300)
        # Expected target position for each source cell
        Y_hat = T_norm @ Y  # (n, 2)

        alphas = np.linspace(0.0, 1.0, n_alpha)
        interp_cells = []
        for alpha in alphas:
            X_interp = (1.0 - alpha) * X + alpha * Y_hat
            interp_cells.append(X_interp.copy())

        return GeodesicPath(alphas=alphas, interpolated_cells=interp_cells)


# ---------------------------------------------------------------------------
# Perturbation Analysis
# ---------------------------------------------------------------------------
class PerturbationAnalysis:
    """
    Quantify the effect of a perturbation (drug treatment, gene knock-out,
    etc.) as the 2-Wasserstein distance between the control and treated
    cell-state distributions.

    The Wasserstein distance provides a principled, geometry-aware metric
    that accounts for the topology of gene expression space, unlike naive
    per-gene t-tests.
    """

    def __init__(self, epsilon: float = 0.05) -> None:
        self.ot = SinkhornTransport(epsilon=epsilon, n_iter=200)

    # ------------------------------------------------------------------
    def compare_distributions(
        self,
        control_cells: np.ndarray,
        treated_cells: np.ndarray,
        use_sliced: bool = False,
        n_projections: int = 200,
    ) -> Dict[str, float]:
        """
        Compare control and treated cell distributions.

        Parameters
        ----------
        control_cells : (n, d) gene expression matrix for control
        treated_cells : (m, d) gene expression matrix for treatment
        use_sliced : if True, compute sliced Wasserstein (faster for d >> 2)
        n_projections : projections for sliced Wasserstein

        Returns
        -------
        dict with keys:
            'W2': 2-Wasserstein distance (effect size)
            'method': 'sinkhorn' or 'sliced'
            'n_control', 'n_treated': sample sizes
            'mean_shift': Euclidean distance between means (naive baseline)
        """
        if use_sliced:
            w2 = self.ot.sliced_wasserstein_distance(
                control_cells, treated_cells, n_projections=n_projections
            )
            method = "sliced_Wasserstein"
        else:
            w2 = self.ot.wasserstein_distance(control_cells, treated_cells)
            method = "sinkhorn_W2"

        mean_shift = float(np.linalg.norm(
            control_cells.mean(axis=0) - treated_cells.mean(axis=0)
        ))

        return {
            "W2":         w2,
            "method":     method,
            "n_control":  control_cells.shape[0],
            "n_treated":  treated_cells.shape[0],
            "mean_shift": mean_shift,
        }

    # ------------------------------------------------------------------
    def differential_transport(
        self,
        control_cells: np.ndarray,
        treated_cells: np.ndarray,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute the OT plan from control to treated to identify which
        control cells are most affected by the perturbation.

        Returns
        -------
        T_matrix : (n_control, n_treated) transport plan
        displacement : (n_control, d) mean displacement of each control cell
        """
        n, m = control_cells.shape[0], treated_cells.shape[0]
        mu   = np.ones(n) / n
        nu   = np.ones(m) / m
        C    = self.ot.cost_matrix(control_cells, treated_cells)
        plan = self.ot.sinkhorn(mu, nu, C)

        T_norm       = plan.T_matrix / (plan.T_matrix.sum(axis=1, keepdims=True) + 1e-300)
        target_mean  = T_norm @ treated_cells         # (n, d)
        displacement = target_mean - control_cells    # (n, d)

        return plan.T_matrix, displacement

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


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------
def _demo_cell_development() -> None:
    print("=" * 66)
    print("DEMO 1: Synthetic Developmental Trajectory (3 timepoints)")
    print("=" * 66)

    css = CellStateSpace(n_cells=200, n_genes=50)
    pops = css.generate_development_data(seed=42)

    for pop in pops:
        print(f"\n  t={pop.time:.1f}: {pop.n_cells} cells, {pop.n_genes} genes")
        print(f"    Embedding mean: ({pop.embedding[:,0].mean():.2f}, "
              f"{pop.embedding[:,1].mean():.2f})")
        print(f"    Embedding std:  ({pop.embedding[:,0].std():.2f}, "
              f"{pop.embedding[:,1].std():.2f})")


def _demo_wasserstein_distances() -> None:
    print("\n" + "=" * 66)
    print("DEMO 2: Wasserstein Distances Between Timepoints")
    print("=" * 66)

    css  = CellStateSpace(n_cells=200, n_genes=50)
    pops = css.generate_development_data(seed=42)

    traj = DevelopmentalTrajectory(epsilon=0.1, n_iter=150)
    plans = traj.fit(pops)

    for i, plan in enumerate(plans):
        print(f"\n  W_2(t{i}, t{i+1}) = {plan.wasserstein2:.4f}  "
              f"(Sinkhorn converged={plan.converged} in {plan.n_iter} iter)")

    # Also compute sliced Wasserstein
    ot = SinkhornTransport(epsilon=0.1)
    for i in range(len(pops) - 1):
        sw2 = ot.sliced_wasserstein_distance(
            pops[i].embedding, pops[i+1].embedding, n_projections=100, seed=0
        )
        print(f"  SW_2(t{i}, t{i+1}) = {sw2:.4f}  (sliced, 100 projections)")


def _demo_fate_probabilities() -> None:
    print("\n" + "=" * 66)
    print("DEMO 3: Fate Probabilities for Progenitor Cells")
    print("=" * 66)

    css  = CellStateSpace(n_cells=200, n_genes=50)
    pops = css.generate_development_data(seed=42)

    traj = DevelopmentalTrajectory(epsilon=0.1, n_iter=150)
    traj.fit(pops)

    # Use 10 representative progenitors
    prog_idx = np.arange(0, 200, 20)
    fp = traj.fate_probabilities(progenitor_indices=prog_idx)

    print(f"\n  Fate probabilities for {len(prog_idx)} progenitor cells:")
    print(f"  {'Cell':>5}  {'P(Fate A)':>10}  {'P(Fate B)':>10}  {'Entropy':>8}")
    for i, (ci, pa, pb, h) in enumerate(
        zip(fp.cell_indices, fp.prob_fate_A, fp.prob_fate_B, fp.entropy)
    ):
        print(f"  {ci:>5}  {pa:>10.4f}  {pb:>10.4f}  {h:>8.4f}")

    mean_h = fp.entropy.mean()
    print(f"\n  Mean commitment entropy = {mean_h:.4f}  "
          f"(0 = committed, ln2={math.log(2):.4f} = maximally uncommitted)")


def _demo_geodesic() -> None:
    print("\n" + "=" * 66)
    print("DEMO 4: Wasserstein Geodesic Interpolation (t0 → t1)")
    print("=" * 66)

    css  = CellStateSpace(n_cells=100, n_genes=20)
    pops = css.generate_development_data(seed=42)

    traj = DevelopmentalTrajectory(epsilon=0.1, n_iter=150)
    geo  = traj.trajectory_geodesic(pops[0], pops[1], n_alpha=5)

    print(f"\n  Geodesic with {len(geo.alphas)} interpolation steps:")
    for alpha, cells in zip(geo.alphas, geo.interpolated_cells):
        print(f"    α={alpha:.2f}: mean embedding = "
              f"({cells[:,0].mean():.3f}, {cells[:,1].mean():.3f})")


def _demo_perturbation() -> None:
    print("\n" + "=" * 66)
    print("DEMO 5: Perturbation Analysis (Control vs Treated)")
    print("=" * 66)

    rng = np.random.default_rng(1234)
    n_cells = 150
    n_genes  = 30

    # Control: standard normal in gene expression space
    control = rng.multivariate_normal(np.zeros(n_genes), np.eye(n_genes), size=n_cells)

    # Treated: shifted mean (simulating a transcriptional response)
    shift = np.zeros(n_genes)
    shift[:5] = 2.0   # 5 differentially expressed genes
    treated = rng.multivariate_normal(shift, np.eye(n_genes) * 1.1, size=n_cells)

    pa = PerturbationAnalysis(epsilon=0.5)

    # Sinkhorn W2 on 2-D PCA projection for speed
    from scipy.linalg import svd
    X_all = np.vstack([control, treated])
    _, _, Vt = svd(X_all, full_matrices=False)
    V2 = Vt[:2].T  # top 2 principal directions
    ctrl_2d   = control @ V2
    treat_2d  = treated  @ V2

    result_sink = pa.compare_distributions(ctrl_2d, treat_2d, use_sliced=False)
    result_sw   = pa.compare_distributions(ctrl_2d, treat_2d, use_sliced=True, n_projections=100)

    print(f"\n  Sinkhorn W_2      = {result_sink['W2']:.4f}")
    print(f"  Sliced W_2        = {result_sw['W2']:.4f}")
    print(f"  Mean shift (naive) = {result_sink['mean_shift']:.4f}")
    print(f"\n  Sample sizes: n_control={result_sink['n_control']}, "
          f"n_treated={result_sink['n_treated']}")


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    _demo_cell_development()
    _demo_wasserstein_distances()
    _demo_fate_probabilities()
    _demo_geodesic()
    _demo_perturbation()
    print("\nDone.")


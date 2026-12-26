"""
Percolation Theory of Climate Tipping Points
=============================================
Field: Statistical physics of abrupt climate transitions.
Core object: Climate system as percolation problem on spatial graph G = (V, E) where:
  V = climate subsystem patches (grid cells, ocean basins, ice sheets)
  E = teleconnection edges (atmospheric/oceanic coupling)
  p = local tipping probability (increases with warming T above baseline)

Site percolation:
  Each site i is "tipped" (activated) with probability p_i(T)
  Percolation threshold p_c: spanning cluster appears (system-wide tipping)

Critical behavior near p_c:
  Correlation length: xi ~ |p - p_c|^{-nu},  nu = 4/3 (2D), nu = 0.875 (3D)
  Cluster size distribution: P(s) ~ s^{-tau} at p = p_c,  tau = 187/91 (2D)
  Spanning probability: P_inf ~ (p - p_c)^beta,  beta = 5/36 (2D)

Climate tipping elements (Lenton et al. 2008):
  WAIS: West Antarctic Ice Sheet,  T_c approx +3.0 C
  AMOC: Atlantic Meridional Overturning,  T_c approx +4.0 C
  GRIS: Greenland Ice Sheet,  T_c approx +1.5 C
  Amazon: Dieback tipping point,  T_c approx +3.5-4.0 C
  ENSO: El Nino amplitude increase,  T_c approx +2.0 C

Cascading tipping (domino effect):
  One element tipping increases probability of others tipping
  J_{ij} = coupling strength from element i to element j
  Effective p_i -> p_i + sum_j J_{ji} * 1[j tipped]  (cascade amplification)
"""

import numpy as np
from scipy import ndimage
from typing import Dict, List, Tuple, Optional


# ── Tipping element catalog ──────────────────────────────────────────────────
TIPPING_ELEMENTS: Dict[str, Dict] = {
    'WAIS':   {'T_c': 3.0,  'coupling': 0.10},
    'AMOC':   {'T_c': 4.0,  'coupling': 0.20},
    'GRIS':   {'T_c': 1.5,  'coupling': 0.15},
    'Amazon': {'T_c': 3.5,  'coupling': 0.10},
    'ENSO':   {'T_c': 2.0,  'coupling': 0.05},
}

# Critical exponents for 2-D percolation (exact, Stauffer & Aharony)
NU_2D   = 4.0 / 3.0      # correlation-length exponent
TAU_2D  = 187.0 / 91.0   # cluster-size exponent
BETA_2D = 5.0 / 36.0     # order-parameter exponent
P_C_2D  = 0.5927          # site-percolation threshold on square lattice


# ── 1. ClimatePercolation ────────────────────────────────────────────────────
class ClimatePercolation:
    """Mean-field percolation model for climate tipping cascades."""

    def __init__(
        self,
        n_sites: int = 100,
        n_elements: int = 5,
        seed: int = 42,
    ) -> None:
        self.n_sites    = n_sites
        self.n_elements = n_elements
        self.rng        = np.random.default_rng(seed)
        self.elements   = list(TIPPING_ELEMENTS.keys())[:n_elements]

    # ------------------------------------------------------------------
    def tipping_probability(self, T: float, T_c: float, width: float = 0.5) -> float:
        """Sigmoid probability of tipping at global temperature T.

        p(T) = 1 / (1 + exp(-(T - T_c) / width))
        """
        return float(1.0 / (1.0 + np.exp(-(T - T_c) / width)))

    # ------------------------------------------------------------------
    def simulate_tipping(self, T_global: float) -> Dict[str, bool]:
        """Draw a single realisation: which tipping elements tip at T_global?

        Returns dict {element_name: tipped_bool}.
        """
        tipped: Dict[str, bool] = {}
        for name in self.elements:
            elem = TIPPING_ELEMENTS[name]
            p    = self.tipping_probability(T_global, elem['T_c'])
            tipped[name] = bool(self.rng.random() < p)
        return tipped

    # ------------------------------------------------------------------
    def cascade_simulation(
        self,
        T_global: float,
        n_sims: int = 1000,
    ) -> float:
        """Monte Carlo estimate of the global-cascade probability at T_global.

        A 'global cascade' means ALL tipping elements have tipped (after
        accounting for inter-element coupling).

        Returns fraction of simulations that produce a full cascade.
        """
        # Build coupling matrix J[i,j] = how much element j's tipping boosts p_i
        names  = self.elements
        n_el   = len(names)
        J = np.zeros((n_el, n_el))
        for j_idx, j_name in enumerate(names):
            for i_idx, i_name in enumerate(names):
                if i_idx != j_idx:
                    J[i_idx, j_idx] = (
                        TIPPING_ELEMENTS[j_name]['coupling'] * 0.3
                    )

        global_cascade_count = 0
        for _ in range(n_sims):
            tipped = np.zeros(n_el, dtype=bool)
            base_probs = np.array([
                self.tipping_probability(T_global, TIPPING_ELEMENTS[n]['T_c'])
                for n in names
            ])
            # Iterative cascade: re-evaluate probabilities after each tipping
            changed = True
            p_eff   = base_probs.copy()
            while changed:
                changed = False
                for i in range(n_el):
                    if not tipped[i]:
                        cascade_boost = float(np.dot(J[i], tipped.astype(float)))
                        p_eff[i]      = min(1.0, base_probs[i] + cascade_boost)
                        if self.rng.random() < p_eff[i]:
                            tipped[i] = True
                            changed   = True
            if tipped.all():
                global_cascade_count += 1

        return global_cascade_count / n_sims

    # ------------------------------------------------------------------
    def critical_temperature(
        self,
        T_range: Tuple[float, float] = (0.5, 6.0),
        n_points: int = 30,
        n_sims: int = 500,
    ) -> float:
        """Bisection search for T* such that P_cascade(T*) >= 0.5."""
        T_lo, T_hi = T_range
        for _ in range(20):
            T_mid = 0.5 * (T_lo + T_hi)
            p_mid = self.cascade_simulation(T_mid, n_sims=n_sims)
            if p_mid < 0.5:
                T_lo = T_mid
            else:
                T_hi = T_mid
            if T_hi - T_lo < 0.05:
                break
        return 0.5 * (T_lo + T_hi)


# ── 2. SpatialPercolation2D ──────────────────────────────────────────────────
class SpatialPercolation2D:
    """Site percolation on an L x L square lattice."""

    def __init__(self, L: int = 50, seed: int = 42) -> None:
        self.L   = L
        self.rng = np.random.default_rng(seed)

    # ------------------------------------------------------------------
    def site_percolation(self, p: float) -> np.ndarray:
        """Return L×L boolean lattice where each site is active with prob p."""
        return self.rng.random((self.L, self.L)) < p

    # ------------------------------------------------------------------
    def find_spanning_cluster(self, p: float) -> bool:
        """True if an active cluster spans the lattice top-to-bottom."""
        grid   = self.site_percolation(p)
        labels, _ = ndimage.label(grid)
        # Clusters touching top row
        top_labels    = set(labels[0,  :].ravel()) - {0}
        bottom_labels = set(labels[-1, :].ravel()) - {0}
        return bool(top_labels & bottom_labels)

    # ------------------------------------------------------------------
    def spanning_probability(
        self,
        p: float,
        n_trials: int = 200,
    ) -> float:
        """Estimate P(spanning cluster) at occupation probability p."""
        hits = sum(self.find_spanning_cluster(p) for _ in range(n_trials))
        return hits / n_trials

    # ------------------------------------------------------------------
    def measure_critical_exponents(
        self,
        p_range: Optional[np.ndarray] = None,
        n_trials: int = 100,
    ) -> Dict[str, np.ndarray]:
        """
        Measure correlation length xi(p) near p_c by tracking the mean
        cluster size (susceptibility chi ~ sum s^2 P(s)), which diverges
        as |p - p_c|^{-gamma} with gamma = 43/18 (2D).

        Returns dict with keys 'p', 'xi_proxy', 'spanning_prob'.
        """
        if p_range is None:
            p_range = np.linspace(0.40, 0.75, 25)

        xi_proxy      = np.zeros(len(p_range))
        spanning_prob = np.zeros(len(p_range))

        for idx, p in enumerate(p_range):
            chi_vals = []
            span_count = 0
            for _ in range(n_trials):
                grid       = self.site_percolation(p)
                labels, n_cl = ndimage.label(grid)
                cluster_sizes = np.bincount(labels.ravel())[1:]
                if len(cluster_sizes) > 0:
                    chi_vals.append(float(np.sum(cluster_sizes ** 2) / self.L ** 2))
                if self._has_spanning(labels):
                    span_count += 1
            xi_proxy[idx]      = np.mean(chi_vals) if chi_vals else 0.0
            spanning_prob[idx] = span_count / n_trials

        # xi ~ |p - p_c|^{-nu}  =>  xi_proxy ~ chi ~ |p - p_c|^{-43/18}
        return {
            'p':             p_range,
            'xi_proxy':      xi_proxy,
            'spanning_prob': spanning_prob,
            'nu_theory':     NU_2D,
            'beta_theory':   BETA_2D,
            'p_c':           P_C_2D,
        }

    def _has_spanning(self, labels: np.ndarray) -> bool:
        top    = set(labels[0,  :].ravel()) - {0}
        bottom = set(labels[-1, :].ravel()) - {0}
        return bool(top & bottom)


# ── 3. TippingCascadeModel ───────────────────────────────────────────────────
class TippingCascadeModel:
    """Full coupling-matrix cascade model for climate tipping elements."""

    def __init__(self, elements: Optional[Dict] = None) -> None:
        self.elements = elements if elements is not None else TIPPING_ELEMENTS
        self.names    = list(self.elements.keys())
        self.n        = len(self.names)
        self._build_coupling_matrix()

    # ------------------------------------------------------------------
    def _build_coupling_matrix(self) -> None:
        """J[i,j] = coupling from j -> i (how much j tipping boosts p_i)."""
        self.J = np.zeros((self.n, self.n))
        couplings = [self.elements[n]['coupling'] for n in self.names]
        for i in range(self.n):
            for j in range(self.n):
                if i != j:
                    # Coupling strength proportional to sender's coupling
                    self.J[i, j] = couplings[j] * 0.4

    # ------------------------------------------------------------------
    def simulate_cascade(
        self,
        T_global: float,
        n_trials: int = 500,
        seed: int = 42,
        width: float = 0.5,
    ) -> Dict:
        """Run n_trials cascade simulations, return statistics on how many tip.

        Returns dict with 'mean_tipped', 'std_tipped', 'fraction_full_cascade',
        'element_tip_frequency'.
        """
        rng = np.random.default_rng(seed)
        T_cs = np.array([self.elements[n]['T_c'] for n in self.names])
        base_probs = 1.0 / (1.0 + np.exp(-(T_global - T_cs) / width))

        n_tipped_per_trial    = np.zeros(n_trials)
        element_tip_count     = np.zeros(self.n)

        for trial in range(n_trials):
            tipped  = np.zeros(self.n, dtype=bool)
            p_eff   = base_probs.copy()
            changed = True
            while changed:
                changed = False
                for i in range(self.n):
                    if not tipped[i]:
                        boost  = float(np.dot(self.J[i], tipped.astype(float)))
                        p_eff[i] = min(1.0, base_probs[i] + boost)
                        if rng.random() < p_eff[i]:
                            tipped[i] = True
                            changed   = True
            n_tipped_per_trial[trial] = tipped.sum()
            element_tip_count += tipped.astype(float)

        return {
            'mean_tipped':           float(n_tipped_per_trial.mean()),
            'std_tipped':            float(n_tipped_per_trial.std()),
            'fraction_full_cascade': float((n_tipped_per_trial == self.n).mean()),
            'element_tip_frequency': {
                name: element_tip_count[i] / n_trials
                for i, name in enumerate(self.names)
            },
        }

    # ------------------------------------------------------------------
    def plot_bifurcation(
        self,
        T_range: Tuple[float, float] = (0.0, 6.0),
        n_T: int = 40,
        n_trials: int = 300,
    ) -> Dict[str, np.ndarray]:
        """Compute bifurcation data: P_cascade vs T_global.

        Returns dict with 'T_values', 'p_cascade', 'mean_tipped'.
        """
        T_vals   = np.linspace(*T_range, n_T)
        p_casc   = np.zeros(n_T)
        mean_tip = np.zeros(n_T)

        for idx, T in enumerate(T_vals):
            res           = self.simulate_cascade(T, n_trials=n_trials,
                                                  seed=idx)
            p_casc[idx]   = res['fraction_full_cascade']
            mean_tip[idx] = res['mean_tipped']

        return {
            'T_values':    T_vals,
            'p_cascade':   p_casc,
            'mean_tipped': mean_tip,
        }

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


# ── Demo ─────────────────────────────────────────────────────────────────────
def demo() -> None:
    print("=" * 65)
    print("Percolation Theory of Climate Tipping Points — Demo")
    print("=" * 65)

    # --- 1. Tipping probabilities at various temperatures ---
    cp = ClimatePercolation(seed=0)
    print("\n[1] Individual tipping probabilities at T_global = 2.5 C:")
    for name, elem in TIPPING_ELEMENTS.items():
        prob = cp.tipping_probability(2.5, elem['T_c'])
        print(f"    {name:8s}  T_c={elem['T_c']:.1f} C   p={prob:.3f}")

    # --- 2. Cascade probability vs temperature ---
    print("\n[2] P(global cascade) vs T_global (n_sims=300):")
    T_scan = np.arange(1.0, 6.5, 0.5)
    for T in T_scan:
        p_casc = cp.cascade_simulation(T, n_sims=300)
        bar    = '#' * int(p_casc * 30)
        print(f"    T={T:.1f} C   P_cascade={p_casc:.3f}  {bar}")

    # --- 3. Critical temperature ---
    print("\n[3] Critical temperature search (P_cascade = 0.5):")
    T_crit = cp.critical_temperature(n_sims=300)
    print(f"    T_critical ~ {T_crit:.2f} C  (theory: ~3 C from GRIS/AMOC coupling)")

    # --- 4. Spatial percolation: spanning cluster vs p ---
    print("\n[4] 2D Spatial percolation (L=40) — spanning probability vs p:")
    sp = SpatialPercolation2D(L=40, seed=7)
    for p in [0.45, 0.50, 0.55, 0.60, 0.65, 0.70]:
        prob = sp.spanning_probability(p, n_trials=150)
        bar  = '#' * int(prob * 30)
        print(f"    p={p:.2f}  P(span)={prob:.3f}  {bar}")
    print(f"    Theoretical p_c (square lattice) = {P_C_2D:.4f}")

    # --- 5. Correlation length proxy (susceptibility) ---
    print("\n[5] Correlation-length proxy xi(p)  [peaks at p_c ~ 0.59]:")
    exps = sp.measure_critical_exponents(
        p_range=np.linspace(0.45, 0.72, 12),
        n_trials=80,
    )
    xi_max = exps['xi_proxy'].max()
    for p, xi in zip(exps['p'], exps['xi_proxy']):
        bar = '#' * int(25 * xi / (xi_max + 1e-9))
        print(f"    p={p:.3f}   xi_proxy={xi:7.1f}  {bar}")

    # --- 6. Cascade model bifurcation ---
    print("\n[6] TippingCascadeModel bifurcation curve:")
    tcm    = TippingCascadeModel()
    bif    = tcm.plot_bifurcation(T_range=(0.5, 6.0), n_T=12, n_trials=200)
    for T, pc, mt in zip(bif['T_values'], bif['p_cascade'], bif['mean_tipped']):
        bar = '#' * int(pc * 30)
        print(f"    T={T:.2f} C   P_full={pc:.3f}  mean_tipped={mt:.2f}/5  {bar}")

    print("\n[Summary]")
    print(f"  Critical temperature ~{T_crit:.1f} C (cascading tipping of all 5 elements)")
    print(f"  2D percolation threshold p_c = {P_C_2D:.4f}")
    print(f"  Correlation-length exponent nu = {NU_2D:.4f}  (2D exact)")
    print(f"  Cluster-size exponent  tau = {TAU_2D:.4f}  (2D exact)")
    print(f"  Order-parameter exponent beta = {BETA_2D:.4f}  (2D exact)")


if __name__ == "__main__":
    demo()


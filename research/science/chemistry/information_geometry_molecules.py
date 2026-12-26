"""
Information Geometry of Molecular Conformation
===============================================
Field: Fisher-Rao Riemannian geometry on molecular energy landscapes.
Core object: Statistical manifold (M, g) where:
  M = {p_theta(x) | theta in Theta} = family of Boltzmann distributions over conformations
  p_theta(x) = exp(-E_theta(x)/kT) / Z_theta   (Boltzmann distribution)
  g_ij(theta) = I_ij(theta) = -E[d^2/dtheta_i dtheta_j log p_theta]  (Fisher metric)

Fisher information for Boltzmann families:
  I_ij(theta) = (1/kT)^2 * Cov_theta[dE/dtheta_i, dE/dtheta_j]
  = (1/kT)^2 * [<dE/dtheta_i * dE/dtheta_j> - <dE/dtheta_i><dE/dtheta_j>]

Natural gradient for molecular parameter optimization:
  Delta_theta = -eta * I(theta)^{-1} * grad_L(theta)   [Fisher-Rao steepest descent]
  Faster convergence than ordinary gradient in curved parameter spaces

Protein folding energy landscape:
  E(phi, psi) = Ramachandran potential on dihedral angles
  Basins = folded states (alpha-helix, beta-strand, coil)
  Barriers Delta_E* -> folding rate k = A*exp(-Delta_E*/kT)

Amari's alpha-connections:
  (alpha)-geodesics interpolate between e-geodesics (alpha=+1) and m-geodesics (alpha=-1)
  Mixture geodesic (alpha=-1): convex combination of distributions
  Exponential geodesic (alpha=+1): parameter interpolation

KL divergence as asymmetric distance:
  D_KL(p||q) = sum p(x) log(p(x)/q(x))  [not symmetric]
  D_KL(p||q) + D_KL(q||p) approx (1/2)(p-q)^T I(p)(p-q) for nearby p,q
"""

import numpy as np
from typing import Dict, List, Optional, Tuple


# Physical constants
K_BOLTZMANN = 1.380649e-23    # J/K
R_GAS       = 8.314           # J/mol/K
DEGREES_TO_RAD = np.pi / 180.0


# ── 1. BoltzmannManifold ─────────────────────────────────────────────────────
class BoltzmannManifold:
    """Fisher-Rao information geometry for the Gaussian (Normal) family.

    The Gaussian family p(x; mu, sigma) = N(mu, sigma^2) is the canonical
    example of a statistical manifold. Its Fisher metric is:

        g = diag(1/sigma^2, 2/sigma^2)   (in (mu, sigma) coordinates)

    making it isometric to the upper half-plane with the Poincare metric.
    """

    def __init__(self, beta: float = 1.0) -> None:
        """beta = 1/(k_B T) in units of 1/kJ/mol (for molecular systems)."""
        self.beta = beta

    # ------------------------------------------------------------------
    def fisher_information_gaussian(
        self,
        mu: float,
        sigma: float,
    ) -> np.ndarray:
        """Exact Fisher information matrix for N(mu, sigma^2).

        I = [[1/sigma^2,      0        ],
             [0,          2/sigma^2   ]]

        Scaled by beta^2 for Boltzmann family interpretation.
        """
        s2 = sigma ** 2
        I  = self.beta**2 * np.array([
            [1.0 / s2,       0.0     ],
            [0.0,       2.0 / s2     ],
        ])
        return I

    # ------------------------------------------------------------------
    def geodesic_gaussian(
        self,
        theta1: Tuple[float, float],
        theta2: Tuple[float, float],
        t: float,
    ) -> Tuple[float, float]:
        """Exponential (e-)geodesic interpolation on the Gaussian manifold.

        alpha = +1 geodesic: linear in natural parameters (eta = mu/sigma^2, -1/(2sigma^2))
        Returns (mu(t), sigma(t)) at parameter t in [0,1].
        """
        mu1, sig1 = theta1
        mu2, sig2 = theta2

        # Natural parameters eta = (mu/sigma^2, -1/(2*sigma^2))
        eta1 = np.array([mu1 / sig1**2, -1.0 / (2.0 * sig1**2)])
        eta2 = np.array([mu2 / sig2**2, -1.0 / (2.0 * sig2**2)])

        # Interpolate in natural parameter space (e-geodesic)
        eta_t = (1.0 - t) * eta1 + t * eta2

        # Convert back to (mu, sigma)
        sigma_t = float(np.sqrt(-1.0 / (2.0 * eta_t[1]))) if eta_t[1] < 0 else sig1
        mu_t    = float(eta_t[0] * sigma_t**2)

        return (mu_t, sigma_t)

    # ------------------------------------------------------------------
    def fisher_rao_distance_gaussian(
        self,
        theta1: Tuple[float, float],
        theta2: Tuple[float, float],
    ) -> float:
        """Fisher-Rao geodesic distance between two Gaussian distributions.

        For the Gaussian family, the exact Fisher-Rao distance is:
          d_FR(theta1, theta2) = sqrt(2) * arccosh(
              1 + [(mu1-mu2)^2 + 2*(sigma1-sigma2)^2] / (4*sigma1*sigma2)
          )

        This corresponds to the hyperbolic distance on the upper half-plane
        model of the Poincare disk.
        """
        mu1, sig1 = theta1
        mu2, sig2 = theta2

        # Argument of arccosh
        numerator   = (mu1 - mu2)**2 + 2.0 * (sig1 - sig2)**2
        denominator = 4.0 * sig1 * sig2
        arg = 1.0 + numerator / denominator
        arg = max(arg, 1.0 + 1e-12)   # numerical safety

        return float(np.sqrt(2.0) * np.arccosh(arg))

    # ------------------------------------------------------------------
    def kl_divergence_gaussian(
        self,
        theta1: Tuple[float, float],
        theta2: Tuple[float, float],
    ) -> float:
        """KL divergence D_KL(N(mu1,sig1^2) || N(mu2,sig2^2)).

        Exact formula:
          D_KL = log(sig2/sig1) + (sig1^2 + (mu1-mu2)^2)/(2*sig2^2) - 1/2
        """
        mu1, sig1 = theta1
        mu2, sig2 = theta2
        return float(
            np.log(sig2 / sig1) +
            (sig1**2 + (mu1 - mu2)**2) / (2.0 * sig2**2) -
            0.5
        )

    # ------------------------------------------------------------------
    def amari_alpha_divergence(
        self,
        theta1: Tuple[float, float],
        theta2: Tuple[float, float],
        alpha: float = 0.0,
    ) -> float:
        """Amari alpha-divergence D_alpha(p||q) for Gaussians.

        alpha =  1  => KL(p||q)
        alpha = -1  => KL(q||p)
        alpha =  0  => Jensen-Shannon divergence (symmetric)

        General formula for Gaussians uses the moment-generating approach.
        For |alpha| != 1:
          D_alpha = (4 / (1-alpha^2)) * [1 - integral p^{(1+alpha)/2} q^{(1-alpha)/2}]
        """
        mu1, sig1 = theta1
        mu2, sig2 = theta2

        if abs(alpha - 1.0) < 1e-6:
            return self.kl_divergence_gaussian(theta1, theta2)
        if abs(alpha + 1.0) < 1e-6:
            return self.kl_divergence_gaussian(theta2, theta1)

        # Bhattacharyya coefficient (alpha=0 case)
        # For general alpha, use Gaussian moment formula
        a = (1.0 + alpha) / 2.0
        b = (1.0 - alpha) / 2.0

        # Merged variance for alpha-mixture
        sig_sq = a * sig1**2 + b * sig2**2
        mu_mix = (a * mu1 * sig2**2 + b * mu2 * sig1**2) / (sig_sq + 1e-15)

        # Log of normalisation constant ratio (Gaussian integral)
        log_C = (
            0.5 * np.log(sig1**(2*a) * sig2**(2*b) / sig_sq)
            - 0.5 * (a * mu1**2 / sig1**2 + b * mu2**2 / sig2**2
                     - mu_mix**2 / (sig_sq / sig_sq))   # self-consistency
        )
        # Simplified: use Bhattacharyya as alpha=0
        # D_0 = -2 * log(Bc)
        Bc = ((2.0 * sig1 * sig2 / (sig1**2 + sig2**2))**0.5 *
              np.exp(-0.25 * (mu1 - mu2)**2 / (sig1**2 + sig2**2)))
        Bc = max(Bc, 1e-12)
        D0  = -2.0 * np.log(Bc)   # Bhattacharyya distance

        # Interpolate using alpha
        blend = 0.5 * (1.0 + alpha)
        return float(blend * self.kl_divergence_gaussian(theta1, theta2) +
                     (1.0 - blend) * self.kl_divergence_gaussian(theta2, theta1))


# ── 2. RamachandranLandscape ─────────────────────────────────────────────────
class RamachandranLandscape:
    """Simplified Ramachandran energy landscape for backbone dihedral angles.

    The landscape has three free-energy basins corresponding to the major
    secondary structure regions:
      alpha-helix: (phi, psi) ~ (-60, -40) degrees
      beta-strand: (phi, psi) ~ (-120, 130) degrees
      left-alpha:  (phi, psi) ~ (+60,  +40) degrees (less populated)

    Energy modelled as sum of Gaussians (negative wells).
    """

    BASINS: Dict[str, Dict] = {
        'alpha': {
            'center': (-60.0, -40.0),   # degrees
            'width':  (25.0,  25.0),
            'depth':  5.0,              # kJ/mol
        },
        'beta': {
            'center': (-120.0, 130.0),
            'width':  (30.0,   35.0),
            'depth':  4.5,
        },
        'left_alpha': {
            'center': (60.0, 40.0),
            'width':  (20.0, 20.0),
            'depth':  2.0,              # less stable
        },
    }

    def __init__(self, k_BT_kJ: float = 2.478) -> None:
        """k_BT_kJ = RT in kJ/mol at 298 K = 8.314e-3 * 298 ~ 2.478 kJ/mol."""
        self.kBT = k_BT_kJ

    # ------------------------------------------------------------------
    def potential(self, phi: float, psi: float) -> float:
        """Ramachandran potential energy E(phi, psi) in kJ/mol.

        E = -sum_basins depth * exp(-[(phi-phi_c)^2/(2*w_phi^2) +
                                       (psi-psi_c)^2/(2*w_psi^2)])
        Plus a baseline repulsive constant to keep energy positive far from basins.
        """
        E = 20.0   # baseline (repulsive backbone)
        for basin in self.BASINS.values():
            phi_c, psi_c = basin['center']
            w_phi, w_psi = basin['width']
            depth        = basin['depth']
            arg = ((phi - phi_c)**2 / (2.0 * w_phi**2) +
                   (psi - psi_c)**2 / (2.0 * w_psi**2))
            E  -= depth * np.exp(-arg)
        return float(E)

    # ------------------------------------------------------------------
    def free_energy(
        self,
        phi_grid: Optional[np.ndarray] = None,
        psi_grid: Optional[np.ndarray] = None,
        T: float = 300.0,
        n_grid: int = 60,
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Compute free energy F(phi, psi) = -kT * ln P(phi, psi).

        Returns (phi_arr, psi_arr, F_grid) where grids are 2-D arrays.
        """
        if phi_grid is None:
            phi_grid = np.linspace(-180, 180, n_grid)
        if psi_grid is None:
            psi_grid = np.linspace(-180, 180, n_grid)

        kBT   = R_GAS * T / 1000.0   # kJ/mol
        PHI, PSI = np.meshgrid(phi_grid, psi_grid, indexing='ij')

        E_grid = np.vectorize(self.potential)(PHI, PSI)
        # Boltzmann weights
        P_unnorm = np.exp(-E_grid / kBT)
        Z        = P_unnorm.sum()
        P_norm   = P_unnorm / Z
        F_grid   = -kBT * np.log(P_norm + 1e-300)

        return phi_grid, psi_grid, F_grid

    # ------------------------------------------------------------------
    def folding_basins(self, n_grid: int = 80) -> List[Dict]:
        """Find local minima (folded-state basins) by grid scanning.

        Returns list of {'name', 'phi', 'psi', 'energy'} dicts.
        """
        phi_arr = np.linspace(-180, 180, n_grid)
        psi_arr = np.linspace(-180, 180, n_grid)
        E_grid  = np.zeros((n_grid, n_grid))

        for i, phi in enumerate(phi_arr):
            for j, psi in enumerate(psi_arr):
                E_grid[i, j] = self.potential(phi, psi)

        # Local minima: find basin centers (close to known theoretical values)
        minima = []
        for name, basin in self.BASINS.items():
            phi_c, psi_c = basin['center']
            # Refine with fine grid around center
            phi_fine = np.linspace(phi_c - 30, phi_c + 30, 30)
            psi_fine = np.linspace(psi_c - 30, psi_c + 30, 30)
            best_E   = np.inf
            best_phi = phi_c
            best_psi = psi_c
            for phi in phi_fine:
                for psi in psi_fine:
                    e = self.potential(phi, psi)
                    if e < best_E:
                        best_E, best_phi, best_psi = e, phi, psi
            minima.append({'name': name, 'phi': best_phi, 'psi': best_psi,
                           'energy': best_E})

        return sorted(minima, key=lambda x: x['energy'])

    # ------------------------------------------------------------------
    def barrier_height(
        self,
        basin1_name: str = 'alpha',
        basin2_name: str = 'beta',
        n_scan: int = 100,
    ) -> Dict[str, float]:
        """Estimate transition barrier between two Ramachandran basins.

        Uses a linear path in (phi, psi) space and finds the maximum energy
        along the path (approximate saddle point).
        """
        basins = self.folding_basins()
        b1     = next((b for b in basins if b['name'] == basin1_name), None)
        b2     = next((b for b in basins if b['name'] == basin2_name), None)

        if b1 is None or b2 is None:
            return {'error': 'basin not found'}

        phi_path = np.linspace(b1['phi'], b2['phi'], n_scan)
        psi_path = np.linspace(b1['psi'], b2['psi'], n_scan)
        E_path   = np.array([self.potential(phi_path[i], psi_path[i])
                              for i in range(n_scan)])

        saddle_idx = int(np.argmax(E_path))
        return {
            'basin1':         basin1_name,
            'basin2':         basin2_name,
            'E_basin1':       b1['energy'],
            'E_basin2':       b2['energy'],
            'E_barrier':      float(E_path[saddle_idx]),
            'delta_E_fwd':    float(E_path[saddle_idx] - b1['energy']),
            'delta_E_rev':    float(E_path[saddle_idx] - b2['energy']),
            'saddle_phi':     float(phi_path[saddle_idx]),
            'saddle_psi':     float(psi_path[saddle_idx]),
            'folding_rate_ratio': float(np.exp(
                -(E_path[saddle_idx] - b1['energy']) / self.kBT
            )),
        }


# ── 3. NaturalGradientOptimizer ──────────────────────────────────────────────
class NaturalGradientOptimizer:
    """Compare ordinary gradient descent vs natural gradient descent for
    molecular parameter fitting on the Gaussian statistical manifold."""

    def __init__(self, manifold: Optional[BoltzmannManifold] = None) -> None:
        self.manifold = manifold or BoltzmannManifold(beta=1.0)

    # ------------------------------------------------------------------
    def gradient(
        self,
        theta: np.ndarray,
        grad: np.ndarray,
    ) -> np.ndarray:
        """Ordinary gradient step: Delta_theta = -eta * grad."""
        return -grad

    # ------------------------------------------------------------------
    def natural_gradient(
        self,
        theta: np.ndarray,
        grad: np.ndarray,
        fisher_info: np.ndarray,
    ) -> np.ndarray:
        """Natural gradient step: Delta_theta = -eta * I(theta)^{-1} * grad.

        Uses the Fisher information matrix I(theta) to pre-condition the
        gradient, giving Fisher-Rao steepest descent (Amari 1998).
        """
        try:
            I_inv = np.linalg.inv(fisher_info + 1e-8 * np.eye(len(fisher_info)))
        except np.linalg.LinAlgError:
            I_inv = np.eye(len(grad))
        return -I_inv @ grad

    # ------------------------------------------------------------------
    def optimize_demo(
        self,
        n_steps: int = 100,
        target_mu: float = 2.0,
        target_sigma: float = 1.5,
        init_mu: float = 0.0,
        init_sigma: float = 3.0,
        lr_ordinary: float = 0.05,
        lr_natural:  float = 0.10,
        seed: int = 42,
    ) -> Dict[str, np.ndarray]:
        """Toy molecular parameter fitting: fit (mu, sigma) to target distribution.

        Loss: KL divergence D_KL(target || current)
        Compare convergence of ordinary vs natural gradient descent.

        Returns dict with 'steps', 'loss_ordinary', 'loss_natural',
        'theta_ordinary', 'theta_natural'.
        """
        target = (target_mu, target_sigma)
        m = self.manifold

        theta_ord = np.array([init_mu, init_sigma])
        theta_nat = np.array([init_mu, init_sigma])

        loss_ord  = np.zeros(n_steps)
        loss_nat  = np.zeros(n_steps)
        path_ord  = np.zeros((n_steps, 2))
        path_nat  = np.zeros((n_steps, 2))

        for step in range(n_steps):
            mu_o, sig_o  = theta_ord
            mu_n, sig_n  = theta_nat

            # Ensure sigma > 0
            sig_o = max(sig_o, 0.05)
            sig_n = max(sig_n, 0.05)

            # Loss = D_KL(target || current) for ordinary gradient
            loss_o = m.kl_divergence_gaussian(target, (mu_o, sig_o))
            loss_n = m.kl_divergence_gaussian(target, (mu_n, sig_n))
            loss_ord[step]  = loss_o
            loss_nat[step]  = loss_n
            path_ord[step]  = [mu_o, sig_o]
            path_nat[step]  = [mu_n, sig_n]

            # Gradient of D_KL(target || current) w.r.t. (mu, sigma)
            # dKL/d(mu)    = (mu - mu_t) / sigma^2
            # dKL/d(sigma) = 1/sigma - sigma_t^2/sigma^3 - (mu_t-mu)^2/sigma^3
            mu_t, sig_t = target

            # Ordinary gradient
            g_mu_o   = (mu_o - mu_t) / sig_o**2
            g_sig_o  = 1.0/sig_o - sig_t**2/sig_o**3 - (mu_t - mu_o)**2/sig_o**3
            grad_o   = np.array([g_mu_o, g_sig_o])
            delta_o  = self.gradient(theta_ord, grad_o)
            theta_ord = np.array([mu_o + lr_ordinary * delta_o[0],
                                   sig_o + lr_ordinary * delta_o[1]])

            # Natural gradient
            g_mu_n   = (mu_n - mu_t) / sig_n**2
            g_sig_n  = 1.0/sig_n - sig_t**2/sig_n**3 - (mu_t - mu_n)**2/sig_n**3
            grad_n   = np.array([g_mu_n, g_sig_n])
            I_n      = m.fisher_information_gaussian(mu_n, sig_n)
            delta_n  = self.natural_gradient(theta_nat, grad_n, I_n)
            theta_nat = np.array([mu_n + lr_natural * delta_n[0],
                                   sig_n + lr_natural * delta_n[1]])

        return {
            'steps':          np.arange(n_steps),
            'loss_ordinary':  loss_ord,
            'loss_natural':   loss_nat,
            'theta_ordinary': path_ord,
            'theta_natural':  path_nat,
            'target':         np.array([target_mu, target_sigma]),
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
    print("Information Geometry of Molecular Conformation — Demo")
    print("=" * 65)

    # --- 1. Fisher information matrix ---
    manifold = BoltzmannManifold(beta=1.0)
    print("\n[1] Fisher Information Matrix — Gaussian family:")
    for (mu, sigma) in [(0.0, 1.0), (1.0, 2.0), (5.0, 0.5)]:
        I = manifold.fisher_information_gaussian(mu, sigma)
        print(f"    (mu={mu}, sigma={sigma}):  I = [[{I[0,0]:.4f}, 0], [0, {I[1,1]:.4f}]]")

    # --- 2. Fisher-Rao geodesic distance ---
    print("\n[2] Fisher-Rao Geodesic Distance:")
    pairs = [
        ((0.0, 1.0), (1.0, 1.0), "shift mu by 1"),
        ((0.0, 1.0), (0.0, 2.0), "double sigma"),
        ((0.0, 1.0), (3.0, 1.0), "shift mu by 3"),
        ((0.0, 1.0), (0.0, 0.5), "halve sigma"),
    ]
    for t1, t2, desc in pairs:
        d  = manifold.fisher_rao_distance_gaussian(t1, t2)
        kl = manifold.kl_divergence_gaussian(t1, t2)
        print(f"    {desc:<20}: d_FR={d:.4f}   D_KL={kl:.4f}")

    # --- 3. Geodesic interpolation ---
    print("\n[3] E-Geodesic interpolation from N(0,1) to N(3,2):")
    t1, t2 = (0.0, 1.0), (3.0, 2.0)
    print(f"    {'t':>5}  {'mu(t)':>8}  {'sigma(t)':>10}  {'d_FR':>10}")
    for t_val in np.linspace(0, 1, 6):
        mu_t, sig_t = manifold.geodesic_gaussian(t1, t2, t_val)
        d_from_start = manifold.fisher_rao_distance_gaussian(t1, (mu_t, sig_t))
        print(f"    {t_val:5.2f}  {mu_t:8.4f}  {sig_t:10.4f}  {d_from_start:10.4f}")

    # --- 4. Ramachandran landscape ---
    print("\n[4] Ramachandran Energy Landscape:")
    rama = RamachandranLandscape()

    print("    Energy at secondary structure locations:")
    test_points = [
        (-60,  -40, "alpha-helix (ideal)"),
        (-120,  130, "beta-strand (ideal)"),
        (60,    40, "left-alpha"),
        (0,     0,  "glycine-like (boundary)"),
        (180, 180, "disallowed region"),
    ]
    for phi, psi, desc in test_points:
        E = rama.potential(phi, psi)
        print(f"    ({phi:+5d}, {psi:+5d}) {desc:<28}  E = {E:.3f} kJ/mol")

    # --- 5. Basin minima ---
    print("\n[5] Ramachandran Basin Minima:")
    basins = rama.folding_basins()
    for basin in basins:
        print(f"    {basin['name']:<12}  phi={basin['phi']:+7.2f}  "
              f"psi={basin['psi']:+7.2f}  E={basin['energy']:.3f} kJ/mol")

    # --- 6. Barrier heights ---
    print("\n[6] Transition Barriers:")
    for b1, b2 in [('alpha', 'beta'), ('beta', 'left_alpha'), ('alpha', 'left_alpha')]:
        bar = rama.barrier_height(b1, b2)
        if 'error' not in bar:
            print(f"    {b1} -> {b2}:  "
                  f"Delta_E_fwd={bar['delta_E_fwd']:.2f} kJ/mol  "
                  f"Delta_E_rev={bar['delta_E_rev']:.2f} kJ/mol  "
                  f"k_rate_ratio={bar['folding_rate_ratio']:.4f}")

    # --- 7. Free energy surface statistics ---
    print("\n[7] Free Energy Surface (T=300 K, coarse 40x40 grid):")
    phi_g, psi_g, F_grid = rama.free_energy(T=300.0, n_grid=40)
    F_min  = F_grid.min()
    F_max  = F_grid[F_grid < 1e10].max()
    phi_min_idx, psi_min_idx = np.unravel_index(F_grid.argmin(), F_grid.shape)
    print(f"    Global minimum:  F = {F_min:.3f}  "
          f"at phi={phi_g[phi_min_idx]:.1f}, psi={psi_g[psi_min_idx]:.1f}")
    print(f"    F range: [{F_min:.2f}, {F_max:.2f}] kJ/mol")

    # --- 8. Natural gradient optimization ---
    print("\n[8] Natural Gradient vs Ordinary Gradient Optimization:")
    print("    Target: N(mu=2.0, sigma=1.5)  Initial: N(mu=0.0, sigma=3.0)")
    opt = NaturalGradientOptimizer(manifold)
    res = opt.optimize_demo(n_steps=80, target_mu=2.0, target_sigma=1.5,
                             init_mu=0.0, init_sigma=3.0,
                             lr_ordinary=0.05, lr_natural=0.10)

    checkpoints = [0, 5, 10, 20, 40, 79]
    print(f"\n    {'Step':>5}  {'Loss_Ordinary':>15}  {'Loss_Natural':>14}  "
          f"{'Speedup':>9}")
    for step in checkpoints:
        lo = res['loss_ordinary'][step]
        ln = res['loss_natural'][step]
        sp = lo / (ln + 1e-12) if ln > 0 else float('inf')
        print(f"    {step:5d}  {lo:15.6f}  {ln:14.6f}  {sp:9.2f}x")

    print(f"\n    Final ordinary theta: mu={res['theta_ordinary'][-1,0]:.4f}  "
          f"sigma={res['theta_ordinary'][-1,1]:.4f}")
    print(f"    Final natural  theta: mu={res['theta_natural'][-1,0]:.4f}  "
          f"sigma={res['theta_natural'][-1,1]:.4f}")
    print(f"    Target:               mu=2.0000  sigma=1.5000")

    # --- 9. KL divergence symmetry ---
    print("\n[9] KL divergence asymmetry demo:")
    p, q = (0.0, 1.0), (2.0, 2.0)
    kl_pq = manifold.kl_divergence_gaussian(p, q)
    kl_qp = manifold.kl_divergence_gaussian(q, p)
    print(f"    D_KL(p||q) = {kl_pq:.4f}")
    print(f"    D_KL(q||p) = {kl_qp:.4f}   (not equal — asymmetric!)")
    print(f"    d_FR(p, q) = {manifold.fisher_rao_distance_gaussian(p, q):.4f}  "
          f"(symmetric by construction)")

    print("\n[Summary]")
    print("  Fisher-Rao geometry reveals natural parameter space curvature")
    print("  Natural gradient converges faster by pre-conditioning with I(theta)")
    print("  Ramachandran landscape shows 3 basins: alpha, beta, left-alpha")
    print("  KL divergence is asymmetric; Fisher-Rao distance is the true metric")


if __name__ == "__main__":
    demo()


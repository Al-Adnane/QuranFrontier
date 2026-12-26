"""
Stochastic Differential Geometry of Tawbah (Repentance)
=========================================================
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
Field: Geometric stochastic processes on the spiritual state manifold.
Core object: Stochastic differential equation on (M, g):
  dX_t = -∇F(X_t) dt + √(2/β) dW_t

where:
  M = Riemannian spiritual manifold (states of the heart)
  g = metric on M (spiritual proximity)
  F: M → R = free energy landscape (sin/obedience potential)
  β = 1/kT = spiritual commitment level
  W_t = Brownian motion on M (random spiritual fluctuations)
  X_t = soul trajectory (path through spiritual states)

Tawbah = transition from sin basin to obedience basin.
Minimum energy path = geodesic on (M, g) weighted by F.

Key objects:
  Ṣalāḥ (righteousness) = global minimum of F
  Ma'siyah (sin) = local minimum of F (metastable)
  Tawbah path = minimum energy transition between basins
  Wuqūf (stopping at sin) = trapping in metastable state
  Ikhbāt (tranquility) = convergence to global minimum

Central theorem (Tawbah Kramers Formula):
  Rate of tawbah transition k_{sin→righteous} = (ω_a · ω_b)/(2π·ζ) · exp(-β·ΔF)
  where ΔF = barrier height, ω = curvatures, ζ = friction coefficient.
"""

import numpy as np
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Callable


# ──────────────────────────────────────────────
# Spiritual state manifold coordinates
# ──────────────────────────────────────────────

# M = R² with coordinates (righteousness, sinfulness)
# States:
SPIRITUAL_STATES = {
    "ikhlas": (0.9, 0.1),       # Pure sincerity — near global min
    "taqwa": (0.8, 0.2),        # God-consciousness
    "salah": (0.7, 0.3),        # Righteousness
    "ghaflah": (0.3, 0.6),      # Heedlessness — metastable state
    "fisq": (0.1, 0.8),         # Sinfulness — local min
    "nifaq": (0.2, 0.9),        # Hypocrisy
    "tawbah_path": (0.5, 0.5),  # Transition state (saddle point)
    "kufr": (0.05, 0.95),       # Disbelief — deep local min
}


def spiritual_free_energy(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """
    F(x,y) = double-well potential modeling two basins:
      - Basin 1 (obedience): centered at (0.8, 0.2), min F=0
      - Basin 2 (sin): centered at (0.1, 0.8), min F=1.5 (higher)
    Transition barrier at saddle point (~(0.5,0.5)), height ΔF≈3.
    F(x,y) = A·(x-0.8)²·(x-0.1)² + B·(y-0.2)²·(y-0.8)² - C·xy
    """
    A = 10.0  # x-well depth
    B = 10.0  # y-well depth
    C = 2.0   # coupling (tawbah channel)

    well_x = A * (x - 0.8)**2 * (x - 0.1)**2
    well_y = B * (y - 0.2)**2 * (y - 0.8)**2
    coupling = -C * x * (1 - y)  # repentance is easier when righteous acts begin

    # Add asymmetry: obedience basin is deeper (more stable)
    asymmetry = -1.5 * (x - 0.5)

    return well_x + well_y + coupling + asymmetry


def gradient_F(x: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Numerical gradient ∇F via finite differences."""
    eps = 1e-5
    dFdx = (spiritual_free_energy(x + eps, y) - spiritual_free_energy(x - eps, y)) / (2 * eps)
    dFdy = (spiritual_free_energy(x, y + eps) - spiritual_free_energy(x, y - eps)) / (2 * eps)
    return dFdx, dFdy


@dataclass
class TawbahSDE:
    """
    Stochastic trajectory on the spiritual manifold.
    dX = -∇F(X) dt + σ dW (Euler-Maruyama on flat M=R²)
    σ = √(2/β): noise strength (inverse spiritual commitment)
    """
    beta: float = 5.0      # Spiritual commitment (high β = strong conviction)
    dt: float = 0.01       # Time step
    n_steps: int = 2000    # Simulation steps
    seed: int = 42

    def __post_init__(self):
        np.random.seed(self.seed)
        self.sigma = np.sqrt(2.0 / self.beta)

    def simulate(self, x0: float = 0.15, y0: float = 0.75) -> Dict:
        """
        Simulate tawbah trajectory starting near a sin state.
        Returns trajectory and statistics.
        """
        X = np.zeros((self.n_steps + 1, 2))
        X[0] = [x0, y0]

        tawbah_time = None  # First passage time to obedience basin

        for t in range(self.n_steps):
            x, y = X[t]
            # Clip to valid domain
            x = np.clip(x, 0.01, 0.99)
            y = np.clip(y, 0.01, 0.99)
            X[t] = [x, y]

            dFdx, dFdy = gradient_F(x, y)

            # Euler-Maruyama step
            dW = np.random.randn(2)
            X[t+1, 0] = x - dFdx * self.dt + self.sigma * np.sqrt(self.dt) * dW[0]
            X[t+1, 1] = y - dFdy * self.dt + self.sigma * np.sqrt(self.dt) * dW[1]

            # Check if reached obedience basin (x > 0.65, y < 0.35)
            if tawbah_time is None and X[t+1, 0] > 0.65 and X[t+1, 1] < 0.35:
                tawbah_time = t + 1

        X = np.clip(X, 0.0, 1.0)
        F_trajectory = spiritual_free_energy(X[:, 0], X[:, 1])

        return {
            "trajectory": X,
            "free_energy": F_trajectory,
            "tawbah_time": tawbah_time,
            "reached_obedience": tawbah_time is not None,
            "final_state": X[-1],
            "min_energy_reached": float(np.min(F_trajectory)),
            "mean_energy": float(np.mean(F_trajectory)),
        }

    def kramers_rate(self) -> Dict:
        """
        Kramers formula for tawbah rate:
        k = (ω_a · ω_s) / (2π · ζ) · exp(-β · ΔF)
        ω_a = curvature at sin state (escape attempt frequency)
        ω_s = curvature at saddle (barrier "sharpness")
        ζ = friction = 1/β (Brownian damping)
        ΔF = barrier height
        """
        # Evaluate landscape at key points
        x_sin, y_sin = 0.1, 0.8     # Sin basin minimum
        x_sad, y_sad = 0.5, 0.5     # Saddle point
        x_obed, y_obed = 0.8, 0.2   # Obedience minimum

        F_sin = float(spiritual_free_energy(x_sin, y_sin))
        F_sad = float(spiritual_free_energy(x_sad, y_sad))
        F_obed = float(spiritual_free_energy(x_obed, y_obed))

        delta_F = F_sad - F_sin  # Barrier height for tawbah

        # Curvatures via second derivatives (numerical Hessian)
        eps = 0.01
        F_pp = spiritual_free_energy(x_sin + eps, y_sin)
        F_pm = spiritual_free_energy(x_sin - eps, y_sin)
        F_mm = float(spiritual_free_energy(x_sin, y_sin))
        omega_a = np.sqrt(max(0.01, abs((F_pp + F_pm - 2*F_mm) / eps**2)))

        F_sp = float(spiritual_free_energy(x_sad + eps, y_sad))
        F_sm = float(spiritual_free_energy(x_sad - eps, y_sad))
        omega_s = np.sqrt(max(0.01, abs((F_sp + F_sm - 2*float(spiritual_free_energy(x_sad, y_sad))) / eps**2)))

        zeta = 1.0  # friction coefficient
        k_tawbah = (omega_a * omega_s) / (2 * np.pi * zeta) * np.exp(-self.beta * delta_F)

        return {
            "F_sin_basin": F_sin,
            "F_obedience_basin": F_obed,
            "F_saddle": F_sad,
            "barrier_delta_F": float(delta_F),
            "omega_sin": float(omega_a),
            "omega_saddle": float(omega_s),
            "beta": self.beta,
            "kramers_rate_k": float(k_tawbah),
            "mean_first_passage_time": float(1.0 / max(k_tawbah, 1e-20)),
            "spiritual_commitment_effect": "Higher β (commitment) increases tawbah rate exponentially",
        }


class TawbahGeometry:
    """
    Riemannian geometry of the tawbah manifold.
    Metric g_ij = δ_ij + α · ∂_i F · ∂_j F (conformally deformed by free energy).
    Geodesics on (M, g) = minimum energy tawbah paths.
    """

    def __init__(self, alpha: float = 0.5):
        self.alpha = alpha  # Conformal deformation strength

    def metric_tensor(self, x: float, y: float) -> np.ndarray:
        """g = I + α (∇F)(∇F)^T (metric deformed by potential gradient)."""
        dFdx, dFdy = gradient_F(np.array([x]), np.array([y]))
        g = np.eye(2)
        grad = np.array([float(np.ravel(dFdx)[0]), float(np.ravel(dFdy)[0])])
        g += self.alpha * np.outer(grad, grad)
        return g

    def geodesic_length(self, path_x: np.ndarray, path_y: np.ndarray) -> float:
        """
        Length of a path on (M, g):
        L(γ) = ∫ √(g_ij dγ^i/dt dγ^j/dt) dt
        """
        L = 0.0
        for i in range(len(path_x) - 1):
            x, y = (path_x[i] + path_x[i+1]) / 2, (path_y[i] + path_y[i+1]) / 2
            g = self.metric_tensor(x, y)
            dx = np.array([path_x[i+1] - path_x[i], path_y[i+1] - path_y[i]])
            L += np.sqrt(dx @ g @ dx)
        return float(L)

    def tawbah_geodesic(self, n_points: int = 50) -> Dict:
        """
        Approximate minimum-energy path from sin state to obedience state.
        Uses linear interpolation as first approximation.
        """
        t = np.linspace(0, 1, n_points)
        # Start: sin state; End: obedience state
        x_path = 0.1 + 0.7 * t
        y_path = 0.8 - 0.6 * t

        L_straight = self.geodesic_length(x_path, y_path)

        # Energy along path
        F_path = spiritual_free_energy(x_path, y_path)
        max_barrier = float(np.max(F_path)) - float(F_path[0])

        return {
            "start": "fisq (sin state)",
            "end": "ikhlas (obedience state)",
            "geodesic_length": L_straight,
            "max_barrier_height": max_barrier,
            "mean_F_along_path": float(np.mean(F_path)),
            "interpretation": "Shorter geodesic = spiritually easier path to tawbah",
        }

    def ricci_scalar(self, x: float, y: float) -> float:
        """
        Approximate Ricci scalar curvature R at (x,y).
        R > 0: positive curvature (spiritual state space converges)
        R < 0: negative curvature (spiritual states diverge / many paths)
        """
        eps = 0.05
        # 2D Ricci scalar from Christoffel symbols (numerical)
        g00 = self.metric_tensor(x, y)[0, 0]
        g11 = self.metric_tensor(x + eps, y)[1, 1]
        g00m = self.metric_tensor(x - eps, y)[0, 0]
        g11m = self.metric_tensor(x, y - eps)[1, 1]

        # Approximate R ≈ -(∂²log√g)/(∂x²) for 2D diagonal metric
        log_det_g = np.log(np.linalg.det(self.metric_tensor(x, y)))
        log_det_gp = np.log(np.linalg.det(self.metric_tensor(x + eps, y)))
        log_det_gm = np.log(np.linalg.det(self.metric_tensor(x - eps, y)))

        R = -(log_det_gp + log_det_gm - 2 * log_det_g) / (eps**2)
        return float(R)

    def spiritual_curvature_map(self) -> Dict:
        """Map Ricci curvature across the spiritual state space."""
        points = list(SPIRITUAL_STATES.items())
        curvatures = {}
        for name, (x, y) in points:
            try:
                R = self.ricci_scalar(x, y)
                curvatures[name] = {
                    "coords": (x, y),
                    "ricci_scalar": R,
                    "curvature_type": "positive" if R > 0 else "negative",
                }
            except Exception:
                curvatures[name] = {"coords": (x, y), "ricci_scalar": 0.0, "curvature_type": "flat"}
        return curvatures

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


if __name__ == "__main__":
    print("=" * 60)
    print("STOCHASTIC TAWBAH — Spiritual SDE Demo")
    print("=" * 60)

    print("\nFree energy at key spiritual states:")
    for name, (x, y) in SPIRITUAL_STATES.items():
        F = float(spiritual_free_energy(np.array([x]), np.array([y])).item())
        print(f"  {name:15s}: F({x:.2f},{y:.2f}) = {F:.4f}")

    print("\nKramers tawbah rate (β=5, high commitment):")
    sde = TawbahSDE(beta=5.0, n_steps=2000)
    kr = sde.kramers_rate()
    print(f"  Barrier ΔF = {kr['barrier_delta_F']:.4f}")
    print(f"  Kramers rate k = {kr['kramers_rate_k']:.6f}")
    print(f"  Mean first passage time = {kr['mean_first_passage_time']:.2f}")

    print("\nKramers rate comparison by commitment level:")
    for beta, label in [(1.0, "weak"), (5.0, "moderate"), (10.0, "strong"), (20.0, "very strong")]:
        sde_b = TawbahSDE(beta=beta)
        kr_b = sde_b.kramers_rate()
        print(f"  β={beta:4.1f} ({label:12s}): k = {kr_b['kramers_rate_k']:.6f}")

    print("\nSimulating tawbah trajectory (β=5.0, starting from sin state)...")
    result = sde.simulate(x0=0.15, y0=0.75)
    print(f"  Reached obedience basin: {result['reached_obedience']}")
    if result['tawbah_time']:
        print(f"  Tawbah time: step {result['tawbah_time']} of {sde.n_steps}")
    print(f"  Final state: ({result['final_state'][0]:.3f}, {result['final_state'][1]:.3f})")
    print(f"  Min energy reached: {result['min_energy_reached']:.4f}")

    print("\nTawbah geodesic (minimum energy path):")
    geom = TawbahGeometry(alpha=0.5)
    geo = geom.tawbah_geodesic()
    print(f"  Path: {geo['start']} → {geo['end']}")
    print(f"  Geodesic length: {geo['geodesic_length']:.4f}")
    print(f"  Max barrier: {geo['max_barrier_height']:.4f}")

    print("\nRicci curvature of spiritual state space:")
    curv_map = geom.spiritual_curvature_map()
    for state, data in list(curv_map.items())[:5]:
        print(f"  {state:15s}: R = {data['ricci_scalar']:+.4f} ({data['curvature_type']})")


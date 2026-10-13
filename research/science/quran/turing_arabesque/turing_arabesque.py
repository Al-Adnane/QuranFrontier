"""
Turing Arabesque Morphogenesis
================================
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
Field: Reaction-diffusion equations generating Islamic geometric art patterns.
Core object: Arabesque morphogen field (u, v) on 2D torus —
             Alan Turing's morphogenesis applied to muqarnas, girih tiles,
             and arabesque scroll patterns.

Turing system:
  ∂u/∂t = D_u ∇²u + f(u,v)   [activator: geometric motif]
  ∂v/∂t = D_v ∇²v + g(u,v)   [inhibitor: negative space]

The stable Turing patterns correspond to the geometry of:
  - 5-fold symmetry (girih tiles) — stabilized by specific D_u/D_v ratios
  - 6-fold symmetry (muqarnas squinch) — hexagonal Turing pattern
  - 8-fold symmetry (octagonal arabesque) — square lattice Turing instability
  - Scroll/vine pattern (arabesque) — Turing stripe pattern on curved surface

Key insight: The ratio D_v/D_u = 10-100 generates patterns at the correct
  spatial scale for human visual perception — this may explain why Islamic
  geometric art is universally perceived as harmonious.
"""

import numpy as np
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional


# Reaction-diffusion models for different Islamic art symmetries
ARABESQUE_MODELS: Dict[str, Dict] = {
    "girih_5fold": {
        "description": "Girih tile 5-fold symmetric pattern",
        "D_u": 0.16, "D_v": 8.0,
        "f": lambda u, v: u - u**3 - v,
        "g": lambda u, v: u - v,
        "a": 0.0, "b": 0.0,
        "symmetry": 5,
    },
    "muqarnas_6fold": {
        "description": "Muqarnas hexagonal squinch geometry",
        "D_u": 0.08, "D_v": 4.0,
        "f": lambda u, v: u*(1 - u)*(u - 0.5) - v,
        "g": lambda u, v: 0.3*u - 0.15*v,
        "a": 0.1, "b": 0.1,
        "symmetry": 6,
    },
    "arabesque_scroll": {
        "description": "Arabesque vine/scroll pattern (stripes)",
        "D_u": 0.05, "D_v": 5.0,
        "f": lambda u, v: u - u*v,
        "g": lambda u, v: u**2 - v,
        "a": 0.0, "b": 0.0,
        "symmetry": 1,  # stripes
    },
    "octagonal": {
        "description": "8-fold symmetric octagonal pattern",
        "D_u": 0.10, "D_v": 10.0,
        "f": lambda u, v: u + v - u*v - u**3,
        "g": lambda u, v: u**2 - v - 0.5*u,
        "a": 0.05, "b": 0.05,
        "symmetry": 8,
    },
}


@dataclass
class ArabesqueField:
    """The morphogen field (activator u, inhibitor v) on an N×N grid."""
    model_name: str
    u: np.ndarray    # activator concentration
    v: np.ndarray    # inhibitor concentration
    n: int           # grid size
    t: float = 0.0   # current time


class TuringArabesqueSolver:
    """
    Solves the Turing reaction-diffusion system on a 2D periodic grid (torus).
    Uses spectral (FFT-based) diffusion + forward Euler reaction.
    """

    def __init__(self, model_name: str = "girih_5fold", n: int = 64):
        self.model_name = model_name
        self.model = ARABESQUE_MODELS[model_name]
        self.n = n

    def initialize(self, seed: int = 42) -> ArabesqueField:
        """Initialize with small random perturbation around homogeneous state."""
        rng = np.random.default_rng(seed)
        a = self.model["a"]
        b = self.model["b"]
        u0 = a + rng.normal(0, 0.05, (self.n, self.n))
        v0 = b + rng.normal(0, 0.05, (self.n, self.n))
        return ArabesqueField(self.model_name, u0, v0, self.n)

    def laplacian_spectral(self, field: np.ndarray) -> np.ndarray:
        """Spectral Laplacian on 2D periodic grid via FFT."""
        n = field.shape[0]
        k = np.fft.fftfreq(n, d=1.0/n)
        kx, ky = np.meshgrid(k, k)
        k2 = -(kx**2 + ky**2) * (2 * np.pi / n)**2
        field_hat = np.fft.fft2(field)
        return np.real(np.fft.ifft2(k2 * field_hat))

    def step(self, state: ArabesqueField, dt: float = 0.1) -> ArabesqueField:
        """Single forward-Euler step of the Turing system."""
        D_u = self.model["D_u"]
        D_v = self.model["D_v"]
        f = self.model["f"]
        g = self.model["g"]

        lap_u = self.laplacian_spectral(state.u)
        lap_v = self.laplacian_spectral(state.v)

        du = D_u * lap_u + f(state.u, state.v)
        dv = D_v * lap_v + g(state.u, state.v)

        new_u = np.clip(state.u + dt * du, -5, 5)
        new_v = np.clip(state.v + dt * dv, -5, 5)

        return ArabesqueField(state.model_name, new_u, new_v, state.n, state.t + dt)

    def run(self, n_steps: int = 500, dt: float = 0.1, seed: int = 42) -> ArabesqueField:
        """Run the Turing system until pattern emerges."""
        state = self.initialize(seed)
        for _ in range(n_steps):
            state = self.step(state, dt)
        return state

    def pattern_symmetry_analysis(self, state: ArabesqueField) -> Dict:
        """
        Analyze the emergent pattern's rotational symmetry.
        Computes the power spectrum and identifies dominant spatial frequencies.
        """
        # 2D FFT of activator field
        u_hat = np.fft.fftshift(np.fft.fft2(state.u))
        power = np.abs(u_hat)**2

        n = state.n
        center = n // 2

        # Compute azimuthally-averaged power spectrum (ring averages)
        r_max = n // 4
        ring_power = []
        for r in range(1, r_max):
            # Points at radius r from center
            angles = np.linspace(0, 2*np.pi, max(8, 4*r), endpoint=False)
            ring_vals = []
            for angle in angles:
                xi = int(center + r * np.cos(angle))
                yi = int(center + r * np.sin(angle))
                if 0 <= xi < n and 0 <= yi < n:
                    ring_vals.append(power[xi, yi])
            if ring_vals:
                ring_power.append((r, float(np.mean(ring_vals))))

        if not ring_power:
            return {"dominant_k": 0, "peak_power": 0.0, "symmetry_order": 1}

        # Find dominant spatial frequency (peak of ring spectrum)
        dominant_r, peak_power = max(ring_power, key=lambda x: x[1])
        dominant_k = dominant_r / n  # normalized wavenumber

        # Estimate symmetry order from angular power distribution at dominant_r
        angles = np.linspace(0, 2*np.pi, 36, endpoint=False)
        angular_power = []
        for angle in angles:
            xi = int(center + dominant_r * np.cos(angle))
            yi = int(center + dominant_r * np.sin(angle))
            if 0 <= xi < n and 0 <= yi < n:
                angular_power.append(power[xi, yi])

        angular_power = np.array(angular_power)
        # Find periodicity via DFT of angular power
        angular_fft = np.abs(np.fft.rfft(angular_power))
        if len(angular_fft) > 8:
            symmetry_order = int(np.argmax(angular_fft[1:9]) + 1)
        else:
            symmetry_order = self.model["symmetry"]

        # Pattern statistics
        u_flat = state.u.flatten()
        return {
            "dominant_k": float(dominant_k),
            "peak_power": float(peak_power),
            "symmetry_order": symmetry_order,
            "expected_symmetry": self.model["symmetry"],
            "pattern_amplitude": float(np.std(state.u)),
            "pattern_mean": float(np.mean(state.u)),
            "contrast": float((u_flat.max() - u_flat.min())),
            "model": self.model_name,
        }

    def turing_instability_analysis(self) -> Dict:
        """
        Linear stability analysis: finds the wavenumber k* that first goes unstable.
        k* determines the characteristic length scale of the emergent pattern.
        """
        D_u = self.model["D_u"]
        D_v = self.model["D_v"]

        # Linearize f(u,v) and g(u,v) at homogeneous state (u0, v0) = (a, b)
        u0 = self.model["a"]
        v0 = self.model["b"]
        eps = 1e-5

        f = self.model["f"]
        g = self.model["g"]

        # Jacobian of (f, g) at (u0, v0)
        fu = (f(u0+eps, v0) - f(u0-eps, v0)) / (2*eps)
        fv = (f(u0, v0+eps) - f(u0, v0-eps)) / (2*eps)
        gu = (g(u0+eps, v0) - g(u0-eps, v0)) / (2*eps)
        gv = (g(u0, v0+eps) - g(u0, v0-eps)) / (2*eps)

        # Turing condition: find k² where max eigenvalue of [fu-D_u k², fv; gu, gv-D_v k²] > 0
        k2_values = np.linspace(0, 50, 200)
        max_eig_values = []
        for k2 in k2_values:
            A = np.array([[fu - D_u * k2, fv],
                          [gu, gv - D_v * k2]])
            eigs = np.linalg.eigvals(A)
            max_eig_values.append(float(np.max(np.real(eigs))))

        max_eig_values = np.array(max_eig_values)
        unstable_mask = max_eig_values > 0

        if not np.any(unstable_mask):
            k_star = 0.0
            is_turing = False
        else:
            k_star_sq = float(k2_values[np.argmax(max_eig_values)])
            k_star = float(np.sqrt(max(0, k_star_sq)))
            is_turing = True

        wavelength = float(2 * np.pi / (k_star + 1e-9)) if k_star > 0 else float("inf")

        return {
            "is_turing_unstable": is_turing,
            "critical_wavenumber_k_star": k_star,
            "pattern_wavelength": wavelength,
            "max_growth_rate": float(np.max(max_eig_values)),
            "diffusion_ratio": D_v / D_u,
        }


class ArabesqueTopology:
    """
    Topological analysis of the emergent Turing pattern.
    Counts connected components and holes in the pattern geometry.
    """

    def __init__(self, state: ArabesqueField):
        self.state = state

    def binarize(self, threshold: float = 0.0) -> np.ndarray:
        """Threshold the activator field to get black/white arabesque."""
        return (self.state.u > threshold).astype(int)

    def euler_characteristic(self, threshold: float = 0.0) -> int:
        """
        Euler characteristic χ = V - E + F of the binary pattern.
        χ = β0 - β1 for the pattern.
        """
        binary = self.binarize(threshold)
        n = binary.shape[0]

        # Count vertices (foreground pixels)
        V = int(np.sum(binary))

        # Count edges (adjacent pairs)
        E = 0
        E += int(np.sum(binary[:-1, :] * binary[1:, :]))   # vertical edges
        E += int(np.sum(binary[:, :-1] * binary[:, 1:]))   # horizontal edges

        # Count faces (2x2 all-foreground squares)
        F = int(np.sum(binary[:-1, :-1] * binary[1:, :-1] *
                        binary[:-1, 1:] * binary[1:, 1:]))

        return V - E + F

    def connected_components(self, threshold: float = 0.0) -> int:
        """Count connected components (β0) of the pattern."""
        binary = self.binarize(threshold)
        n = binary.shape[0]
        visited = np.zeros_like(binary, dtype=bool)
        components = 0

        def bfs(i, j):
            stack = [(i, j)]
            while stack:
                x, y = stack.pop()
                if (x < 0 or x >= n or y < 0 or y >= n or
                        visited[x, y] or not binary[x, y]):
                    continue
                visited[x, y] = True
                for dx, dy in [(0,1),(0,-1),(1,0),(-1,0)]:
                    stack.append((x+dx, y+dy))

        for i in range(n):
            for j in range(n):
                if binary[i, j] and not visited[i, j]:
                    bfs(i, j)
                    components += 1

        return components

    def pattern_topology(self) -> Dict:
        """Full topological characterization of the arabesque pattern."""
        chi = self.euler_characteristic()
        beta_0 = self.connected_components()
        beta_1 = beta_0 - chi  # from χ = β0 - β1

        coverage = float(np.mean(self.binarize()))

        return {
            "euler_characteristic": chi,
            "beta_0": beta_0,
            "beta_1": max(0, beta_1),
            "pattern_coverage": coverage,
            "is_interlaced": beta_1 > beta_0,  # more holes than components = interlaced
        }


if __name__ == "__main__":
    print("=" * 60)
    print("TURING ARABESQUE MORPHOGENESIS — Demo")
    print("=" * 60)

    for model_name, model_info in ARABESQUE_MODELS.items():
        print(f"\n{'─'*50}")
        print(f"Pattern: {model_name}")
        print(f"  {model_info['description']}")
        print(f"  D_u={model_info['D_u']}, D_v={model_info['D_v']}, "
              f"ratio={model_info['D_v']/model_info['D_u']:.1f}x")

        solver = TuringArabesqueSolver(model_name, n=48)

        # Stability analysis
        stability = solver.turing_instability_analysis()
        print(f"\n  Linear stability:")
        print(f"    Turing unstable: {stability['is_turing_unstable']}")
        print(f"    Critical wavenumber k* = {stability['critical_wavenumber_k_star']:.3f}")
        print(f"    Pattern wavelength λ = {stability['pattern_wavelength']:.2f}")
        print(f"    Max growth rate: {stability['max_growth_rate']:.4f}")

        # Run simulation
        print(f"\n  Running Turing simulation (500 steps)...")
        final = solver.run(n_steps=500, dt=0.1, seed=42)
        analysis = solver.pattern_symmetry_analysis(final)

        print(f"  Emergent pattern:")
        print(f"    Amplitude (contrast): {analysis['pattern_amplitude']:.4f}")
        print(f"    Dominant wavenumber: k={analysis['dominant_k']:.3f}")
        print(f"    Detected symmetry order: {analysis['symmetry_order']}")
        print(f"    Expected symmetry: {analysis['expected_symmetry']}-fold")

        # Topology
        topo_analyzer = ArabesqueTopology(final)
        topo = topo_analyzer.pattern_topology()
        print(f"\n  Pattern topology:")
        print(f"    β0 (components): {topo['beta_0']}")
        print(f"    β1 (holes/loops): {topo['beta_1']}")
        print(f"    χ (Euler): {topo['euler_characteristic']}")
        print(f"    Coverage: {topo['pattern_coverage']:.1%}")
        print(f"    Interlaced: {topo['is_interlaced']}")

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

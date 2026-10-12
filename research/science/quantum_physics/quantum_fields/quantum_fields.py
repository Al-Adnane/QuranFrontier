"""
Quantum Field Theory
====================
Scalar field mode expansion, vacuum energy, and Casimir effect.

Implements:
- Free scalar field mode expansion φ(x,t) = Σ_k (a_k u_k + a_k† u_k*)
- Vacuum energy computation with UV cutoff regularization
- Casimir effect: force between parallel conducting plates
- Zero-point energy density
"""

import numpy as np
from typing import Dict, Optional, Tuple


class QuantumFieldTheory:
    """Quantum field theory computations for free scalar fields.

    Works in natural units (ℏ = c = 1) unless otherwise specified.
    """

    def __init__(self, hbar: float = 1.0, c: float = 1.0):
        """Initialize QFT calculator.

        Args:
            hbar: Reduced Planck constant.
            c: Speed of light.
        """
        self.hbar = hbar
        self.c = c

    # ------------------------------------------------------------------ #
    #  Mode expansion                                                     #
    # ------------------------------------------------------------------ #

    def mode_frequency(self, k: np.ndarray, mass: float = 0.0) -> np.ndarray:
        """Relativistic dispersion relation ω_k = √(k² c² + m² c⁴ / ℏ²).

        Args:
            k: Wave vector magnitudes (array).
            mass: Particle mass.

        Returns:
            Angular frequencies for each mode.
        """
        return np.sqrt(k**2 * self.c**2 + (mass * self.c**2 / self.hbar) ** 2)

    def scalar_field(
        self,
        x: np.ndarray,
        t: float,
        L: float,
        n_modes: int = 50,
        mass: float = 0.0,
    ) -> np.ndarray:
        """Evaluate classical scalar field mode expansion in 1D box of length L.

        φ(x,t) = Σ_n A_n sin(k_n x) cos(ω_n t) for a box with Dirichlet BC.

        Uses random mode amplitudes A_n ~ 1/√(ω_n) to mimic vacuum fluctuations.

        Args:
            x: Spatial positions.
            t: Time.
            L: Box length.
            n_modes: Number of modes to include.
            mass: Scalar field mass.

        Returns:
            Field values φ(x, t).
        """
        phi = np.zeros_like(x, dtype=float)
        for n in range(1, n_modes + 1):
            k_n = n * np.pi / L
            omega_n = self.mode_frequency(np.array([k_n]), mass)[0]
            # Vacuum amplitude ~ 1/sqrt(2 omega_n L)
            A_n = 1.0 / np.sqrt(2.0 * omega_n * L)
            phi += A_n * np.sin(k_n * x) * np.cos(omega_n * t)
        return phi

    # ------------------------------------------------------------------ #
    #  Vacuum energy                                                      #
    # ------------------------------------------------------------------ #

    def vacuum_energy_1d(
        self,
        L: float,
        n_max: int = 1000,
        mass: float = 0.0,
    ) -> float:
        """Zero-point energy in a 1D box: E_0 = (ℏ/2) Σ_n ω_n.

        Uses hard cutoff at mode n_max for regularization.

        Args:
            L: Box length.
            n_max: UV cutoff (max mode number).
            mass: Field mass.

        Returns:
            Total vacuum energy.
        """
        ns = np.arange(1, n_max + 1)
        k_ns = ns * np.pi / L
        omega_ns = self.mode_frequency(k_ns, mass)
        return float(0.5 * self.hbar * np.sum(omega_ns))

    def vacuum_energy_density_3d(self, k_max: float, mass: float = 0.0) -> float:
        """Vacuum energy density in 3D with spherical UV cutoff.

        ε = (1/2) ∫₀^{k_max} (4πk²/(2π)³) ℏω_k dk

        Args:
            k_max: UV momentum cutoff.
            mass: Field mass.

        Returns:
            Vacuum energy density.
        """
        n_points = 10000
        k = np.linspace(0, k_max, n_points + 1)[1:]  # avoid k=0
        dk = k_max / n_points
        omega_k = self.mode_frequency(k, mass)
        integrand = (4 * np.pi * k**2) / (2 * np.pi) ** 3 * 0.5 * self.hbar * omega_k
        return float(np.sum(integrand) * dk)

    # ------------------------------------------------------------------ #
    #  Casimir effect                                                     #
    # ------------------------------------------------------------------ #

    def casimir_energy_per_area(self, d: float) -> float:
        """Casimir energy per unit area between two parallel conducting plates.

        E/A = -π² ℏ c / (720 d³)

        This is the regularized (zeta-function) result for a massless scalar
        field in 3+1 dimensions.

        Args:
            d: Plate separation.

        Returns:
            Energy per unit area (negative = attractive).
        """
        return -np.pi**2 * self.hbar * self.c / (720.0 * d**3)

    def casimir_force_per_area(self, d: float) -> float:
        """Casimir force per unit area: F/A = -dE/d(d) / A.

        F/A = -π² ℏ c / (240 d⁴)

        Args:
            d: Plate separation.

        Returns:
            Force per unit area (negative = attractive).
        """
        return -np.pi**2 * self.hbar * self.c / (240.0 * d**4)

    def casimir_energy_numerical(self, d: float, n_max: int = 5000) -> float:
        """Numerically compute Casimir energy via zeta regularization.

        E/A = (ℏ c π² / (2d³)) Σ_{n=1}^{n_max} n  regularized with
        ζ(-1) = -1/12, giving E/A = -π² ℏ c / (720 d³).

        This demonstrates the regularization by direct summation with
        exponential damping exp(-εn) and then taking ε → 0.

        Args:
            d: Plate separation.
            n_max: Cutoff for the sum.

        Returns:
            Regularized Casimir energy per unit area.
        """
        epsilon = 1e-4  # damping parameter
        ns = np.arange(1, n_max + 1, dtype=float)
        # Regularized sum Σ n exp(-εn) → 1/ε² - 1/12 + O(ε)
        # Subtract the divergent part to get the finite Casimir contribution
        reg_sum = np.sum(ns * np.exp(-epsilon * ns))
        # Analytic: Σ n e^{-εn} = e^{-ε}/(1-e^{-ε})² ≈ 1/ε² - 1/12
        div_part = 1.0 / epsilon**2
        finite_part = reg_sum - div_part
        prefactor = self.hbar * self.c * np.pi**2 / (2.0 * d**3)
        return float(prefactor * finite_part)

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        plate_separation: float = 1e-6,
        box_length: float = 1.0,
        n_modes: int = 100,
        mass: float = 0.0,
    ) -> Dict:
        """Run QFT computations: vacuum energy, Casimir effect, field modes.

        Args:
            plate_separation: Distance between Casimir plates (meters).
            box_length: 1D box length for mode expansion.
            n_modes: Number of field modes.
            mass: Scalar field mass.

        Returns:
            Dict with vacuum energy, Casimir results, field snapshot.
        """
        # Casimir effect
        casimir_E = self.casimir_energy_per_area(plate_separation)
        casimir_F = self.casimir_force_per_area(plate_separation)
        casimir_numerical = self.casimir_energy_numerical(plate_separation)

        # Vacuum energy in 1D box
        vac_energy = self.vacuum_energy_1d(box_length, n_max=n_modes, mass=mass)

        # Field snapshot
        x = np.linspace(0, box_length, 200)
        phi = self.scalar_field(x, t=0.0, L=box_length, n_modes=min(n_modes, 50), mass=mass)

        return {
            "casimir": {
                "plate_separation": plate_separation,
                "energy_per_area_analytic": casimir_E,
                "force_per_area": casimir_F,
                "energy_per_area_numerical": casimir_numerical,
                "force_is_attractive": casimir_F < 0,
            },
            "vacuum_energy": {
                "box_length": box_length,
                "n_modes": n_modes,
                "total_zero_point_energy": vac_energy,
                "energy_per_mode_avg": vac_energy / n_modes,
            },
            "field_snapshot": {
                "x_range": [0.0, box_length],
                "n_points": 200,
                "phi_max": float(np.max(phi)),
                "phi_min": float(np.min(phi)),
                "phi_rms": float(np.sqrt(np.mean(phi**2))),
            },
        }

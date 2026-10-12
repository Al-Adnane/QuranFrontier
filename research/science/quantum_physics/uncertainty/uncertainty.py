"""
Heisenberg Uncertainty Principle
================================
Position-momentum and energy-time uncertainty computations.

Implements:
- Generalized uncertainty relation ΔA ΔB >= |⟨[A,B]⟩|/2
- Position-momentum: Δx Δp >= ℏ/2
- Energy-time: ΔE Δt >= ℏ/2
- Minimum uncertainty states (Gaussian wave packets)
- Squeezed states
"""

import numpy as np
from typing import Dict, Optional, Tuple


class HeisenbergUncertainty:
    """Heisenberg uncertainty principle computations.

    All computations use SI units by default (hbar = 1.055e-34 J s).
    Set hbar=1 for natural units.
    """

    def __init__(self, hbar: float = 1.0545718e-34):
        """Initialize with reduced Planck constant.

        Args:
            hbar: Reduced Planck constant (J s). Default: SI value.
        """
        self.hbar = hbar

    # ------------------------------------------------------------------ #
    #  Uncertainty products                                               #
    # ------------------------------------------------------------------ #

    def position_momentum_bound(self) -> float:
        """Minimum uncertainty product Δx Δp >= ℏ/2.

        Returns:
            Lower bound ℏ/2.
        """
        return self.hbar / 2.0

    def energy_time_bound(self) -> float:
        """Minimum energy-time uncertainty ΔE Δt >= ℏ/2.

        Returns:
            Lower bound ℏ/2.
        """
        return self.hbar / 2.0

    def uncertainty_product(self, psi: np.ndarray, A: np.ndarray, B: np.ndarray) -> Dict:
        """Compute ΔA ΔB and verify the generalized uncertainty relation.

        ΔA ΔB >= |⟨[A, B]⟩| / 2

        Args:
            psi: State vector (normalized).
            A: Hermitian operator matrix.
            B: Hermitian operator matrix.

        Returns:
            Dict with ΔA, ΔB, product, bound, and whether saturated.
        """
        psi = psi / np.linalg.norm(psi)

        # Expectation values
        exp_A = np.real(psi.conj() @ A @ psi)
        exp_B = np.real(psi.conj() @ B @ psi)
        exp_A2 = np.real(psi.conj() @ (A @ A) @ psi)
        exp_B2 = np.real(psi.conj() @ (B @ B) @ psi)

        delta_A = np.sqrt(max(0, exp_A2 - exp_A**2))
        delta_B = np.sqrt(max(0, exp_B2 - exp_B**2))
        product = delta_A * delta_B

        # Commutator bound
        commutator = A @ B - B @ A
        exp_comm = psi.conj() @ commutator @ psi
        bound = abs(exp_comm) / 2.0

        return {
            "delta_A": float(delta_A),
            "delta_B": float(delta_B),
            "product": float(product),
            "lower_bound": float(bound),
            "satisfies_uncertainty": product >= bound - 1e-15,
            "is_minimum_uncertainty": abs(product - bound) < 1e-10 * max(bound, 1e-30),
        }

    # ------------------------------------------------------------------ #
    #  Gaussian (minimum uncertainty) wave packets                        #
    # ------------------------------------------------------------------ #

    def gaussian_wavepacket(
        self,
        x: np.ndarray,
        x0: float = 0.0,
        sigma_x: float = 1.0,
        p0: float = 0.0,
    ) -> np.ndarray:
        """Gaussian wave packet (minimum uncertainty state).

        ψ(x) = (2πσ²)^{-1/4} exp(-(x-x0)²/(4σ²)) exp(ip0 x/ℏ)

        Satisfies Δx Δp = ℏ/2 exactly.

        Args:
            x: Position array.
            x0: Center position.
            sigma_x: Position uncertainty (std dev).
            p0: Mean momentum.

        Returns:
            Complex wave function values.
        """
        norm = (2 * np.pi * sigma_x**2) ** (-0.25)
        gaussian = np.exp(-((x - x0) ** 2) / (4 * sigma_x**2))
        phase = np.exp(1j * p0 * x / self.hbar)
        return norm * gaussian * phase

    def gaussian_uncertainties(self, sigma_x: float) -> Dict:
        """Uncertainties for a Gaussian wave packet.

        Δx = σ_x,  Δp = ℏ/(2σ_x),  product = ℏ/2 exactly.

        Args:
            sigma_x: Position standard deviation.

        Returns:
            Dict with Δx, Δp, product, bound.
        """
        delta_x = sigma_x
        delta_p = self.hbar / (2.0 * sigma_x)
        product = delta_x * delta_p
        bound = self.hbar / 2.0

        return {
            "delta_x": delta_x,
            "delta_p": delta_p,
            "product": product,
            "bound": bound,
            "is_minimum_uncertainty": abs(product - bound) < 1e-30 * bound + 1e-50,
            "ratio_to_bound": product / bound,
        }

    def time_evolved_gaussian(
        self,
        x: np.ndarray,
        t: float,
        sigma_x0: float,
        mass: float,
        x0: float = 0.0,
        p0: float = 0.0,
    ) -> Tuple[np.ndarray, float]:
        """Free-particle Gaussian wave packet at time t.

        The width spreads: σ(t) = σ_0 √(1 + (ℏt/(2mσ_0²))²)

        Args:
            x: Position array.
            t: Time.
            sigma_x0: Initial position uncertainty.
            mass: Particle mass.
            x0: Initial center.
            p0: Initial momentum.

        Returns:
            Tuple of (wave function, current sigma_x).
        """
        spread_factor = 1 + (self.hbar * t / (2 * mass * sigma_x0**2)) ** 2
        sigma_t = sigma_x0 * np.sqrt(spread_factor)
        x_t = x0 + p0 * t / mass

        # Complex width parameter
        alpha = sigma_x0**2 + 1j * self.hbar * t / (2 * mass)
        norm = (2 * np.pi * abs(alpha) ** 2) ** (-0.25) * (sigma_x0**2 / alpha) ** 0.25
        psi = norm * np.exp(-((x - x_t) ** 2) / (4 * alpha)) * np.exp(1j * p0 * x / self.hbar)

        return psi, sigma_t

    # ------------------------------------------------------------------ #
    #  Squeezed states                                                    #
    # ------------------------------------------------------------------ #

    def squeezed_uncertainties(self, sigma_x: float, squeeze_factor: float) -> Dict:
        """Uncertainties for a squeezed state.

        Δx_squeezed = σ_x * e^{-r},  Δp_squeezed = (ℏ/2σ_x) * e^{r}
        where r is the squeeze parameter. Product = ℏ/2 (still minimum).

        Args:
            sigma_x: Base position uncertainty.
            squeeze_factor: Squeeze parameter r (>0 squeezes x, stretches p).

        Returns:
            Dict with squeezed uncertainties.
        """
        r = squeeze_factor
        delta_x = sigma_x * np.exp(-r)
        delta_p = (self.hbar / (2 * sigma_x)) * np.exp(r)
        product = delta_x * delta_p
        bound = self.hbar / 2.0

        return {
            "squeeze_parameter": r,
            "delta_x": delta_x,
            "delta_p": delta_p,
            "product": product,
            "bound": bound,
            "is_minimum_uncertainty": abs(product - bound) / bound < 1e-10,
            "x_compression_factor": np.exp(-r),
            "p_expansion_factor": np.exp(r),
        }

    # ------------------------------------------------------------------ #
    #  Energy-time uncertainty                                            #
    # ------------------------------------------------------------------ #

    def energy_time_uncertainty(self, delta_E: float) -> Dict:
        """Minimum time for a state to evolve distinguishably.

        Δt >= ℏ / (2 ΔE)

        Args:
            delta_E: Energy uncertainty (J).

        Returns:
            Dict with minimum time and related quantities.
        """
        delta_t_min = self.hbar / (2.0 * delta_E)
        # Natural linewidth for spontaneous emission
        linewidth = delta_E / self.hbar  # angular frequency width

        return {
            "delta_E_J": delta_E,
            "min_delta_t_s": delta_t_min,
            "natural_linewidth_rad_s": linewidth,
            "natural_linewidth_Hz": linewidth / (2 * np.pi),
            "product": delta_E * delta_t_min,
            "bound": self.hbar / 2.0,
        }

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        sigma_x: float = 1e-10,
        mass: float = 9.109e-31,
        delta_E: float = 1.602e-19,
        squeeze_r: float = 0.5,
    ) -> Dict:
        """Run comprehensive uncertainty principle analysis.

        Args:
            sigma_x: Position uncertainty (m). Default: 1 Angstrom.
            mass: Particle mass (kg). Default: electron mass.
            delta_E: Energy uncertainty (J). Default: 1 eV.
            squeeze_r: Squeeze parameter for squeezed state analysis.

        Returns:
            Full results dict.
        """
        gauss = self.gaussian_uncertainties(sigma_x)
        squeezed = self.squeezed_uncertainties(sigma_x, squeeze_r)
        energy_time = self.energy_time_uncertainty(delta_E)

        # Wave packet spreading
        x = np.linspace(-5 * sigma_x, 5 * sigma_x, 500)
        psi_0 = self.gaussian_wavepacket(x, sigma_x=sigma_x)
        prob_0 = np.abs(psi_0) ** 2

        # Time for width to double
        t_double = 2 * mass * sigma_x**2 * np.sqrt(3) / self.hbar
        _, sigma_at_double = self.time_evolved_gaussian(
            x, t_double, sigma_x, mass
        )

        # Verify uncertainty with discrete position/momentum operators
        N = 64
        dx = 10 * sigma_x / N
        x_op = np.diag(np.linspace(-5 * sigma_x, 5 * sigma_x, N))
        # Momentum operator: p = -iℏ d/dx via finite differences
        p_op = np.zeros((N, N), dtype=complex)
        for i in range(N):
            if i > 0:
                p_op[i, i - 1] = -1j * self.hbar / (2 * dx)
            if i < N - 1:
                p_op[i, i + 1] = 1j * self.hbar / (2 * dx)
        # Make Hermitian
        p_op = (p_op + p_op.conj().T) / 2

        psi_discrete = self.gaussian_wavepacket(
            np.linspace(-5 * sigma_x, 5 * sigma_x, N), sigma_x=sigma_x
        )
        psi_discrete /= np.linalg.norm(psi_discrete)
        up = self.uncertainty_product(psi_discrete, x_op, p_op)

        return {
            "gaussian_wavepacket": gauss,
            "squeezed_state": squeezed,
            "energy_time": energy_time,
            "wavepacket_spreading": {
                "initial_sigma_m": sigma_x,
                "time_to_double_s": t_double,
                "sigma_at_double_m": sigma_at_double,
                "spreading_ratio": sigma_at_double / sigma_x,
            },
            "discrete_verification": up,
            "fundamental_bound": self.hbar / 2.0,
        }

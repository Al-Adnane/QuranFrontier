"""
Wave-Particle Duality
=====================
Double-slit interference and which-path information trade-off.

Implements:
- Double-slit intensity pattern (wave behavior)
- Single-photon detection simulation (particle behavior)
- Which-path information vs fringe visibility (Englert duality)
- de Broglie wavelength computation
- Davisson-Germer electron diffraction
"""

import numpy as np
from typing import Dict, Optional, Tuple

# Physical constants (SI)
H_PLANCK = 6.62607015e-34   # Planck constant (J s)
HBAR = H_PLANCK / (2 * np.pi)
C_LIGHT = 299_792_458.0     # speed of light (m/s)
M_ELECTRON = 9.10938e-31    # electron mass (kg)


class WaveParticleDuality:
    """Wave-particle duality computations.

    Models the transition between wave (interference) and particle
    (which-path) behavior using the Englert-Greenberger duality relation.
    """

    def __init__(self, h: float = H_PLANCK, c: float = C_LIGHT):
        """Initialize with physical constants.

        Args:
            h: Planck constant.
            c: Speed of light.
        """
        self.h = h
        self.hbar = h / (2 * np.pi)
        self.c = c

    # ------------------------------------------------------------------ #
    #  de Broglie relations                                               #
    # ------------------------------------------------------------------ #

    def de_broglie_wavelength(self, momentum: float) -> float:
        """de Broglie wavelength λ = h/p.

        Args:
            momentum: Particle momentum (kg m/s).

        Returns:
            Wavelength (m).
        """
        return self.h / momentum

    def de_broglie_from_energy(self, kinetic_energy: float, mass: float) -> float:
        """de Broglie wavelength from kinetic energy (non-relativistic).

        λ = h / √(2mE)

        Args:
            kinetic_energy: Kinetic energy (J).
            mass: Particle mass (kg).

        Returns:
            Wavelength (m).
        """
        p = np.sqrt(2 * mass * kinetic_energy)
        return self.h / p

    def photon_wavelength(self, energy: float) -> float:
        """Photon wavelength from energy: λ = hc/E.

        Args:
            energy: Photon energy (J).

        Returns:
            Wavelength (m).
        """
        return self.h * self.c / energy

    # ------------------------------------------------------------------ #
    #  Double-slit pattern                                                #
    # ------------------------------------------------------------------ #

    def double_slit_intensity(
        self,
        x: np.ndarray,
        d: float,
        wavelength: float,
        L: float,
        a: float = 0.0,
    ) -> np.ndarray:
        """Double-slit interference + diffraction intensity.

        I(θ) = I_0 cos²(πd sinθ/λ) sinc²(πa sinθ/λ)

        For small angles: sinθ ≈ x/L.

        Args:
            x: Detector positions (m).
            d: Slit separation (m).
            wavelength: Particle wavelength (m).
            L: Screen distance (m).
            a: Slit width (m). 0 = point slits.

        Returns:
            Normalized intensity pattern.
        """
        sin_theta = x / np.sqrt(x**2 + L**2)

        # Two-slit interference
        phase = np.pi * d * sin_theta / wavelength
        interference = np.cos(phase) ** 2

        # Single-slit diffraction envelope
        if a > 0:
            beta = np.pi * a * sin_theta / wavelength
            # Avoid division by zero
            with np.errstate(divide="ignore", invalid="ignore"):
                envelope = np.where(
                    np.abs(beta) < 1e-12,
                    1.0,
                    (np.sin(beta) / beta) ** 2,
                )
        else:
            envelope = np.ones_like(x)

        pattern = interference * envelope
        pmax = np.max(pattern)
        if pmax > 0:
            pattern /= pmax
        return pattern

    def single_slit_diffraction(
        self, x: np.ndarray, a: float, wavelength: float, L: float
    ) -> np.ndarray:
        """Single-slit Fraunhofer diffraction pattern.

        I(x) = sinc²(πa x/(λL))

        Args:
            x: Detector positions.
            a: Slit width.
            wavelength: Wavelength.
            L: Screen distance.

        Returns:
            Normalized intensity.
        """
        beta = np.pi * a * x / (wavelength * L)
        with np.errstate(divide="ignore", invalid="ignore"):
            pattern = np.where(np.abs(beta) < 1e-12, 1.0, (np.sin(beta) / beta) ** 2)
        return pattern

    # ------------------------------------------------------------------ #
    #  Particle detection simulation                                      #
    # ------------------------------------------------------------------ #

    def simulate_detections(
        self,
        x: np.ndarray,
        intensity: np.ndarray,
        n_particles: int = 10000,
        seed: int = 42,
    ) -> np.ndarray:
        """Simulate single-particle detections from an intensity distribution.

        Each particle lands at a position sampled from I(x), building up
        the interference pattern one click at a time.

        Args:
            x: Position array.
            intensity: Probability distribution (will be normalized).
            n_particles: Number of particles to simulate.
            seed: Random seed.

        Returns:
            Array of detected positions.
        """
        rng = np.random.default_rng(seed)
        prob = intensity / np.sum(intensity)
        indices = rng.choice(len(x), size=n_particles, p=prob)
        return x[indices]

    # ------------------------------------------------------------------ #
    #  Which-path vs visibility                                           #
    # ------------------------------------------------------------------ #

    def englert_duality(self, distinguishability: float) -> Dict:
        """Englert-Greenberger duality relation V² + D² <= 1.

        Args:
            distinguishability: Path information D in [0, 1].

        Returns:
            Dict with max visibility, D², V², and their sum.
        """
        D = float(np.clip(distinguishability, 0.0, 1.0))
        V_max = np.sqrt(1.0 - D**2)
        return {
            "distinguishability_D": D,
            "max_visibility_V": float(V_max),
            "D_squared": D**2,
            "V_squared": float(V_max**2),
            "sum_D2_V2": D**2 + float(V_max**2),
            "mode": "particle" if D > 0.9 else ("wave" if D < 0.1 else "intermediate"),
        }

    def partial_which_path(
        self,
        x: np.ndarray,
        d: float,
        wavelength: float,
        L: float,
        D: float,
    ) -> np.ndarray:
        """Double-slit pattern with partial which-path information.

        When path information D is obtained, visibility drops:
        I(x) = I_incoherent + V * I_interference

        where V = √(1 - D²).

        Args:
            x: Detector positions.
            d: Slit separation.
            wavelength: Wavelength.
            L: Screen distance.
            D: Path distinguishability in [0, 1].

        Returns:
            Modified intensity pattern.
        """
        V = np.sqrt(1.0 - np.clip(D, 0, 1) ** 2)
        sin_theta = x / np.sqrt(x**2 + L**2)
        phase = 2 * np.pi * d * sin_theta / wavelength

        # I = 1 + V cos(phase), normalized
        pattern = 1.0 + V * np.cos(phase)
        pattern /= np.max(pattern)
        return pattern

    def fringe_visibility(self, intensity: np.ndarray) -> float:
        """Compute fringe visibility V = (I_max - I_min)/(I_max + I_min).

        Args:
            intensity: Intensity array.

        Returns:
            Visibility in [0, 1].
        """
        I_max = np.max(intensity)
        I_min = np.min(intensity)
        denom = I_max + I_min
        if denom == 0:
            return 0.0
        return float((I_max - I_min) / denom)

    # ------------------------------------------------------------------ #
    #  Davisson-Germer                                                    #
    # ------------------------------------------------------------------ #

    def davisson_germer(
        self,
        V_accel: float,
        d_lattice: float,
        n_order: int = 1,
    ) -> Dict:
        """Davisson-Germer electron diffraction.

        Electrons accelerated through voltage V have:
        λ = h / √(2 m_e e V)

        Bragg condition: nλ = 2d sin(θ)

        Args:
            V_accel: Accelerating voltage (V).
            d_lattice: Crystal lattice spacing (m).
            n_order: Diffraction order.

        Returns:
            Dict with wavelength, Bragg angle, etc.
        """
        e_charge = 1.602176634e-19
        KE = e_charge * V_accel
        wavelength = self.de_broglie_from_energy(KE, M_ELECTRON)

        sin_theta = n_order * wavelength / (2 * d_lattice)
        if abs(sin_theta) <= 1.0:
            theta_rad = np.arcsin(sin_theta)
            theta_deg = np.degrees(theta_rad)
            diffraction_possible = True
        else:
            theta_rad = None
            theta_deg = None
            diffraction_possible = False

        return {
            "voltage_V": V_accel,
            "kinetic_energy_eV": V_accel,
            "de_broglie_wavelength_m": wavelength,
            "de_broglie_wavelength_nm": wavelength * 1e9,
            "lattice_spacing_m": d_lattice,
            "diffraction_order": n_order,
            "bragg_angle_rad": theta_rad,
            "bragg_angle_deg": theta_deg,
            "diffraction_possible": diffraction_possible,
        }

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        slit_separation: float = 1e-4,
        slit_width: float = 2e-5,
        wavelength: float = 500e-9,
        screen_distance: float = 1.0,
        n_particles: int = 50000,
        which_path_D: float = 0.0,
    ) -> Dict:
        """Run full wave-particle duality analysis.

        Args:
            slit_separation: Distance between slits (m).
            slit_width: Width of each slit (m).
            wavelength: Particle/photon wavelength (m).
            screen_distance: Distance to detector (m).
            n_particles: Particles for detection simulation.
            which_path_D: Path distinguishability [0=wave, 1=particle].

        Returns:
            Comprehensive results dict.
        """
        x = np.linspace(-0.02, 0.02, 2000)

        # Full wave pattern (no which-path)
        wave_pattern = self.double_slit_intensity(
            x, slit_separation, wavelength, screen_distance, slit_width
        )
        wave_vis = self.fringe_visibility(wave_pattern)

        # Pattern with partial which-path info
        wp_pattern = self.partial_which_path(
            x, slit_separation, wavelength, screen_distance, which_path_D
        )
        wp_vis = self.fringe_visibility(wp_pattern)

        # Particle detection simulation
        detections = self.simulate_detections(x, wave_pattern, n_particles)

        # Duality relation
        duality = self.englert_duality(which_path_D)

        # Davisson-Germer example (54V electrons on nickel)
        dg = self.davisson_germer(V_accel=54.0, d_lattice=0.091e-9)

        # Sweep D from 0 to 1
        D_sweep = np.linspace(0, 1, 21)
        duality_curve = []
        for D_val in D_sweep:
            pat = self.partial_which_path(
                x, slit_separation, wavelength, screen_distance, float(D_val)
            )
            vis = self.fringe_visibility(pat)
            duality_curve.append({
                "D": float(D_val),
                "V_measured": vis,
                "V_theoretical": float(np.sqrt(1 - D_val**2)),
            })

        return {
            "wave_behavior": {
                "slit_separation_m": slit_separation,
                "slit_width_m": slit_width,
                "wavelength_m": wavelength,
                "screen_distance_m": screen_distance,
                "fringe_visibility": wave_vis,
                "pattern_n_points": len(x),
            },
            "particle_behavior": {
                "n_particles": n_particles,
                "detection_mean": float(np.mean(detections)),
                "detection_std": float(np.std(detections)),
            },
            "which_path_analysis": {
                "distinguishability": which_path_D,
                "visibility_with_wp": wp_vis,
                "duality": duality,
            },
            "duality_curve": duality_curve,
            "davisson_germer": dg,
        }

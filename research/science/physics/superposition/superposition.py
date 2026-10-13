"""
Quantum Superposition
=====================
N-state superposition, measurement collapse, and interference.

Implements:
- N-state superposition state construction
- Born rule measurement probabilities
- Interference pattern computation (Mach-Zehnder style)
- Visibility V = (I_max - I_min) / (I_max + I_min)
- Density matrix formalism for mixed states
"""

import numpy as np
from typing import Dict, List, Optional, Tuple


class QuantumSuperposition:
    """Quantum superposition and interference computations.

    Handles pure and mixed states, measurement collapse statistics,
    and interference visibility.
    """

    def __init__(self, n_states: int = 2):
        """Initialize with the dimension of the Hilbert space.

        Args:
            n_states: Number of basis states.
        """
        self.n_states = n_states

    def create_state(self, amplitudes: Optional[np.ndarray] = None) -> np.ndarray:
        """Create a normalized state vector.

        Args:
            amplitudes: Complex amplitudes. None = equal superposition.

        Returns:
            Normalized state vector.
        """
        if amplitudes is None:
            psi = np.ones(self.n_states, dtype=complex) / np.sqrt(self.n_states)
        else:
            psi = np.array(amplitudes, dtype=complex)
            psi /= np.linalg.norm(psi)
        return psi

    def measurement_probabilities(self, psi: np.ndarray) -> np.ndarray:
        """Born rule: P(i) = |⟨i|ψ⟩|².

        Args:
            psi: State vector.

        Returns:
            Array of measurement probabilities.
        """
        return np.abs(psi) ** 2

    def collapse(self, psi: np.ndarray, outcome: int) -> np.ndarray:
        """Post-measurement state after observing outcome |i⟩.

        Args:
            psi: Pre-measurement state.
            outcome: Measured basis state index.

        Returns:
            Collapsed state vector (basis state |outcome⟩).
        """
        collapsed = np.zeros(len(psi), dtype=complex)
        collapsed[outcome] = 1.0
        return collapsed

    def simulate_measurements(
        self, psi: np.ndarray, n_shots: int = 10000, seed: int = 42
    ) -> Dict:
        """Simulate repeated measurements via Born rule sampling.

        Args:
            psi: State vector.
            n_shots: Number of measurement repetitions.
            seed: Random seed.

        Returns:
            Dict with counts and frequencies per outcome.
        """
        rng = np.random.default_rng(seed)
        probs = self.measurement_probabilities(psi)
        outcomes = rng.choice(len(psi), size=n_shots, p=probs)
        unique, counts = np.unique(outcomes, return_counts=True)
        count_dict = {int(u): int(c) for u, c in zip(unique, counts)}
        freq_dict = {int(u): c / n_shots for u, c in zip(unique, counts)}
        return {
            "n_shots": n_shots,
            "counts": count_dict,
            "frequencies": freq_dict,
            "theoretical_probs": probs.tolist(),
        }

    def density_matrix(self, psi: np.ndarray) -> np.ndarray:
        """Pure state density matrix ρ = |ψ⟩⟨ψ|.

        Args:
            psi: State vector.

        Returns:
            Density matrix.
        """
        return np.outer(psi, psi.conj())

    def mixed_state(
        self, states: List[np.ndarray], weights: List[float]
    ) -> np.ndarray:
        """Create a mixed state density matrix ρ = Σ_i w_i |ψ_i⟩⟨ψ_i|.

        Args:
            states: List of state vectors.
            weights: Classical probabilities (must sum to 1).

        Returns:
            Mixed state density matrix.
        """
        n = len(states[0])
        rho = np.zeros((n, n), dtype=complex)
        for psi, w in zip(states, weights):
            rho += w * np.outer(psi, psi.conj())
        return rho

    def purity(self, rho: np.ndarray) -> float:
        """Purity Tr(ρ²). Equal to 1 for pure states, 1/d for maximally mixed.

        Args:
            rho: Density matrix.

        Returns:
            Purity value.
        """
        return float(np.real(np.trace(rho @ rho)))

    # ------------------------------------------------------------------ #
    #  Interference                                                       #
    # ------------------------------------------------------------------ #

    def mach_zehnder_interference(
        self, phase: np.ndarray, reflectivity: float = 0.5
    ) -> np.ndarray:
        """Mach-Zehnder interferometer output intensity.

        A 50/50 beamsplitter followed by a phase shift φ and another
        50/50 beamsplitter:  I(φ) = R(1-R)(1 + cos(φ)) where R is reflectivity.

        For ideal R=0.5: I(φ) = (1 + cos(φ))/4 ... but normalized:
        I(φ) = cos²(φ/2) for one output port.

        Args:
            phase: Array of phase values.
            reflectivity: Beamsplitter reflectivity (0 to 1).

        Returns:
            Output intensities.
        """
        R = reflectivity
        T = 1 - R
        # Transfer matrix approach
        intensity = R * T * (1 + np.cos(phase)) + (R - T) ** 2 / 4 * (1 - np.cos(phase))
        # Normalize to max = 1
        i_max = np.max(intensity)
        if i_max > 0:
            intensity /= i_max
        return intensity

    def double_slit_pattern(
        self,
        x: np.ndarray,
        slit_separation: float,
        wavelength: float,
        screen_distance: float,
        slit_width: float = 0.0,
    ) -> np.ndarray:
        """Double-slit interference intensity pattern.

        I(x) = I_0 cos²(π d x / (λ L)) * sinc²(π a x / (λ L))

        where d = slit separation, a = slit width, L = screen distance.

        Args:
            x: Positions on the detection screen.
            slit_separation: Distance between slit centers (d).
            wavelength: de Broglie wavelength (λ).
            screen_distance: Distance to screen (L).
            slit_width: Width of each slit (a). 0 = point slits.

        Returns:
            Intensity pattern (normalized).
        """
        # Interference term
        interference = np.cos(np.pi * slit_separation * x / (wavelength * screen_distance)) ** 2

        # Diffraction envelope (single slit)
        if slit_width > 0:
            arg = np.pi * slit_width * x / (wavelength * screen_distance)
            envelope = np.sinc(arg / np.pi) ** 2  # np.sinc(x) = sin(πx)/(πx)
        else:
            envelope = np.ones_like(x)

        pattern = interference * envelope
        p_max = np.max(pattern)
        if p_max > 0:
            pattern /= p_max
        return pattern

    def fringe_visibility(self, intensity: np.ndarray) -> float:
        """Fringe visibility V = (I_max - I_min) / (I_max + I_min).

        V = 1 for perfect interference, V = 0 for no fringes.

        Args:
            intensity: Intensity pattern array.

        Returns:
            Visibility in [0, 1].
        """
        I_max = np.max(intensity)
        I_min = np.min(intensity)
        if I_max + I_min == 0:
            return 0.0
        return float((I_max - I_min) / (I_max + I_min))

    def which_path_visibility_tradeoff(
        self, distinguishability: float
    ) -> float:
        """Englert-Greenberger duality: V² + D² <= 1.

        Given path distinguishability D, max visibility is V = √(1 - D²).

        Args:
            distinguishability: Path information D in [0, 1].

        Returns:
            Maximum fringe visibility.
        """
        D = np.clip(distinguishability, 0.0, 1.0)
        return float(np.sqrt(1.0 - D**2))

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        amplitudes: Optional[List[complex]] = None,
        slit_separation: float = 1e-4,
        wavelength: float = 500e-9,
        screen_distance: float = 1.0,
        n_shots: int = 10000,
    ) -> Dict:
        """Run full superposition analysis.

        Args:
            amplitudes: State amplitudes (None = equal superposition).
            slit_separation: Double-slit separation (m).
            wavelength: Particle wavelength (m).
            screen_distance: Distance to detection screen (m).
            n_shots: Measurement simulation shots.

        Returns:
            Comprehensive results dict.
        """
        amp_arr = np.array(amplitudes, dtype=complex) if amplitudes else None
        psi = self.create_state(amp_arr)
        probs = self.measurement_probabilities(psi)
        rho = self.density_matrix(psi)

        # Measurement simulation
        measurements = self.simulate_measurements(psi, n_shots=n_shots)

        # Double-slit pattern
        x = np.linspace(-0.01, 0.01, 1000)
        pattern = self.double_slit_pattern(x, slit_separation, wavelength, screen_distance)
        visibility = self.fringe_visibility(pattern)

        # Which-path trade-off at various D values
        D_values = np.linspace(0, 1, 11)
        tradeoff = [
            {"D": float(D), "V_max": self.which_path_visibility_tradeoff(D)}
            for D in D_values
        ]

        return {
            "state": {
                "n_states": self.n_states,
                "amplitudes": psi.tolist(),
                "probabilities": probs.tolist(),
                "purity": self.purity(rho),
                "is_pure": abs(self.purity(rho) - 1.0) < 1e-10,
            },
            "measurement_simulation": measurements,
            "interference": {
                "slit_separation": slit_separation,
                "wavelength": wavelength,
                "screen_distance": screen_distance,
                "fringe_visibility": visibility,
                "pattern_rms": float(np.sqrt(np.mean(pattern**2))),
            },
            "which_path_tradeoff": tradeoff,
        }

"""
Multiverse Branching (Many-Worlds Decoherence)
===============================================
Models quantum decoherence as environment-induced branching.

Implements:
- Density matrix evolution under system-environment coupling
- Decoherence rate computation from environment coupling strength
- Branch probability extraction from the decohered density matrix
- Purity decay tracking (pure -> mixed via decoherence)
"""

import numpy as np
from typing import Dict, List, Optional, Tuple


class MultiverseBranching:
    """Many-worlds decoherence model.

    Models a quantum system coupled to an environment, where decoherence
    drives off-diagonal elements to zero, effectively creating "branches."

    The Lindblad master equation in the dephasing limit:
        dρ/dt = -i[H, ρ] + γ Σ_k (L_k ρ L_k† - {L_k† L_k, ρ}/2)
    where L_k are Lindblad operators representing environment coupling.
    """

    def __init__(self, n_states: int = 3, hbar: float = 1.0):
        """Initialize the multiverse branching model.

        Args:
            n_states: Dimension of the system Hilbert space.
            hbar: Reduced Planck constant (default 1.0 for natural units).
        """
        self.n_states = n_states
        self.hbar = hbar

    def _random_hermitian(self, n: int, scale: float = 1.0) -> np.ndarray:
        """Generate a random Hermitian matrix (for Hamiltonians)."""
        A = np.random.randn(n, n) + 1j * np.random.randn(n, n)
        A *= scale
        return (A + A.conj().T) / 2

    def initial_superposition(self, amplitudes: Optional[np.ndarray] = None) -> np.ndarray:
        """Create an initial pure-state density matrix from amplitudes.

        Args:
            amplitudes: Complex amplitudes. If None, equal superposition.

        Returns:
            n x n density matrix.
        """
        if amplitudes is None:
            amplitudes = np.ones(self.n_states, dtype=complex) / np.sqrt(self.n_states)
        amplitudes = amplitudes / np.linalg.norm(amplitudes)
        return np.outer(amplitudes, amplitudes.conj())

    def decoherence_channel(
        self,
        rho: np.ndarray,
        gamma: float,
        dt: float,
    ) -> np.ndarray:
        """Apply one step of pure dephasing (off-diagonal decay).

        In the pointer basis, decoherence drives ρ_ij -> ρ_ij * exp(-γ dt)
        for i != j, while preserving diagonal (branch probabilities).

        Args:
            rho: Current density matrix.
            gamma: Decoherence rate (1/decoherence time).
            dt: Time step.

        Returns:
            Decohered density matrix.
        """
        n = rho.shape[0]
        decay = np.ones((n, n), dtype=complex)
        for i in range(n):
            for j in range(n):
                if i != j:
                    decay[i, j] = np.exp(-gamma * dt)
        return rho * decay

    def unitary_step(self, rho: np.ndarray, H: np.ndarray, dt: float) -> np.ndarray:
        """Evolve density matrix under unitary Hamiltonian for time dt.

        ρ(t+dt) = U ρ(t) U†  where U = exp(-iHdt/ℏ)

        Args:
            rho: Density matrix.
            H: Hermitian Hamiltonian.
            dt: Time step.

        Returns:
            Evolved density matrix.
        """
        eigenvalues, eigenvectors = np.linalg.eigh(H)
        U = eigenvectors @ np.diag(np.exp(-1j * eigenvalues * dt / self.hbar)) @ eigenvectors.conj().T
        return U @ rho @ U.conj().T

    def lindblad_step(
        self,
        rho: np.ndarray,
        H: np.ndarray,
        lindblad_ops: List[np.ndarray],
        gamma: float,
        dt: float,
    ) -> np.ndarray:
        """One Euler step of the Lindblad master equation.

        dρ/dt = -i/ℏ [H, ρ] + γ Σ_k (L_k ρ L_k† - {L_k† L_k, ρ}/2)

        Args:
            rho: Density matrix.
            H: System Hamiltonian.
            lindblad_ops: List of Lindblad operators.
            gamma: Coupling strength.
            dt: Time step.

        Returns:
            Updated density matrix.
        """
        # Hamiltonian part
        commutator = H @ rho - rho @ H
        drho = -1j / self.hbar * commutator

        # Dissipative part
        for L in lindblad_ops:
            Ld = L.conj().T
            LdL = Ld @ L
            drho += gamma * (L @ rho @ Ld - 0.5 * (LdL @ rho + rho @ LdL))

        rho_new = rho + drho * dt
        # Ensure Hermiticity and trace preservation
        rho_new = (rho_new + rho_new.conj().T) / 2
        rho_new /= np.trace(rho_new)
        return rho_new

    def evolve(
        self,
        rho0: np.ndarray,
        H: np.ndarray,
        gamma: float,
        total_time: float,
        n_steps: int = 200,
    ) -> Dict:
        """Evolve system under Hamiltonian + dephasing decoherence.

        Args:
            rho0: Initial density matrix.
            H: System Hamiltonian.
            gamma: Decoherence rate.
            total_time: Total evolution time.
            n_steps: Number of time steps.

        Returns:
            Dict with time evolution data.
        """
        dt = total_time / n_steps
        n = rho0.shape[0]

        # Lindblad operators: |i><i| projectors (pointer basis dephasing)
        lindblad_ops = []
        for i in range(n):
            proj = np.zeros((n, n), dtype=complex)
            proj[i, i] = 1.0
            lindblad_ops.append(proj)

        times = []
        purities = []
        branch_probs_history = []
        coherences = []
        rho = rho0.copy()

        for step in range(n_steps + 1):
            t = step * dt
            times.append(t)
            purities.append(float(np.real(np.trace(rho @ rho))))
            branch_probs_history.append(np.real(np.diag(rho)).tolist())
            off_diag = np.sum(np.abs(rho)) - np.sum(np.abs(np.diag(rho)))
            coherences.append(float(off_diag))

            if step < n_steps:
                rho = self.lindblad_step(rho, H, lindblad_ops, gamma, dt)

        return {
            "times": times,
            "purities": purities,
            "branch_probabilities": branch_probs_history,
            "coherence_norm": coherences,
            "final_density_matrix": rho,
        }

    def branch_probabilities(self, rho: np.ndarray) -> np.ndarray:
        """Extract branch (world) probabilities from the decohered state.

        After full decoherence, the diagonal gives the probability of
        each branch in the many-worlds picture.

        Args:
            rho: Density matrix.

        Returns:
            Array of branch probabilities.
        """
        return np.real(np.diag(rho))

    def decoherence_time(self, gamma: float) -> float:
        """Compute the decoherence timescale t_d = 1/γ.

        Args:
            gamma: Decoherence rate.

        Returns:
            Decoherence time.
        """
        if gamma <= 0:
            return float("inf")
        return 1.0 / gamma

    def compute(
        self,
        amplitudes: Optional[np.ndarray] = None,
        gamma: float = 0.5,
        total_time: float = 10.0,
        n_steps: int = 200,
        seed: int = 42,
    ) -> Dict:
        """Run full many-worlds decoherence simulation.

        Args:
            amplitudes: Initial state amplitudes (None = equal superposition).
            gamma: Decoherence rate.
            total_time: Total simulation time.
            n_steps: Time steps.
            seed: Random seed for reproducible Hamiltonian.

        Returns:
            Dict with full simulation results.
        """
        np.random.seed(seed)
        rho0 = self.initial_superposition(amplitudes)
        H = self._random_hermitian(self.n_states, scale=0.5)

        evolution = self.evolve(rho0, H, gamma, total_time, n_steps)
        final_probs = self.branch_probabilities(evolution["final_density_matrix"])
        t_d = self.decoherence_time(gamma)

        return {
            "n_states": self.n_states,
            "gamma": gamma,
            "decoherence_time": t_d,
            "initial_purity": evolution["purities"][0],
            "final_purity": evolution["purities"][-1],
            "initial_coherence": evolution["coherence_norm"][0],
            "final_coherence": evolution["coherence_norm"][-1],
            "branch_probabilities": final_probs.tolist(),
            "branches_sum_to_one": abs(np.sum(final_probs) - 1.0) < 1e-10,
            "n_time_steps": n_steps,
            "total_time": total_time,
        }

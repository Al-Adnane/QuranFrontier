"""
Quantum Entanglement
====================
Bell state preparation, CHSH inequality, entanglement measures.

Implements:
- Bell state |Φ+⟩, |Φ-⟩, |Ψ+⟩, |Ψ-⟩ density matrices
- CHSH inequality S-value computation
- Entanglement entropy for bipartite pure states
- Concurrence and negativity for 2-qubit mixed states
"""

import numpy as np
from typing import Dict, Optional, Tuple


# Pauli matrices
SIGMA_X = np.array([[0, 1], [1, 0]], dtype=complex)
SIGMA_Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
SIGMA_Z = np.array([[1, 0], [0, -1]], dtype=complex)
IDENTITY = np.eye(2, dtype=complex)


def _partial_trace(rho: np.ndarray, dims: Tuple[int, int], axis: int) -> np.ndarray:
    """Compute partial trace of a bipartite density matrix.

    Args:
        rho: Density matrix of shape (d1*d2, d1*d2).
        dims: Dimensions of the two subsystems (d1, d2).
        axis: Which subsystem to trace out (0 or 1).

    Returns:
        Reduced density matrix.
    """
    d1, d2 = dims
    rho_reshaped = rho.reshape(d1, d2, d1, d2)
    if axis == 1:
        return np.trace(rho_reshaped, axis1=1, axis2=3)
    else:
        return np.trace(rho_reshaped, axis1=0, axis2=2)


def _partial_transpose(rho: np.ndarray, dims: Tuple[int, int]) -> np.ndarray:
    """Partial transpose with respect to the second subsystem."""
    d1, d2 = dims
    rho_reshaped = rho.reshape(d1, d2, d1, d2)
    rho_pt = rho_reshaped.transpose(0, 3, 2, 1).reshape(d1 * d2, d1 * d2)
    return rho_pt


class QuantumEntanglement:
    """Quantum entanglement computations for bipartite systems.

    Supports Bell state creation, CHSH tests, and entanglement quantification
    via entropy, concurrence, and negativity.
    """

    # Basis states for two qubits
    _ket0 = np.array([1, 0], dtype=complex)
    _ket1 = np.array([0, 1], dtype=complex)

    def __init__(self, dims: Tuple[int, int] = (2, 2)):
        """Initialize with subsystem dimensions.

        Args:
            dims: Tuple (d_A, d_B) for the bipartite Hilbert space.
        """
        self.dims = dims
        self.d_total = dims[0] * dims[1]

    # ------------------------------------------------------------------ #
    #  Bell states                                                        #
    # ------------------------------------------------------------------ #

    @staticmethod
    def bell_state(label: str = "phi+") -> np.ndarray:
        """Return a Bell state as a density matrix (4x4).

        Args:
            label: One of 'phi+', 'phi-', 'psi+', 'psi-'.

        Returns:
            4x4 density matrix.
        """
        k0, k1 = QuantumEntanglement._ket0, QuantumEntanglement._ket1
        bell_map = {
            "phi+": (np.kron(k0, k0) + np.kron(k1, k1)) / np.sqrt(2),
            "phi-": (np.kron(k0, k0) - np.kron(k1, k1)) / np.sqrt(2),
            "psi+": (np.kron(k0, k1) + np.kron(k1, k0)) / np.sqrt(2),
            "psi-": (np.kron(k0, k1) - np.kron(k1, k0)) / np.sqrt(2),
        }
        if label not in bell_map:
            raise ValueError(f"Unknown Bell state: {label}. Use phi+, phi-, psi+, psi-.")
        psi = bell_map[label]
        return np.outer(psi, psi.conj())

    # ------------------------------------------------------------------ #
    #  CHSH inequality                                                    #
    # ------------------------------------------------------------------ #

    def chsh_value(
        self,
        rho: np.ndarray,
        a1: np.ndarray,
        a2: np.ndarray,
        b1: np.ndarray,
        b2: np.ndarray,
    ) -> float:
        """Compute the CHSH S-value for measurement settings.

        S = |⟨A1 B1⟩ + ⟨A1 B2⟩ + ⟨A2 B1⟩ - ⟨A2 B2⟩|

        Classical bound: S <= 2.  Quantum bound (Tsirelson): S <= 2√2.

        Args:
            rho: 4x4 density matrix.
            a1, a2: 2x2 Hermitian observables for Alice (eigenvalues ±1).
            b1, b2: 2x2 Hermitian observables for Bob.

        Returns:
            The CHSH S-value.
        """
        def correlator(A: np.ndarray, B: np.ndarray) -> float:
            AB = np.kron(A, B)
            return np.real(np.trace(rho @ AB))

        S = (
            correlator(a1, b1)
            + correlator(a1, b2)
            + correlator(a2, b1)
            - correlator(a2, b2)
        )
        return float(np.abs(S))

    def optimal_chsh(self, rho: Optional[np.ndarray] = None) -> Dict:
        """Compute CHSH with optimal measurement settings for a Bell state.

        Uses the standard settings: A1=Z, A2=X, B1=-(Z+X)/√2, B2=(Z-X)/√2
        which achieve the Tsirelson bound of 2√2 for |Φ+⟩.

        Args:
            rho: 4x4 density matrix. Defaults to |Φ+⟩.

        Returns:
            Dict with S-value, classical bound, and Tsirelson bound.
        """
        if rho is None:
            rho = self.bell_state("phi+")

        a1 = SIGMA_Z
        a2 = SIGMA_X
        b1 = -(SIGMA_Z + SIGMA_X) / np.sqrt(2)
        b2 = (SIGMA_Z - SIGMA_X) / np.sqrt(2)

        S = self.chsh_value(rho, a1, a2, b1, b2)
        return {
            "S_value": S,
            "classical_bound": 2.0,
            "tsirelson_bound": 2 * np.sqrt(2),
            "violates_classical": S > 2.0,
        }

    # ------------------------------------------------------------------ #
    #  Entanglement measures                                              #
    # ------------------------------------------------------------------ #

    def entanglement_entropy(self, rho: np.ndarray) -> float:
        """Von Neumann entanglement entropy S(ρ_A) = -Tr(ρ_A log ρ_A).

        For pure bipartite states, S(ρ_A) = S(ρ_B).

        Args:
            rho: Density matrix of the full bipartite system.

        Returns:
            Entanglement entropy in bits (log base 2).
        """
        rho_A = _partial_trace(rho, self.dims, axis=1)
        eigenvalues = np.real(np.linalg.eigvalsh(rho_A))
        eigenvalues = eigenvalues[eigenvalues > 1e-12]
        entropy = -np.sum(eigenvalues * np.log2(eigenvalues))
        return float(entropy)

    def concurrence(self, rho: np.ndarray) -> float:
        """Wootters concurrence for a 2-qubit state.

        C(ρ) = max(0, λ1 - λ2 - λ3 - λ4) where λ_i are the square roots
        of eigenvalues of ρ·ρ̃ in decreasing order, and ρ̃ = (σ_y⊗σ_y)ρ*(σ_y⊗σ_y).

        Args:
            rho: 4x4 density matrix.

        Returns:
            Concurrence in [0, 1].
        """
        assert rho.shape == (4, 4), "Concurrence requires a 2-qubit (4x4) density matrix."
        sigma_yy = np.kron(SIGMA_Y, SIGMA_Y)
        rho_tilde = sigma_yy @ rho.conj() @ sigma_yy
        product = rho @ rho_tilde
        eigenvalues = np.sort(np.real(np.sqrt(np.maximum(np.linalg.eigvals(product), 0))))[::-1]
        C = max(0.0, eigenvalues[0] - eigenvalues[1] - eigenvalues[2] - eigenvalues[3])
        return float(C)

    def negativity(self, rho: np.ndarray) -> float:
        """Negativity N(ρ) = (||ρ^{T_B}||_1 - 1) / 2.

        Based on the partial transpose criterion (Peres-Horodecki).

        Args:
            rho: Density matrix of the bipartite system.

        Returns:
            Negativity >= 0. Positive implies entanglement.
        """
        rho_pt = _partial_transpose(rho, self.dims)
        eigenvalues = np.real(np.linalg.eigvalsh(rho_pt))
        neg = (np.sum(np.abs(eigenvalues)) - 1.0) / 2.0
        return float(max(0.0, neg))

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(self, bell_label: str = "phi+") -> Dict:
        """Run full entanglement analysis on a Bell state.

        Args:
            bell_label: Bell state label ('phi+', 'phi-', 'psi+', 'psi-').

        Returns:
            Dict with density matrix, CHSH results, entropy, concurrence, negativity.
        """
        rho = self.bell_state(bell_label)
        chsh = self.optimal_chsh(rho)
        entropy = self.entanglement_entropy(rho)
        C = self.concurrence(rho)
        N = self.negativity(rho)

        return {
            "bell_state": bell_label,
            "density_matrix_shape": rho.shape,
            "purity": float(np.real(np.trace(rho @ rho))),
            "chsh": chsh,
            "entanglement_entropy_bits": entropy,
            "concurrence": C,
            "negativity": N,
            "is_maximally_entangled": abs(C - 1.0) < 1e-6,
        }

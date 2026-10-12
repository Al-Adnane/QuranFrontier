"""
Variational Quantum Eigensolver (VQE)
======================================
Simulates VQE for finding ground state energies of small Hamiltonians.

Implements:
- Parameterized quantum circuit ansatz (simulated via unitary matrices)
- Energy expectation value computation ⟨ψ(θ)|H|ψ(θ)⟩
- Parameter optimization via gradient descent on the energy landscape
- Energy landscape visualization data
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Callable


class VariationalQuantumEigensolver:
    """Simulated Variational Quantum Eigensolver.

    Finds the ground state energy of a Hamiltonian by optimizing
    parameters of a variational quantum circuit ansatz.

    The circuit is simulated classically using unitary matrix multiplication.
    No quantum hardware or qiskit required.
    """

    def __init__(self, n_qubits: int = 2, n_layers: int = 3, seed: int = 42):
        """Initialize VQE.

        Args:
            n_qubits: Number of qubits.
            n_layers: Number of variational layers in the ansatz.
            seed: Random seed for initial parameters.
        """
        self.n_qubits = n_qubits
        self.dim = 2 ** n_qubits
        self.n_layers = n_layers
        self.seed = seed

        # Number of parameters: n_layers * n_qubits * 3 (Rx, Ry, Rz per qubit per layer)
        # plus n_layers * (n_qubits - 1) for entangling gates
        self.n_params_per_layer = n_qubits * 3
        self.n_params = n_layers * self.n_params_per_layer

    # ------------------------------------------------------------------ #
    #  Gate definitions                                                   #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _rx(theta: float) -> np.ndarray:
        """Rotation around X axis."""
        c, s = np.cos(theta / 2), np.sin(theta / 2)
        return np.array([[c, -1j * s], [-1j * s, c]], dtype=complex)

    @staticmethod
    def _ry(theta: float) -> np.ndarray:
        """Rotation around Y axis."""
        c, s = np.cos(theta / 2), np.sin(theta / 2)
        return np.array([[c, -s], [s, c]], dtype=complex)

    @staticmethod
    def _rz(theta: float) -> np.ndarray:
        """Rotation around Z axis."""
        return np.array([
            [np.exp(-1j * theta / 2), 0],
            [0, np.exp(1j * theta / 2)]
        ], dtype=complex)

    @staticmethod
    def _cnot() -> np.ndarray:
        """CNOT gate (4x4)."""
        return np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 0, 1],
            [0, 0, 1, 0],
        ], dtype=complex)

    def _apply_single_qubit_gate(
        self, state: np.ndarray, gate: np.ndarray, qubit: int
    ) -> np.ndarray:
        """Apply a single-qubit gate to a specific qubit in the state vector.

        Args:
            state: State vector of dimension 2^n.
            gate: 2x2 unitary matrix.
            qubit: Target qubit index.

        Returns:
            New state vector.
        """
        n = self.n_qubits
        # Build full operator via tensor product
        ops = [np.eye(2, dtype=complex)] * n
        ops[qubit] = gate
        full_op = ops[0]
        for op in ops[1:]:
            full_op = np.kron(full_op, op)
        return full_op @ state

    def _apply_cnot(self, state: np.ndarray, control: int, target: int) -> np.ndarray:
        """Apply CNOT gate between control and target qubits.

        Args:
            state: State vector.
            control: Control qubit index.
            target: Target qubit index.

        Returns:
            New state vector.
        """
        dim = self.dim
        new_state = np.zeros(dim, dtype=complex)
        for i in range(dim):
            bits = list(format(i, f"0{self.n_qubits}b"))
            if bits[control] == "1":
                bits[target] = "0" if bits[target] == "1" else "1"
            j = int("".join(bits), 2)
            new_state[j] += state[i]
        return new_state

    # ------------------------------------------------------------------ #
    #  Ansatz circuit                                                     #
    # ------------------------------------------------------------------ #

    def ansatz(self, params: np.ndarray) -> np.ndarray:
        """Evaluate the variational ansatz circuit.

        Architecture per layer:
        1. Ry(θ), Rz(θ), Rx(θ) on each qubit
        2. CNOT ladder: qubit[i] -> qubit[i+1]

        Args:
            params: Parameter vector of length n_params.

        Returns:
            State vector |ψ(θ)⟩.
        """
        state = np.zeros(self.dim, dtype=complex)
        state[0] = 1.0  # |00...0⟩

        idx = 0
        for layer in range(self.n_layers):
            # Single-qubit rotations
            for q in range(self.n_qubits):
                state = self._apply_single_qubit_gate(state, self._ry(params[idx]), q)
                idx += 1
                state = self._apply_single_qubit_gate(state, self._rz(params[idx]), q)
                idx += 1
                state = self._apply_single_qubit_gate(state, self._rx(params[idx]), q)
                idx += 1

            # Entangling layer
            for q in range(self.n_qubits - 1):
                state = self._apply_cnot(state, q, q + 1)

        return state

    # ------------------------------------------------------------------ #
    #  Energy computation                                                 #
    # ------------------------------------------------------------------ #

    def energy(self, params: np.ndarray, H: np.ndarray) -> float:
        """Compute energy expectation value ⟨ψ(θ)|H|ψ(θ)⟩.

        Args:
            params: Variational parameters.
            H: Hamiltonian matrix.

        Returns:
            Energy expectation value.
        """
        psi = self.ansatz(params)
        return float(np.real(psi.conj() @ H @ psi))

    # ------------------------------------------------------------------ #
    #  Hamiltonians                                                       #
    # ------------------------------------------------------------------ #

    def hydrogen_hamiltonian(self) -> np.ndarray:
        """Minimal H2 molecule Hamiltonian in STO-3G basis (2 qubits).

        This is a standard benchmark for VQE, using the Bravyi-Kitaev
        transformed Hamiltonian at equilibrium bond length.

        Returns:
            4x4 Hamiltonian matrix.
        """
        # Pauli matrices
        I2 = np.eye(2, dtype=complex)
        Z = np.array([[1, 0], [0, -1]], dtype=complex)
        X = np.array([[0, 1], [1, 0]], dtype=complex)

        # H = g0 I + g1 Z0 + g2 Z1 + g3 Z0Z1 + g4 X0X1
        # Coefficients at R=0.735 Angstrom (STO-3G)
        g0, g1, g2, g3, g4 = -0.4804, 0.3435, -0.4347, 0.5716, 0.0910

        H = (g0 * np.kron(I2, I2)
             + g1 * np.kron(Z, I2)
             + g2 * np.kron(I2, Z)
             + g3 * np.kron(Z, Z)
             + g4 * np.kron(X, X))
        return H

    def heisenberg_hamiltonian(self, J: float = 1.0, h: float = 0.5) -> np.ndarray:
        """Heisenberg spin chain Hamiltonian.

        H = J Σ_i (X_i X_{i+1} + Y_i Y_{i+1} + Z_i Z_{i+1}) + h Σ_i Z_i

        Args:
            J: Coupling strength.
            h: External field strength.

        Returns:
            Hamiltonian matrix.
        """
        X = np.array([[0, 1], [1, 0]], dtype=complex)
        Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
        Z = np.array([[1, 0], [0, -1]], dtype=complex)
        I2 = np.eye(2, dtype=complex)

        dim = self.dim
        H = np.zeros((dim, dim), dtype=complex)

        for i in range(self.n_qubits - 1):
            for pauli in [X, Y, Z]:
                ops = [I2] * self.n_qubits
                ops[i] = pauli
                ops[i + 1] = pauli
                term = ops[0]
                for op in ops[1:]:
                    term = np.kron(term, op)
                H += J * term

        for i in range(self.n_qubits):
            ops = [I2] * self.n_qubits
            ops[i] = Z
            term = ops[0]
            for op in ops[1:]:
                term = np.kron(term, op)
            H += h * term

        return H

    # ------------------------------------------------------------------ #
    #  Optimization                                                       #
    # ------------------------------------------------------------------ #

    def optimize(
        self,
        H: np.ndarray,
        n_iterations: int = 200,
        learning_rate: float = 0.05,
        initial_params: Optional[np.ndarray] = None,
    ) -> Dict:
        """Optimize variational parameters to minimize energy.

        Uses finite-difference gradient descent.

        Args:
            H: Hamiltonian matrix.
            n_iterations: Number of optimization steps.
            learning_rate: Step size.
            initial_params: Starting parameters. None = random.

        Returns:
            Dict with optimization trajectory and final results.
        """
        rng = np.random.default_rng(self.seed)

        if initial_params is None:
            params = rng.uniform(0, 2 * np.pi, self.n_params)
        else:
            params = initial_params.copy()

        energies = []
        epsilon = 1e-4

        for step in range(n_iterations):
            E = self.energy(params, H)
            energies.append(E)

            # Finite-difference gradient
            grad = np.zeros(self.n_params)
            for i in range(self.n_params):
                params_plus = params.copy()
                params_plus[i] += epsilon
                params_minus = params.copy()
                params_minus[i] -= epsilon
                grad[i] = (self.energy(params_plus, H) - self.energy(params_minus, H)) / (2 * epsilon)

            params -= learning_rate * grad

        final_energy = self.energy(params, H)
        energies.append(final_energy)

        # Exact ground state for comparison
        eigenvalues = np.linalg.eigvalsh(H)
        exact_ground = float(eigenvalues[0])

        return {
            "final_energy": final_energy,
            "exact_ground_energy": exact_ground,
            "energy_error": abs(final_energy - exact_ground),
            "relative_error": abs(final_energy - exact_ground) / abs(exact_ground) if exact_ground != 0 else 0,
            "n_iterations": n_iterations,
            "energy_trajectory": energies,
            "optimal_params": params.tolist(),
            "converged": abs(final_energy - exact_ground) < 0.01,
        }

    # ------------------------------------------------------------------ #
    #  Energy landscape                                                   #
    # ------------------------------------------------------------------ #

    def energy_landscape(
        self,
        H: np.ndarray,
        param_idx1: int = 0,
        param_idx2: int = 1,
        n_points: int = 30,
        base_params: Optional[np.ndarray] = None,
    ) -> Dict:
        """Compute 2D energy landscape over two parameters.

        Args:
            H: Hamiltonian.
            param_idx1: First parameter index to scan.
            param_idx2: Second parameter index to scan.
            n_points: Grid resolution per axis.
            base_params: Base parameter values. None = zeros.

        Returns:
            Dict with grid and energy values.
        """
        if base_params is None:
            base_params = np.zeros(self.n_params)

        theta1 = np.linspace(0, 2 * np.pi, n_points)
        theta2 = np.linspace(0, 2 * np.pi, n_points)
        E_grid = np.zeros((n_points, n_points))

        for i, t1 in enumerate(theta1):
            for j, t2 in enumerate(theta2):
                p = base_params.copy()
                p[param_idx1] = t1
                p[param_idx2] = t2
                E_grid[i, j] = self.energy(p, H)

        return {
            "param_idx1": param_idx1,
            "param_idx2": param_idx2,
            "theta1_range": [0, 2 * np.pi],
            "theta2_range": [0, 2 * np.pi],
            "n_points": n_points,
            "energy_min": float(np.min(E_grid)),
            "energy_max": float(np.max(E_grid)),
            "energy_grid_shape": E_grid.shape,
        }

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        hamiltonian: str = "hydrogen",
        n_iterations: int = 200,
        learning_rate: float = 0.05,
    ) -> Dict:
        """Run full VQE computation.

        Args:
            hamiltonian: 'hydrogen' or 'heisenberg'.
            n_iterations: Optimization iterations.
            learning_rate: Gradient descent step size.

        Returns:
            Comprehensive VQE results.
        """
        if hamiltonian == "hydrogen" and self.n_qubits == 2:
            H = self.hydrogen_hamiltonian()
        else:
            H = self.heisenberg_hamiltonian()

        optimization = self.optimize(H, n_iterations, learning_rate)
        landscape = self.energy_landscape(H, n_points=20)

        # Spectrum
        eigenvalues = np.sort(np.real(np.linalg.eigvalsh(H)))

        return {
            "config": {
                "n_qubits": self.n_qubits,
                "n_layers": self.n_layers,
                "n_params": self.n_params,
                "hamiltonian": hamiltonian,
            },
            "spectrum": {
                "eigenvalues": eigenvalues.tolist(),
                "ground_energy": float(eigenvalues[0]),
                "first_gap": float(eigenvalues[1] - eigenvalues[0]),
            },
            "optimization": optimization,
            "landscape": landscape,
        }

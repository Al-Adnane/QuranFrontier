"""
Hybrid Quantum-Classical Layer
==============================
Implements a classical-quantum-classical sandwich architecture.

Pipeline:
1. Classical pre-processing: dense layer reducing input to n_qubits dimensions
2. Quantum circuit: parameterized rotation + entanglement layers (simulated)
3. Classical post-processing: dense layer mapping quantum output to final output

All quantum simulation done with numpy -- no qiskit dependency.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple


class HybridQuantumClassical:
    """Hybrid quantum-classical processing layer.

    Chains classical neural network layers with a simulated parameterized
    quantum circuit, enabling quantum-enhanced feature processing.
    """

    def __init__(
        self,
        input_dim: int = 8,
        n_qubits: int = 4,
        n_layers: int = 2,
        output_dim: int = 4,
        seed: int = 42,
    ):
        """Initialize the hybrid layer.

        Args:
            input_dim: Classical input dimension.
            n_qubits: Number of qubits in the quantum circuit.
            n_layers: Number of variational layers.
            output_dim: Classical output dimension.
            seed: Random seed.
        """
        self.input_dim = input_dim
        self.n_qubits = n_qubits
        self.n_layers = n_layers
        self.output_dim = output_dim
        self.dim = 2 ** n_qubits

        rng = np.random.default_rng(seed)
        scale = np.sqrt(2.0 / input_dim)

        # Classical pre-processing: input_dim -> n_qubits
        self.W_pre = rng.normal(0, scale, (n_qubits, input_dim))
        self.b_pre = np.zeros(n_qubits)

        # Quantum circuit parameters: n_layers * n_qubits * 2 (Ry, Rz)
        self.n_quantum_params = n_layers * n_qubits * 2
        self.quantum_params = rng.uniform(0, 2 * np.pi, self.n_quantum_params)

        # Classical post-processing: n_qubits -> output_dim
        scale_out = np.sqrt(2.0 / n_qubits)
        self.W_post = rng.normal(0, scale_out, (output_dim, n_qubits))
        self.b_post = np.zeros(output_dim)

    # ------------------------------------------------------------------ #
    #  Classical layers                                                   #
    # ------------------------------------------------------------------ #

    def classical_preprocess(self, x: np.ndarray) -> np.ndarray:
        """Classical pre-processing: dense + tanh.

        Maps input to angles for quantum circuit encoding.

        Args:
            x: Input vector (input_dim,).

        Returns:
            Encoding angles (n_qubits,).
        """
        return np.tanh(self.W_pre @ x + self.b_pre)

    def classical_postprocess(self, measurements: np.ndarray) -> np.ndarray:
        """Classical post-processing: dense + sigmoid.

        Args:
            measurements: Measurement expectations (n_qubits,).

        Returns:
            Output vector (output_dim,).
        """
        z = self.W_post @ measurements + self.b_post
        return 1.0 / (1.0 + np.exp(-np.clip(z, -20, 20)))

    # ------------------------------------------------------------------ #
    #  Quantum circuit simulation                                         #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _ry(theta: float) -> np.ndarray:
        c, s = np.cos(theta / 2), np.sin(theta / 2)
        return np.array([[c, -s], [s, c]], dtype=complex)

    @staticmethod
    def _rz(theta: float) -> np.ndarray:
        return np.diag([np.exp(-1j * theta / 2), np.exp(1j * theta / 2)])

    def _apply_gate(self, state: np.ndarray, gate: np.ndarray, qubit: int) -> np.ndarray:
        """Apply single-qubit gate to state vector."""
        n = self.n_qubits
        ops = [np.eye(2, dtype=complex)] * n
        ops[qubit] = gate
        full = ops[0]
        for op in ops[1:]:
            full = np.kron(full, op)
        return full @ state

    def _apply_cnot(self, state: np.ndarray, ctrl: int, tgt: int) -> np.ndarray:
        """Apply CNOT gate."""
        new_state = np.zeros(self.dim, dtype=complex)
        for i in range(self.dim):
            bits = list(format(i, f"0{self.n_qubits}b"))
            if bits[ctrl] == "1":
                bits[tgt] = "0" if bits[tgt] == "1" else "1"
            j = int("".join(bits), 2)
            new_state[j] += state[i]
        return new_state

    def quantum_circuit(
        self, encoding_angles: np.ndarray, params: Optional[np.ndarray] = None
    ) -> np.ndarray:
        """Run the parameterized quantum circuit.

        1. Encode classical data as Ry rotations
        2. Apply variational layers (Ry, Rz + CNOT entangling)
        3. Measure Z expectation on each qubit

        Args:
            encoding_angles: Data encoding angles (n_qubits,).
            params: Variational parameters. None = use self.quantum_params.

        Returns:
            Z-expectation values for each qubit (n_qubits,).
        """
        if params is None:
            params = self.quantum_params

        # Initialize |0...0⟩
        state = np.zeros(self.dim, dtype=complex)
        state[0] = 1.0

        # Data encoding layer
        for q in range(self.n_qubits):
            angle = encoding_angles[q] * np.pi  # scale to [-π, π]
            state = self._apply_gate(state, self._ry(angle), q)

        # Variational layers
        idx = 0
        for layer in range(self.n_layers):
            for q in range(self.n_qubits):
                state = self._apply_gate(state, self._ry(params[idx]), q)
                idx += 1
                state = self._apply_gate(state, self._rz(params[idx]), q)
                idx += 1
            # Entangling layer: circular CNOT
            for q in range(self.n_qubits - 1):
                state = self._apply_cnot(state, q, q + 1)
            if self.n_qubits > 2:
                state = self._apply_cnot(state, self.n_qubits - 1, 0)

        # Measure Z expectation on each qubit
        Z = np.array([[1, 0], [0, -1]], dtype=complex)
        expectations = np.zeros(self.n_qubits)
        for q in range(self.n_qubits):
            ops = [np.eye(2, dtype=complex)] * self.n_qubits
            ops[q] = Z
            Z_full = ops[0]
            for op in ops[1:]:
                Z_full = np.kron(Z_full, op)
            expectations[q] = np.real(state.conj() @ Z_full @ state)

        return expectations

    # ------------------------------------------------------------------ #
    #  Forward pass                                                       #
    # ------------------------------------------------------------------ #

    def forward(self, x: np.ndarray) -> Dict:
        """Full hybrid forward pass.

        Args:
            x: Input vector (input_dim,).

        Returns:
            Dict with intermediate and final outputs.
        """
        # Classical pre-processing
        encoding = self.classical_preprocess(x)

        # Quantum circuit
        q_output = self.quantum_circuit(encoding)

        # Classical post-processing
        output = self.classical_postprocess(q_output)

        return {
            "input": x.tolist(),
            "encoding_angles": encoding.tolist(),
            "quantum_expectations": q_output.tolist(),
            "output": output.tolist(),
        }

    def forward_batch(self, X: np.ndarray) -> Dict:
        """Process a batch of inputs.

        Args:
            X: Input matrix (batch_size, input_dim).

        Returns:
            Dict with batch outputs and statistics.
        """
        batch_size = X.shape[0]
        outputs = []
        q_expectations = []

        for i in range(batch_size):
            result = self.forward(X[i])
            outputs.append(result["output"])
            q_expectations.append(result["quantum_expectations"])

        outputs_arr = np.array(outputs)
        q_arr = np.array(q_expectations)

        return {
            "batch_size": batch_size,
            "outputs": outputs_arr.tolist(),
            "output_mean": outputs_arr.mean(axis=0).tolist(),
            "output_std": outputs_arr.std(axis=0).tolist(),
            "quantum_mean": q_arr.mean(axis=0).tolist(),
            "quantum_std": q_arr.std(axis=0).tolist(),
        }

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        x: Optional[np.ndarray] = None,
        batch_size: int = 10,
        seed: int = 123,
    ) -> Dict:
        """Run hybrid quantum-classical computation.

        Args:
            x: Single input vector. None = generate random batch.
            batch_size: Batch size if x is None.
            seed: Random seed for generated inputs.

        Returns:
            Comprehensive results.
        """
        rng = np.random.default_rng(seed)

        if x is not None:
            result = self.forward(x)
            result["mode"] = "single"
        else:
            X = rng.normal(0, 1, (batch_size, self.input_dim))
            result = self.forward_batch(X)
            result["mode"] = "batch"

        result["config"] = {
            "input_dim": self.input_dim,
            "n_qubits": self.n_qubits,
            "n_layers": self.n_layers,
            "output_dim": self.output_dim,
            "n_quantum_params": self.n_quantum_params,
        }

        return result

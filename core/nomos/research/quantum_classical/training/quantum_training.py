"""
Quantum Training (Parameter-Shift Rule)
========================================
Training loop for variational quantum circuits using the
parameter-shift rule for exact gradient computation.

The parameter-shift rule:
    ∂f/∂θ_i = [f(θ_i + π/2) - f(θ_i - π/2)] / 2

This gives exact gradients (not finite-difference approximations)
for circuits composed of gates of the form exp(-iθG/2) where G² = I.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Callable


class QuantumTrainer:
    """Train variational quantum circuits using the parameter-shift rule.

    Simulates quantum circuits with numpy and computes exact analytical
    gradients via the parameter-shift rule.
    """

    def __init__(
        self,
        n_qubits: int = 2,
        n_layers: int = 2,
        seed: int = 42,
    ):
        """Initialize the quantum trainer.

        Args:
            n_qubits: Number of qubits.
            n_layers: Number of variational layers.
            seed: Random seed.
        """
        self.n_qubits = n_qubits
        self.n_layers = n_layers
        self.dim = 2 ** n_qubits
        self.seed = seed

        # Parameters: n_layers * n_qubits * 2 (Ry, Rz per qubit)
        self.n_params = n_layers * n_qubits * 2
        rng = np.random.default_rng(seed)
        self.params = rng.uniform(0, 2 * np.pi, self.n_params)

    # ------------------------------------------------------------------ #
    #  Gate simulation                                                    #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _ry(theta: float) -> np.ndarray:
        c, s = np.cos(theta / 2), np.sin(theta / 2)
        return np.array([[c, -s], [s, c]], dtype=complex)

    @staticmethod
    def _rz(theta: float) -> np.ndarray:
        return np.diag([np.exp(-1j * theta / 2), np.exp(1j * theta / 2)])

    def _apply_gate(self, state: np.ndarray, gate: np.ndarray, qubit: int) -> np.ndarray:
        ops = [np.eye(2, dtype=complex)] * self.n_qubits
        ops[qubit] = gate
        full = ops[0]
        for op in ops[1:]:
            full = np.kron(full, op)
        return full @ state

    def _apply_cnot(self, state: np.ndarray, ctrl: int, tgt: int) -> np.ndarray:
        new_state = np.zeros(self.dim, dtype=complex)
        for i in range(self.dim):
            bits = list(format(i, f"0{self.n_qubits}b"))
            if bits[ctrl] == "1":
                bits[tgt] = "0" if bits[tgt] == "1" else "1"
            j = int("".join(bits), 2)
            new_state[j] += state[i]
        return new_state

    # ------------------------------------------------------------------ #
    #  Circuit evaluation                                                 #
    # ------------------------------------------------------------------ #

    def circuit(self, params: np.ndarray, x: Optional[np.ndarray] = None) -> np.ndarray:
        """Evaluate parameterized quantum circuit.

        Args:
            params: Variational parameters.
            x: Optional input data encoding angles (n_qubits,).

        Returns:
            Final state vector.
        """
        state = np.zeros(self.dim, dtype=complex)
        state[0] = 1.0

        # Data encoding (if provided)
        if x is not None:
            for q in range(min(len(x), self.n_qubits)):
                state = self._apply_gate(state, self._ry(x[q] * np.pi), q)

        # Variational layers
        idx = 0
        for layer in range(self.n_layers):
            for q in range(self.n_qubits):
                state = self._apply_gate(state, self._ry(params[idx]), q)
                idx += 1
                state = self._apply_gate(state, self._rz(params[idx]), q)
                idx += 1
            for q in range(self.n_qubits - 1):
                state = self._apply_cnot(state, q, q + 1)

        return state

    def expectation(
        self,
        params: np.ndarray,
        observable: np.ndarray,
        x: Optional[np.ndarray] = None,
    ) -> float:
        """Compute expectation value ⟨ψ(θ)|O|ψ(θ)⟩.

        Args:
            params: Circuit parameters.
            observable: Hermitian observable matrix.
            x: Optional input encoding.

        Returns:
            Expectation value.
        """
        psi = self.circuit(params, x)
        return float(np.real(psi.conj() @ observable @ psi))

    # ------------------------------------------------------------------ #
    #  Parameter-shift rule gradients                                     #
    # ------------------------------------------------------------------ #

    def parameter_shift_gradient(
        self,
        params: np.ndarray,
        observable: np.ndarray,
        x: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """Compute exact gradients via the parameter-shift rule.

        ∂⟨O⟩/∂θ_i = [⟨O⟩(θ_i + π/2) - ⟨O⟩(θ_i - π/2)] / 2

        This is exact for gates of the form exp(-iθG/2) with G² = I.

        Args:
            params: Current parameters.
            observable: Observable to differentiate.
            x: Optional input encoding.

        Returns:
            Gradient vector.
        """
        shift = np.pi / 2
        grad = np.zeros(len(params))

        for i in range(len(params)):
            params_plus = params.copy()
            params_plus[i] += shift
            params_minus = params.copy()
            params_minus[i] -= shift

            f_plus = self.expectation(params_plus, observable, x)
            f_minus = self.expectation(params_minus, observable, x)
            grad[i] = (f_plus - f_minus) / 2.0

        return grad

    # ------------------------------------------------------------------ #
    #  Loss functions                                                     #
    # ------------------------------------------------------------------ #

    def classification_loss(
        self,
        params: np.ndarray,
        X: np.ndarray,
        y: np.ndarray,
        observable: np.ndarray,
    ) -> float:
        """Mean squared error loss for binary classification.

        Maps expectation values to [0,1] via (⟨O⟩ + 1)/2.

        Args:
            params: Circuit parameters.
            X: Input data (batch_size, n_qubits).
            y: Binary labels (batch_size,).
            observable: Measurement observable.

        Returns:
            MSE loss.
        """
        loss = 0.0
        for i in range(len(X)):
            exp_val = self.expectation(params, observable, X[i])
            pred = (exp_val + 1) / 2  # map [-1,1] -> [0,1]
            loss += (pred - y[i]) ** 2
        return loss / len(X)

    # ------------------------------------------------------------------ #
    #  Training loop                                                      #
    # ------------------------------------------------------------------ #

    def train(
        self,
        X: np.ndarray,
        y: np.ndarray,
        observable: np.ndarray,
        n_epochs: int = 50,
        learning_rate: float = 0.1,
        batch_size: Optional[int] = None,
    ) -> Dict:
        """Train the variational circuit on labeled data.

        Args:
            X: Training inputs (n_samples, n_qubits).
            y: Training labels (n_samples,).
            observable: Measurement observable.
            n_epochs: Number of training epochs.
            learning_rate: Gradient descent step size.
            batch_size: Mini-batch size. None = full batch.

        Returns:
            Dict with training history and final parameters.
        """
        params = self.params.copy()
        n_samples = len(X)
        if batch_size is None:
            batch_size = n_samples

        rng = np.random.default_rng(self.seed)
        losses = []
        accuracies = []

        for epoch in range(n_epochs):
            # Shuffle
            perm = rng.permutation(n_samples)
            X_shuf = X[perm]
            y_shuf = y[perm]

            epoch_grad = np.zeros(self.n_params)
            n_batches = 0

            for start in range(0, n_samples, batch_size):
                end = min(start + batch_size, n_samples)
                X_batch = X_shuf[start:end]
                y_batch = y_shuf[start:end]

                batch_grad = np.zeros(self.n_params)
                for i in range(len(X_batch)):
                    exp_val = self.expectation(params, observable, X_batch[i])
                    pred = (exp_val + 1) / 2
                    error = pred - y_batch[i]

                    # Chain rule: dL/dθ = dL/dpred * dpred/dexp * dexp/dθ
                    grad = self.parameter_shift_gradient(params, observable, X_batch[i])
                    batch_grad += 2 * error * 0.5 * grad / len(X_batch)

                epoch_grad += batch_grad
                n_batches += 1

            epoch_grad /= n_batches
            params -= learning_rate * epoch_grad

            # Compute epoch metrics
            loss = self.classification_loss(params, X, y, observable)
            losses.append(loss)

            # Accuracy
            correct = 0
            for i in range(n_samples):
                exp_val = self.expectation(params, observable, X[i])
                pred = 1 if exp_val > 0 else 0
                if pred == y[i]:
                    correct += 1
            accuracies.append(correct / n_samples)

        self.params = params

        return {
            "n_epochs": n_epochs,
            "final_loss": losses[-1] if losses else None,
            "final_accuracy": accuracies[-1] if accuracies else None,
            "loss_history": losses,
            "accuracy_history": accuracies,
            "final_params": params.tolist(),
            "converged": losses[-1] < 0.1 if losses else False,
        }

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        n_samples: int = 20,
        n_epochs: int = 30,
        learning_rate: float = 0.1,
        seed: int = 42,
    ) -> Dict:
        """Run a complete training demo on synthetic data.

        Generates a simple binary classification task and trains
        the variational circuit using parameter-shift gradients.

        Args:
            n_samples: Number of training samples.
            n_epochs: Training epochs.
            learning_rate: Step size.
            seed: Random seed for data generation.

        Returns:
            Complete training results.
        """
        rng = np.random.default_rng(seed)

        # Generate synthetic linearly-separable data
        X = rng.normal(0, 1, (n_samples, self.n_qubits))
        # Label based on sum of features
        y = (np.sum(X, axis=1) > 0).astype(float)

        # Observable: Z on first qubit
        Z = np.array([[1, 0], [0, -1]], dtype=complex)
        I2 = np.eye(2, dtype=complex)
        observable = Z
        for _ in range(self.n_qubits - 1):
            observable = np.kron(observable, I2)

        # Verify parameter-shift gradient against finite differences
        test_params = self.params.copy()
        ps_grad = self.parameter_shift_gradient(test_params, observable, X[0])
        fd_grad = np.zeros(self.n_params)
        eps = 1e-5
        for i in range(self.n_params):
            p_plus = test_params.copy()
            p_plus[i] += eps
            p_minus = test_params.copy()
            p_minus[i] -= eps
            fd_grad[i] = (
                self.expectation(p_plus, observable, X[0])
                - self.expectation(p_minus, observable, X[0])
            ) / (2 * eps)
        grad_agreement = float(np.max(np.abs(ps_grad - fd_grad)))

        # Train
        training = self.train(X, y, observable, n_epochs, learning_rate)

        return {
            "config": {
                "n_qubits": self.n_qubits,
                "n_layers": self.n_layers,
                "n_params": self.n_params,
                "n_samples": n_samples,
            },
            "gradient_verification": {
                "parameter_shift_vs_finite_diff_max_error": grad_agreement,
                "gradients_match": grad_agreement < 1e-3,
            },
            "training": training,
        }

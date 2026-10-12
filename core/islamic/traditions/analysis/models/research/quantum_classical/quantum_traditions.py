"""
Quantum Traditions Analyzer
============================
Quantum-inspired analysis of textual traditions.

Models interpretive frameworks as quantum superpositions, where
different scholarly traditions represent basis states. The analysis
captures:
- Superposition of interpretive frameworks
- Interference between compatible/incompatible readings
- Decoherence as scholarly consensus formation
- Entanglement between related textual traditions
"""

import numpy as np
from typing import Dict, List, Optional, Tuple


class QuantumTraditionsAnalyzer:
    """Quantum-inspired analysis of textual traditions.

    Each text is represented as a state in a Hilbert space spanned by
    interpretive frameworks. Scholarly traditions act as measurement
    operators that project onto specific readings.
    """

    # Default interpretive frameworks
    DEFAULT_FRAMEWORKS = [
        "historical_critical",
        "literary_rhetorical",
        "theological",
        "legal_juristic",
        "mystical_spiritual",
        "linguistic_semantic",
    ]

    def __init__(
        self,
        frameworks: Optional[List[str]] = None,
        seed: int = 42,
    ):
        """Initialize the analyzer.

        Args:
            frameworks: Names of interpretive frameworks (basis states).
            seed: Random seed.
        """
        self.frameworks = frameworks or self.DEFAULT_FRAMEWORKS
        self.n_frameworks = len(self.frameworks)
        self.rng = np.random.default_rng(seed)

    # ------------------------------------------------------------------ #
    #  State construction                                                 #
    # ------------------------------------------------------------------ #

    def text_state(self, weights: Optional[np.ndarray] = None) -> np.ndarray:
        """Create a text interpretation state vector.

        Args:
            weights: Real-valued weights per framework (will be normalized).
                     None = equal superposition.

        Returns:
            Normalized complex state vector.
        """
        if weights is None:
            psi = np.ones(self.n_frameworks, dtype=complex) / np.sqrt(self.n_frameworks)
        else:
            w = np.array(weights, dtype=complex)
            psi = w / np.linalg.norm(w)
        return psi

    def density_matrix(self, psi: np.ndarray) -> np.ndarray:
        """Pure state density matrix."""
        return np.outer(psi, psi.conj())

    def mixed_tradition(
        self, states: List[np.ndarray], weights: List[float]
    ) -> np.ndarray:
        """Create a mixed state from multiple tradition readings.

        Args:
            states: List of pure state vectors.
            weights: Classical mixing probabilities.

        Returns:
            Mixed state density matrix.
        """
        rho = np.zeros((self.n_frameworks, self.n_frameworks), dtype=complex)
        for psi, w in zip(states, weights):
            rho += w * np.outer(psi, psi.conj())
        return rho

    # ------------------------------------------------------------------ #
    #  Framework projection (measurement)                                 #
    # ------------------------------------------------------------------ #

    def project_framework(self, rho: np.ndarray, framework_idx: int) -> Dict:
        """Project state onto a specific interpretive framework.

        Analogous to quantum measurement in the computational basis.

        Args:
            rho: Density matrix.
            framework_idx: Index of the framework to project onto.

        Returns:
            Dict with projection probability and post-projection state.
        """
        n = self.n_frameworks
        proj = np.zeros((n, n), dtype=complex)
        proj[framework_idx, framework_idx] = 1.0

        prob = float(np.real(np.trace(proj @ rho)))

        if prob > 1e-12:
            rho_post = proj @ rho @ proj / prob
        else:
            rho_post = rho.copy()

        return {
            "framework": self.frameworks[framework_idx],
            "probability": prob,
            "post_projection_purity": float(np.real(np.trace(rho_post @ rho_post))),
        }

    def framework_probabilities(self, rho: np.ndarray) -> Dict[str, float]:
        """Get probability of each interpretive framework.

        Args:
            rho: Density matrix.

        Returns:
            Dict mapping framework name to probability.
        """
        return {
            self.frameworks[i]: float(np.real(rho[i, i]))
            for i in range(self.n_frameworks)
        }

    # ------------------------------------------------------------------ #
    #  Interference analysis                                              #
    # ------------------------------------------------------------------ #

    def interference_map(self, rho: np.ndarray) -> Dict:
        """Compute interference terms between frameworks.

        Off-diagonal elements of ρ represent quantum coherence
        (simultaneous validity of multiple interpretations).

        Args:
            rho: Density matrix.

        Returns:
            Dict with interference terms and total coherence.
        """
        terms = {}
        total = 0.0
        for i in range(self.n_frameworks):
            for j in range(i + 1, self.n_frameworks):
                mag = float(np.abs(rho[i, j]))
                phase = float(np.angle(rho[i, j]))
                key = f"{self.frameworks[i]}<->{self.frameworks[j]}"
                terms[key] = {"magnitude": mag, "phase_rad": phase}
                total += mag

        return {
            "interference_terms": terms,
            "total_coherence": total,
            "n_nonzero": sum(1 for v in terms.values() if v["magnitude"] > 1e-10),
        }

    # ------------------------------------------------------------------ #
    #  Decoherence (consensus formation)                                  #
    # ------------------------------------------------------------------ #

    def decoherence(
        self, rho: np.ndarray, gamma: float, dt: float
    ) -> np.ndarray:
        """Apply dephasing decoherence (scholarly consensus formation).

        Off-diagonal elements decay: ρ_ij -> ρ_ij * exp(-γ dt) for i != j.
        Full decoherence means scholarly agreement on framework probabilities.

        Args:
            rho: Density matrix.
            gamma: Decoherence rate.
            dt: Time step.

        Returns:
            Decohered density matrix.
        """
        n = self.n_frameworks
        decay = np.ones((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    decay[i, j] = np.exp(-gamma * dt)
        return rho * decay

    def consensus_evolution(
        self,
        rho0: np.ndarray,
        gamma: float = 0.3,
        total_time: float = 10.0,
        n_steps: int = 100,
    ) -> Dict:
        """Track decoherence over time (consensus formation).

        Args:
            rho0: Initial density matrix.
            gamma: Decoherence rate.
            total_time: Total evolution time.
            n_steps: Number of time steps.

        Returns:
            Dict with time evolution of coherence and probabilities.
        """
        dt = total_time / n_steps
        rho = rho0.copy()

        times = []
        coherences = []
        probs_history = []
        purities = []

        for step in range(n_steps + 1):
            t = step * dt
            times.append(t)
            off_diag = sum(
                np.abs(rho[i, j])
                for i in range(self.n_frameworks)
                for j in range(i + 1, self.n_frameworks)
            )
            coherences.append(float(off_diag))
            probs_history.append(np.real(np.diag(rho)).tolist())
            purities.append(float(np.real(np.trace(rho @ rho))))

            if step < n_steps:
                rho = self.decoherence(rho, gamma, dt)

        return {
            "times": times,
            "coherences": coherences,
            "framework_probs": probs_history,
            "purities": purities,
            "final_dominant": self.frameworks[int(np.argmax(np.real(np.diag(rho))))],
        }

    # ------------------------------------------------------------------ #
    #  Entanglement between traditions                                    #
    # ------------------------------------------------------------------ #

    def tradition_entanglement(
        self,
        text1_weights: np.ndarray,
        text2_weights: np.ndarray,
        coupling: float = 0.5,
    ) -> Dict:
        """Compute entanglement between two related textual traditions.

        Creates a joint state with controlled coupling and measures
        entanglement via the von Neumann entropy of the reduced state.

        Args:
            text1_weights: Weights for first text's frameworks.
            text2_weights: Weights for second text's frameworks.
            coupling: Coupling strength [0=product, 1=maximally entangled].

        Returns:
            Dict with entanglement measures.
        """
        psi1 = self.text_state(text1_weights)
        psi2 = self.text_state(text2_weights)

        # Product state
        product = np.kron(psi1, psi2)

        # Entangled state: rotate in joint space
        n_joint = self.n_frameworks ** 2
        joint = product.copy()

        # Add entanglement via controlled mixing
        if coupling > 0:
            # Create entanglement by mixing product state with a maximally entangled component
            bell_like = np.zeros(n_joint, dtype=complex)
            for i in range(self.n_frameworks):
                bell_like[i * self.n_frameworks + i] = 1.0
            bell_like /= np.linalg.norm(bell_like)

            joint = np.sqrt(1 - coupling) * product + np.sqrt(coupling) * bell_like
            joint /= np.linalg.norm(joint)

        # Reduced density matrix for text 1
        rho_joint = np.outer(joint, joint.conj())
        rho_joint_reshaped = rho_joint.reshape(
            self.n_frameworks, self.n_frameworks,
            self.n_frameworks, self.n_frameworks,
        )
        rho_1 = np.trace(rho_joint_reshaped, axis1=1, axis2=3)

        # Von Neumann entropy
        eigvals = np.real(np.linalg.eigvalsh(rho_1))
        eigvals = eigvals[eigvals > 1e-12]
        entropy = float(-np.sum(eigvals * np.log2(eigvals)))

        return {
            "coupling": coupling,
            "entanglement_entropy_bits": entropy,
            "max_entropy": float(np.log2(self.n_frameworks)),
            "reduced_purity": float(np.real(np.trace(rho_1 @ rho_1))),
            "is_entangled": entropy > 0.01,
        }

    # ------------------------------------------------------------------ #
    #  Similarity between tradition interpretations                       #
    # ------------------------------------------------------------------ #

    def fidelity(self, rho1: np.ndarray, rho2: np.ndarray) -> float:
        """Quantum fidelity between two tradition states.

        F(ρ1, ρ2) = (Tr √(√ρ1 ρ2 √ρ1))²

        For pure states: F = |⟨ψ1|ψ2⟩|²

        Args:
            rho1: First density matrix.
            rho2: Second density matrix.

        Returns:
            Fidelity in [0, 1].
        """
        eigvals1, eigvecs1 = np.linalg.eigh(rho1)
        sqrt_rho1 = eigvecs1 @ np.diag(np.sqrt(np.maximum(eigvals1, 0))) @ eigvecs1.conj().T
        product = sqrt_rho1 @ rho2 @ sqrt_rho1
        eigvals_prod = np.real(np.linalg.eigvalsh(product))
        trace_val = np.sum(np.sqrt(np.maximum(eigvals_prod, 0)))
        return float(trace_val ** 2)

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        text_weights: Optional[List[float]] = None,
        comparison_weights: Optional[List[float]] = None,
        gamma: float = 0.3,
        coupling: float = 0.5,
    ) -> Dict:
        """Run full quantum traditions analysis.

        Args:
            text_weights: Weights for primary text interpretation.
            comparison_weights: Weights for comparison text.
            gamma: Decoherence rate for consensus evolution.
            coupling: Coupling strength for entanglement analysis.

        Returns:
            Comprehensive analysis results.
        """
        # Primary text state
        w1 = np.array(text_weights) if text_weights else None
        psi1 = self.text_state(w1)
        rho1 = self.density_matrix(psi1)

        # Framework probabilities
        probs = self.framework_probabilities(rho1)

        # Interference
        interference = self.interference_map(rho1)

        # Consensus evolution
        consensus = self.consensus_evolution(rho1, gamma)

        # Von Neumann entropy (interpretive ambiguity)
        eigvals = np.real(np.linalg.eigvalsh(rho1))
        eigvals = eigvals[eigvals > 1e-12]
        entropy = float(-np.sum(eigvals * np.log2(eigvals)))

        result = {
            "primary_text": {
                "framework_probabilities": probs,
                "purity": float(np.real(np.trace(rho1 @ rho1))),
                "interpretive_entropy_bits": entropy,
                "max_entropy_bits": float(np.log2(self.n_frameworks)),
            },
            "interference": interference,
            "consensus_evolution": {
                "gamma": gamma,
                "initial_coherence": consensus["coherences"][0],
                "final_coherence": consensus["coherences"][-1],
                "final_dominant_framework": consensus["final_dominant"],
            },
        }

        # Comparison analysis
        if comparison_weights is not None:
            w2 = np.array(comparison_weights)
            psi2 = self.text_state(w2)
            rho2 = self.density_matrix(psi2)
            fid = self.fidelity(rho1, rho2)
            entanglement = self.tradition_entanglement(
                w1 if w1 is not None else np.ones(self.n_frameworks),
                w2,
                coupling,
            )
            result["comparison"] = {
                "fidelity": fid,
                "trace_distance": float(0.5 * np.sum(np.abs(np.linalg.eigvalsh(rho1 - rho2)))),
                "entanglement": entanglement,
            }

        return result

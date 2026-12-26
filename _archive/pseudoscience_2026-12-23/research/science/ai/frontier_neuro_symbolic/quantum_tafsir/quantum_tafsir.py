"""
Quantum Tafsir Model
====================
Models Quranic verse interpretation as quantum superposition of meanings.

A verse exists in superposition over interpretation bases:
  |ψ⟩ = α|literal⟩ + β|metaphorical⟩ + γ|legal⟩ + δ|spiritual⟩ + ε|prophetic⟩

Selecting a tafsir school "measures" the state, collapsing to a
specific interpretation with probabilities given by the Born rule.

Density matrices capture ambiguity: a mixed state ρ represents
genuine interpretive uncertainty vs. superposition of determinate meanings.
"""

import numpy as np
from typing import Dict, List, Optional, Tuple


# Interpretation basis labels
BASES = ["literal", "metaphorical", "legal", "spiritual", "prophetic"]


class QuantumTafsir:
    """Quantum-inspired model of Quranic interpretation.

    Each verse is a state in a 5-dimensional Hilbert space corresponding
    to five classical tafsir dimensions. Tafsir schools act as measurement
    operators (POVMs), and incompatible schools correspond to non-commuting
    observables.
    """

    def __init__(self, n_bases: int = 5):
        """Initialize with the number of interpretation bases.

        Args:
            n_bases: Dimension of the interpretation Hilbert space.
        """
        self.n_bases = n_bases
        self.basis_labels = BASES[:n_bases]

    # ------------------------------------------------------------------ #
    #  State construction                                                 #
    # ------------------------------------------------------------------ #

    def verse_state(self, amplitudes: Optional[np.ndarray] = None) -> np.ndarray:
        """Create a normalized verse interpretation state.

        Args:
            amplitudes: Complex amplitudes over interpretation bases.
                        None = equal superposition.

        Returns:
            Normalized state vector.
        """
        if amplitudes is None:
            psi = np.ones(self.n_bases, dtype=complex) / np.sqrt(self.n_bases)
        else:
            psi = np.array(amplitudes, dtype=complex)
            psi /= np.linalg.norm(psi)
        return psi

    def density_matrix(self, psi: np.ndarray) -> np.ndarray:
        """Pure state density matrix ρ = |ψ⟩⟨ψ|.

        Args:
            psi: State vector.

        Returns:
            n x n density matrix.
        """
        return np.outer(psi, psi.conj())

    def mixed_interpretation(
        self, states: List[np.ndarray], weights: List[float]
    ) -> np.ndarray:
        """Mixed state for genuine interpretive uncertainty.

        ρ = Σ_i w_i |ψ_i⟩⟨ψ_i|

        This differs from superposition: a mixed state has no interference
        terms between interpretations.

        Args:
            states: List of pure interpretation states.
            weights: Classical probabilities (sum to 1).

        Returns:
            Mixed state density matrix.
        """
        rho = np.zeros((self.n_bases, self.n_bases), dtype=complex)
        for psi, w in zip(states, weights):
            rho += w * np.outer(psi, psi.conj())
        return rho

    # ------------------------------------------------------------------ #
    #  Tafsir school measurement operators (POVMs)                        #
    # ------------------------------------------------------------------ #

    def tafsir_school_povm(self, school_name: str) -> np.ndarray:
        """Create a POVM element for a tafsir school.

        Each school emphasizes certain interpretation dimensions:
        - Tabari: strong literal, moderate legal
        - Ibn Kathir: literal + prophetic traditions
        - Zamakhshari: metaphorical + literary
        - Qurtubi: legal emphasis
        - Ibn Arabi: spiritual/mystical

        Args:
            school_name: Name of the tafsir school.

        Returns:
            POVM element (positive semidefinite, Hermitian).
        """
        # Weights over [literal, metaphorical, legal, spiritual, prophetic]
        school_profiles = {
            "tabari": [0.40, 0.15, 0.25, 0.10, 0.10],
            "ibn_kathir": [0.35, 0.10, 0.15, 0.10, 0.30],
            "zamakhshari": [0.15, 0.45, 0.10, 0.20, 0.10],
            "qurtubi": [0.15, 0.10, 0.50, 0.10, 0.15],
            "ibn_arabi": [0.10, 0.20, 0.05, 0.55, 0.10],
        }

        weights = school_profiles.get(
            school_name.lower(),
            [1.0 / self.n_bases] * self.n_bases,
        )
        weights = np.array(weights[:self.n_bases], dtype=float)
        weights /= np.sum(weights)

        # Construct rank-1 POVM element with off-diagonal coherence
        v = np.sqrt(weights)
        E = np.outer(v, v)
        # Ensure proper normalization as POVM element
        E /= np.trace(E)
        return E

    def measure(self, rho: np.ndarray, school_name: str) -> Dict:
        """Measure the verse state with a tafsir school's POVM.

        Probability: p = Tr(E ρ)
        Post-measurement state: ρ' = √E ρ √E / p

        Args:
            rho: Density matrix of the verse.
            school_name: Tafsir school name.

        Returns:
            Dict with probability, post-measurement state, dominant basis.
        """
        E = self.tafsir_school_povm(school_name)
        prob = float(np.real(np.trace(E @ rho)))

        # Post-measurement state via Kraus operator √E
        eigenvalues, eigenvectors = np.linalg.eigh(E)
        sqrt_E = eigenvectors @ np.diag(np.sqrt(np.maximum(eigenvalues, 0))) @ eigenvectors.conj().T

        if prob > 1e-12:
            rho_post = sqrt_E @ rho @ sqrt_E / prob
            rho_post = (rho_post + rho_post.conj().T) / 2  # Hermiticity
        else:
            rho_post = rho.copy()

        # Interpretation probabilities after measurement
        post_probs = np.real(np.diag(rho_post))
        dominant_idx = int(np.argmax(post_probs))

        return {
            "school": school_name,
            "measurement_probability": prob,
            "post_measurement_probs": {
                self.basis_labels[i]: float(post_probs[i])
                for i in range(self.n_bases)
            },
            "dominant_interpretation": self.basis_labels[dominant_idx],
            "purity_after": float(np.real(np.trace(rho_post @ rho_post))),
        }

    # ------------------------------------------------------------------ #
    #  Interference and incompatibility                                   #
    # ------------------------------------------------------------------ #

    def interference_terms(self, rho: np.ndarray) -> Dict:
        """Extract interference (off-diagonal) terms from density matrix.

        Non-zero off-diagonal terms indicate quantum coherence between
        interpretations -- the verse holds multiple meanings simultaneously,
        not merely probabilistically.

        Args:
            rho: Density matrix.

        Returns:
            Dict with interference magnitudes.
        """
        n = self.n_bases
        terms = {}
        total_interference = 0.0
        for i in range(n):
            for j in range(i + 1, n):
                mag = float(np.abs(rho[i, j]))
                terms[f"{self.basis_labels[i]}-{self.basis_labels[j]}"] = mag
                total_interference += mag

        return {
            "interference_terms": terms,
            "total_interference": total_interference,
            "has_coherence": total_interference > 1e-10,
        }

    def school_incompatibility(self, school1: str, school2: str) -> float:
        """Quantify incompatibility between two tafsir schools.

        Uses the commutator norm: ||[E1, E2]|| / (||E1|| ||E2||)
        Non-commuting POVMs = incompatible measurements.

        Args:
            school1: First school name.
            school2: Second school name.

        Returns:
            Incompatibility measure in [0, 1]. 0 = compatible.
        """
        E1 = self.tafsir_school_povm(school1)
        E2 = self.tafsir_school_povm(school2)
        commutator = E1 @ E2 - E2 @ E1
        comm_norm = np.linalg.norm(commutator, "fro")
        norm_product = np.linalg.norm(E1, "fro") * np.linalg.norm(E2, "fro")
        if norm_product < 1e-12:
            return 0.0
        return float(comm_norm / norm_product)

    # ------------------------------------------------------------------ #
    #  Von Neumann entropy (interpretive ambiguity)                       #
    # ------------------------------------------------------------------ #

    def interpretive_entropy(self, rho: np.ndarray) -> float:
        """Von Neumann entropy S(ρ) = -Tr(ρ log₂ ρ).

        Quantifies the degree of interpretive ambiguity.
        S = 0: single definite interpretation.
        S = log₂(n): maximum ambiguity.

        Args:
            rho: Density matrix.

        Returns:
            Entropy in bits.
        """
        eigenvalues = np.real(np.linalg.eigvalsh(rho))
        eigenvalues = eigenvalues[eigenvalues > 1e-12]
        return float(-np.sum(eigenvalues * np.log2(eigenvalues)))

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        amplitudes: Optional[List[float]] = None,
        schools: Optional[List[str]] = None,
    ) -> Dict:
        """Run full quantum tafsir analysis.

        Args:
            amplitudes: Interpretation amplitudes. None = equal superposition
                        (maximum ambiguity verse like Q 55:19-20).
            schools: Tafsir schools to test. None = all five classical schools.

        Returns:
            Comprehensive analysis dict.
        """
        if schools is None:
            schools = ["tabari", "ibn_kathir", "zamakhshari", "qurtubi", "ibn_arabi"]

        amp_arr = np.array(amplitudes, dtype=complex) if amplitudes else None
        psi = self.verse_state(amp_arr)
        rho = self.density_matrix(psi)

        # Pre-measurement analysis
        pre_probs = {
            self.basis_labels[i]: float(np.abs(psi[i]) ** 2)
            for i in range(self.n_bases)
        }
        interference = self.interference_terms(rho)
        entropy = self.interpretive_entropy(rho)

        # Measure with each school
        measurements = {}
        for school in schools:
            measurements[school] = self.measure(rho, school)

        # Pairwise school incompatibility
        incompatibility = {}
        for i, s1 in enumerate(schools):
            for s2 in schools[i + 1:]:
                key = f"{s1}-{s2}"
                incompatibility[key] = self.school_incompatibility(s1, s2)

        return {
            "state": {
                "amplitudes": psi.tolist(),
                "pre_measurement_probs": pre_probs,
                "purity": float(np.real(np.trace(rho @ rho))),
                "entropy_bits": entropy,
                "max_entropy_bits": float(np.log2(self.n_bases)),
            },
            "interference": interference,
            "measurements": measurements,
            "school_incompatibility": incompatibility,
        }

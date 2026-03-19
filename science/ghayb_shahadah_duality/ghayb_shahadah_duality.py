#!/usr/bin/env python3
"""GhaybShahadahDuality: Quantum-inspired model of ghayb (unseen) and shahadah (witnessed).

Reality in Islamic metaphysics has two domains: ghayb (the unseen, known only to
Allah) and shahadah (the witnessed, accessible to human perception). This module
models that duality using quantum state formalism: |psi> = alpha|ghayb> + beta|shahadah>.
Observation (shahadah) collapses the superposition. Amr (divine command) acts as
a projection operator. The information-theoretic entropy of the state measures
the balance between the two domains.
"""
from typing import Any, Dict, List, Optional
import math
import random


class GhaybShahadahDuality:
    """Quantum-inspired ghayb/shahadah duality model.

    Islamic source: Quran 6:73 (knower of ghayb and shahadah), 59:22 (Allah
    knows unseen and witnessed), 72:26 (none knows ghayb except Allah).
    Models reality as a superposition that collapses upon human witnessing.
    """

    model_id = "QSM-523"
    islamic_source = (
        "Quran 6:73 (ghayb and shahadah); 59:22 (knower of unseen and witnessed); "
        "72:26 (none knows ghayb except Allah)"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ghayb Shahadah Duality"
        self.framework = (
            "Quantum state superposition, wavefunction collapse, projection operator, "
            "von Neumann entropy, Heisenberg uncertainty"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "|ψ⟩ = α|ghayb⟩ + β|shahadah⟩  (superposition of domains)",
            "Normalization: |α|² + |β|² = 1",
            "P(shahadah) = |β|²  (probability of witnessing)",
            "Collapse: after observation, α→0, β→1",
            "Entropy: S = -|α|²·ln|α|² - |β|²·ln|β|²  (von Neumann)",
            "Amr (divine command) as projection operator P = |shahadah⟩⟨shahadah|",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "|ψ|² = |α|² + |β|² = 1  (normalization)",
            "P(shahadah) = |β|²",
            "After collapse: α→0, β→1",
            "Entropy S = -|α|²ln|α|² - |β|²ln|β|²",
            "Uncertainty ΔE·Δt ≥ ℏ/2",
        ]

    def _normalize(self, alpha: float, beta: float):
        """Normalize amplitudes so |alpha|^2 + |beta|^2 = 1."""
        norm_sq = alpha ** 2 + beta ** 2
        if norm_sq <= 0:
            return 0.0, 1.0
        norm = math.sqrt(norm_sq)
        return alpha / norm, beta / norm

    def _von_neumann_entropy(self, alpha: float, beta: float) -> float:
        """Compute binary von Neumann entropy S = -p_g*ln(p_g) - p_s*ln(p_s)."""
        p_g = alpha ** 2
        p_s = beta ** 2
        entropy = 0.0
        if p_g > 0:
            entropy -= p_g * math.log(p_g)
        if p_s > 0:
            entropy -= p_s * math.log(p_s)
        return entropy

    def _simulate_observations(
        self,
        alpha: float,
        beta: float,
        n_observations: int,
        collapse_threshold: float,
        seed: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Simulate repeated observations collapsing the ghayb/shahadah state."""
        if seed is not None:
            random.seed(seed)

        p_shahadah = beta ** 2
        observations: List[str] = []
        alpha_trace: List[float] = [alpha]
        beta_trace: List[float] = [beta]
        entropy_trace: List[float] = [self._von_neumann_entropy(alpha, beta)]

        current_alpha = alpha
        current_beta = beta
        collapsed = False

        for _ in range(n_observations):
            p_s = current_beta ** 2
            outcome = "shahadah" if random.random() < p_s else "ghayb"
            observations.append(outcome)

            if outcome == "shahadah":
                # Partial collapse toward shahadah
                if p_s >= collapse_threshold:
                    current_alpha = 0.0
                    current_beta = 1.0
                    collapsed = True
                else:
                    # Bayesian update: increase beta amplitude
                    new_beta = min(1.0, current_beta + 0.1)
                    current_alpha, current_beta = self._normalize(
                        current_alpha * 0.9, new_beta
                    )
            else:
                # Ghayb observation: slightly increase alpha
                new_alpha = min(1.0, current_alpha + 0.05)
                current_alpha, current_beta = self._normalize(
                    new_alpha, current_beta * 0.95
                )

            alpha_trace.append(current_alpha)
            beta_trace.append(current_beta)
            entropy_trace.append(
                self._von_neumann_entropy(current_alpha, current_beta)
            )

        shahadah_count = observations.count("shahadah")
        ghayb_count = observations.count("ghayb")

        return {
            "observations": observations,
            "shahadah_count": shahadah_count,
            "ghayb_count": ghayb_count,
            "observed_p_shahadah": shahadah_count / n_observations if n_observations > 0 else 0.0,
            "final_alpha": current_alpha,
            "final_beta": current_beta,
            "collapsed": collapsed,
            "alpha_trace": alpha_trace,
            "beta_trace": beta_trace,
            "entropy_trace": entropy_trace,
        }

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Model ghayb/shahadah superposition and collapse dynamics.

        Parameters
        ----------
        inputs:
            alpha             : float — ghayb amplitude (will be normalized)
            beta              : float — shahadah amplitude (will be normalized)
            n_observations    : int   — number of observation events
            collapse_threshold: float — probability threshold for full collapse
            seed              : int   — random seed for reproducibility

        Returns
        -------
        dict with keys:
            initial_alpha, initial_beta, p_ghayb, p_shahadah,
            initial_entropy, final_alpha, final_beta, final_entropy,
            collapsed, shahadah_count, ghayb_count, observed_p_shahadah,
            normalization_check, entropy_trace
        """
        alpha: float = float(inputs.get("alpha", 0.6))
        beta: float = float(inputs.get("beta", 0.8))
        n_observations: int = int(inputs.get("n_observations", 10))
        collapse_threshold: float = float(inputs.get("collapse_threshold", 0.5))
        seed: Optional[int] = inputs.get("seed", 42)

        # Normalize
        alpha, beta = self._normalize(alpha, beta)

        p_ghayb = alpha ** 2
        p_shahadah = beta ** 2
        normalization_check = abs(p_ghayb + p_shahadah - 1.0)
        initial_entropy = self._von_neumann_entropy(alpha, beta)

        obs_result = self._simulate_observations(
            alpha, beta, n_observations, collapse_threshold, seed
        )

        final_alpha = obs_result["final_alpha"]
        final_beta = obs_result["final_beta"]
        final_entropy = self._von_neumann_entropy(final_alpha, final_beta)

        return {
            "initial_alpha": alpha,
            "initial_beta": beta,
            "p_ghayb": p_ghayb,
            "p_shahadah": p_shahadah,
            "initial_entropy": initial_entropy,
            "final_alpha": final_alpha,
            "final_beta": final_beta,
            "final_entropy": final_entropy,
            "collapsed": obs_result["collapsed"],
            "shahadah_count": obs_result["shahadah_count"],
            "ghayb_count": obs_result["ghayb_count"],
            "observed_p_shahadah": obs_result["observed_p_shahadah"],
            "normalization_check": normalization_check,
            "entropy_trace": obs_result["entropy_trace"],
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks for ghayb/shahadah duality model."""
        checks = []

        result = self.compute({
            "alpha": 0.6, "beta": 0.8,
            "n_observations": 10, "collapse_threshold": 0.5, "seed": 42,
        })

        # Check 1: normalization |alpha|^2 + |beta|^2 = 1
        checks.append({
            "name": "normalization",
            "passed": result["normalization_check"] < 1e-10,
            "detail": f"Normalization error: {result['normalization_check']:.2e}",
        })

        # Check 2: probabilities sum to 1
        prob_sum = result["p_ghayb"] + result["p_shahadah"]
        checks.append({
            "name": "probability_sum",
            "passed": abs(prob_sum - 1.0) < 1e-10,
            "detail": f"P(ghayb) + P(shahadah) = {prob_sum:.6f}",
        })

        # Check 3: entropy non-negative
        checks.append({
            "name": "entropy_non_negative",
            "passed": result["initial_entropy"] >= 0.0,
            "detail": f"Initial entropy = {result['initial_entropy']:.4f}",
        })

        # Check 4: entropy trace has correct length
        checks.append({
            "name": "entropy_trace_length",
            "passed": len(result["entropy_trace"]) == 11,  # n_obs + 1
            "detail": f"Entropy trace length = {len(result['entropy_trace'])}",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}

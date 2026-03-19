#!/usr/bin/env python3
"""AlJinnHiddenVariable: Hidden variable / latent variable model from Surah Al-Jinn.

Quran 72:1 describes a group of jinn who heard the Quran — invisible beings
with unseen influence. This module models latent variable inference via EM
algorithm for Gaussian Mixture Models, where hidden states drive observations.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlJinnHiddenVariable:
    """Gaussian Mixture Model (EM) grounded in Surah Al-Jinn.

    Islamic source: Quran 72:1 — 'a group of jinn listened to the Quran and said:
    we have heard a wondrous Quran' — hidden entities with unseen influence.
    """

    model_id = "QSM-372"
    islamic_source = "Quran 72:1 — jinn: hidden variable, unseen influence on observed phenomena"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Jinn Hidden Variable"
        self.framework = "Hidden variable model, latent variable EM inference, Gaussian mixture"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Gaussian Mixture: p(x) = Σ_k π_k N(x; μ_k, σ²_k)",
            "EM E-step: r_{ik} = π_k N(x_i; μ_k, σ_k) / Σ_j π_j N(x_i; μ_j, σ_j)",
            "EM M-step: π_k = Σ_i r_{ik} / N, μ_k = Σ_i r_{ik} x_i / Σ_i r_{ik}",
            "Log-likelihood: L = Σ_i log Σ_k π_k N(x_i; μ_k, σ_k)",
            "Hidden state: z_i = argmax_k r_{ik}",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "p(x) = Σ_k π_k N(x; μ_k, σ²)",
            "N(x; μ, σ) = (1/σ√(2π)) exp(-(x-μ)²/(2σ²))",
            "r_ik = π_k N(x_i; μ_k) / Σ_j π_j N(x_i; μ_j)",
            "log_likelihood = Σ_i log p(x_i)",
            "jinn_score = tanh(log_likelihood / N + 1)",
        ]

    def _gaussian(self, x: float, mu: float, sigma: float) -> float:
        """Gaussian density."""
        if sigma < 1e-10:
            return 1.0 if abs(x - mu) < 1e-10 else 0.0
        return math.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * math.sqrt(2 * math.pi))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run EM for Gaussian Mixture Model.

        Parameters
        ----------
        inputs:
            observations: List[float] — observed data points.
            n_hidden: int — number of hidden components (default 2).
            n_iter: int — EM iterations (default 20).
            seed: int — random seed (default 42).

        Returns
        -------
        dict with keys: hidden_means, hidden_weights, log_likelihood, jinn_score
        """
        observations: List[float] = inputs.get("observations", [-1.0, -0.5, 0.0, 2.0, 2.5, 3.0])
        K: int = max(1, int(inputs.get("n_hidden", 2)))
        n_iter: int = int(inputs.get("n_iter", 20))
        seed: int = int(inputs.get("seed", 42))

        if not observations:
            observations = [0.0]

        N = len(observations)
        rng = random.Random(seed)

        # Initialize parameters
        sorted_obs = sorted(observations)
        # Spread initial means across data range
        span = sorted_obs[-1] - sorted_obs[0] if len(sorted_obs) > 1 else 1.0
        means = [sorted_obs[0] + span * (k + 1) / (K + 1) for k in range(K)]
        sigmas = [max(span / (2 * K), 0.1)] * K
        weights = [1.0 / K] * K

        log_lik = 0.0

        for _ in range(n_iter):
            # E-step: responsibilities
            responsibilities = []
            for x in observations:
                r = [weights[k] * self._gaussian(x, means[k], sigmas[k]) for k in range(K)]
                total = sum(r) + 1e-300
                responsibilities.append([rv / total for rv in r])

            # M-step: update parameters
            for k in range(K):
                r_k = [responsibilities[i][k] for i in range(N)]
                N_k = sum(r_k) + 1e-10
                means[k] = sum(r_k[i] * observations[i] for i in range(N)) / N_k
                var_k = sum(r_k[i] * (observations[i] - means[k]) ** 2 for i in range(N)) / N_k
                sigmas[k] = max(math.sqrt(var_k), 1e-3)
                weights[k] = N_k / N

            # Log-likelihood
            log_lik = 0.0
            for x in observations:
                p_x = sum(weights[k] * self._gaussian(x, means[k], sigmas[k]) for k in range(K))
                log_lik += math.log(p_x + 1e-300)

        jinn_score = math.tanh(log_lik / N + 1.0)

        return {
            "hidden_means": means,
            "hidden_weights": weights,
            "log_likelihood": log_lik,
            "jinn_score": jinn_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({
            "observations": [-2.0, -1.0, -1.5, 2.0, 2.5, 3.0],
            "n_hidden": 2,
            "n_iter": 30,
        })
        checks.append({
            "name": "two_means",
            "passed": len(r["hidden_means"]) == 2,
            "detail": "Two hidden components produce two means",
        })
        checks.append({
            "name": "weights_sum_to_one",
            "passed": abs(sum(r["hidden_weights"]) - 1.0) < 1e-6,
            "detail": "Component weights sum to 1",
        })
        checks.append({
            "name": "log_likelihood_negative",
            "passed": r["log_likelihood"] < 0,
            "detail": "Log-likelihood should be negative for valid probabilities",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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

#!/usr/bin/env python3
"""FatirGenerativeModel: Gaussian Mixture Model as a generative creation model.

Quran 35:1: "Praise be to Allah, the Originator (Fatir) of the heavens and earth,
who made the angels messengers with wings — two, three or four [pairs]." The
title Fatir (Originator / Creator ex nihilo) inspires a generative model: the
universe is drawn from a mixture of Gaussians, each component a distinct mode
of creation — analogous to the diversity of angel ranks described.
"""
from typing import Any, Dict, List, Optional
import math
import random


class FatirGenerativeModel:
    """Gaussian Mixture Model for generative sampling.

    Islamic source: Quran 35:1 — 'Praise Allah, Creator of heavens and earth, angels with wings'.
    """

    model_id = "QSM-335"
    islamic_source = "Quran 35:1 — 'Praise be to Allah, Creator (Fatir) of heavens and earth'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Fatir Generative Model"
        self.framework = "Generative model, Gaussian mixture model"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "GMM density: p(x) = Σ_k π_k * N(x; μ_k, σ_k²)",
            "Gaussian: N(x; μ, σ²) = (1/√2πσ²) exp(-(x-μ)²/2σ²)",
            "Mixing weights: Σ_k π_k = 1, π_k ≥ 0",
            "Log-likelihood: ℓ = Σ_i log Σ_k π_k N(x_i; μ_k, σ_k²)",
            "Sampling: z ~ Cat(π), x | z ~ N(μ_z, σ_z²)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "p(x) = Σ_k π_k * N(x; μ_k, σ_k²)",
            "N(x; μ, σ²) = exp(-(x-μ)²/2σ²) / sqrt(2πσ²)",
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _sample_normal(mu: float, sigma: float, rng: random.Random) -> float:
        """Box-Muller transform for normal sample."""
        u1 = rng.random() + 1e-300
        u2 = rng.random()
        z = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
        return mu + sigma * z

    @staticmethod
    def _gaussian_pdf(x: float, mu: float, sigma: float) -> float:
        if sigma <= 0:
            return 0.0
        z = (x - mu) / sigma
        return math.exp(-0.5 * z * z) / (sigma * math.sqrt(2 * math.pi))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Sample from a Gaussian mixture model.

        Parameters
        ----------
        inputs:
            n_components: int — number of Gaussian components (default 3).
            n_samples   : int — number of samples to draw (default 50).
            seed        : int (default 42).

        Returns
        -------
        dict: samples, component_weights, log_likelihood, fatir_score.
        """
        k = int(inputs.get("n_components", 3))
        n_samples = int(inputs.get("n_samples", 50))
        seed = int(inputs.get("seed", 42))

        k = max(1, min(k, 20))
        n_samples = max(1, min(n_samples, 10000))

        rng = random.Random(seed)

        # Build mixture components: means spread across [0, k*3], fixed sigma
        means = [i * 3.0 for i in range(k)]
        sigmas = [1.0] * k
        # Equal weights
        weights = [1.0 / k] * k

        # Sample
        samples = []
        for _ in range(n_samples):
            r = rng.random()
            cum = 0.0
            comp = k - 1
            for idx, w in enumerate(weights):
                cum += w
                if r <= cum:
                    comp = idx
                    break
            x = self._sample_normal(means[comp], sigmas[comp], rng)
            samples.append(x)

        # Log-likelihood of samples under the GMM
        log_lik = 0.0
        for x in samples:
            density = sum(w * self._gaussian_pdf(x, mu, sigma)
                          for w, mu, sigma in zip(weights, means, sigmas))
            log_lik += math.log(max(density, 1e-300))

        # Fatir score: normalised log-likelihood per sample
        avg_ll = log_lik / n_samples
        fatir_score = 1.0 / (1.0 + math.exp(-avg_ll))  # sigmoid

        return {
            "samples": samples,
            "component_weights": weights,
            "log_likelihood": log_lik,
            "fatir_score": fatir_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"n_components": 3, "n_samples": 100, "seed": 0})

        checks.append({
            "name": "samples_length",
            "passed": len(r["samples"]) == 100,
            "detail": "Returns correct number of samples",
        })
        checks.append({
            "name": "weights_sum_to_one",
            "passed": abs(sum(r["component_weights"]) - 1.0) < 1e-9,
            "detail": "Component weights sum to 1",
        })
        checks.append({
            "name": "fatir_score_range",
            "passed": 0.0 <= r["fatir_score"] <= 1.0,
            "detail": "Fatir score in [0,1]",
        })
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

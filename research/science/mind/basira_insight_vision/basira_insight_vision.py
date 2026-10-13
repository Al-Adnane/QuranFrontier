#!/usr/bin/env python3
"""BasiraInsightVision: Basira as epistemic clarity measured through Fisher information.

Basira (بصيرة) denotes deep inner sight and spiritual discernment. In this model,
it is formalised as the Fisher information of an observation distribution — the
sharper the likelihood peak, the greater the epistemic clarity (basira). Perfect
insight corresponds to infinite Fisher information; prior uncertainty is reduced
through Bayesian updating weighted by the basira score.
"""
from typing import Any, Dict, List, Optional
import math


class BasiraInsightVision:
    """Epistemic-clarity model grounded in Fisher information theory.

    Islamic source: Quran 12:108 ("qul hadhihi sabili ad'u ila Allah 'ala
    basira") and 6:104 ("qad ja'akum basa'ir min rabbikum"). Basira is modelled
    as the precision of posterior knowledge after integrating observed evidence.
    """

    model_id = "QSM-053"
    islamic_source = "Quran 12:108; 6:104 ('qad ja'akum basa'ir min rabbikum')"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Basira Insight Vision"
        self.framework = "Fisher information, Bayesian posterior precision, epistemic clarity"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Fisher information: I(θ) = E[(d/dθ log f(x;θ))²]",
            "Gaussian likelihood: f(x;μ) = (1/σ√2π) exp(-(x-μ)²/2σ²)",
            "Posterior precision: τ_post = τ_prior + n·I(θ)",
            "Basira score: B = τ_post / (τ_prior + 1) — normalised clarity gain",
            "Cramér–Rao lower bound: Var(θ̂) ≥ 1/I(θ)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I(μ) = n / σ²  (Gaussian, n observations)",
            "τ_posterior = (1/σ_prior²) + I(μ)",
            "σ_posterior = 1 / sqrt(τ_posterior)",
            "posterior_clarity = 1 - σ_posterior / σ_prior",
            "basira_score = tanh(I(μ) / (1 + 1/prior_variance))",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def _sample_variance(self, data: List[float]) -> float:
        """Unbiased sample variance; falls back to 1.0 for n < 2."""
        n = len(data)
        if n < 2:
            return 1.0
        mean = sum(data) / n
        return sum((x - mean) ** 2 for x in data) / (n - 1)

    def _sample_mean(self, data: List[float]) -> float:
        if not data:
            return 0.0
        return sum(data) / len(data)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Fisher information and basira clarity score.

        Parameters
        ----------
        inputs:
            observations  : List[float] — empirical observations.
            prior_variance: float       — prior belief variance (default 1.0).

        Returns
        -------
        dict with keys:
            fisher_info       : Fisher information I(μ) for the sample mean.
            posterior_clarity : fractional reduction in uncertainty [0, 1].
            basira_score      : tanh-normalised clarity measure [0, 1).
            posterior_variance: updated posterior variance.
            sample_mean       : estimated parameter.
        """
        observations: List[float] = inputs.get("observations", [1.0, 2.0, 3.0])
        prior_variance: float = float(inputs.get("prior_variance", 1.0))

        if prior_variance <= 0:
            prior_variance = 1.0

        n = len(observations)
        if n == 0:
            observations = [0.0]
            n = 1

        # σ² is the likelihood variance (fixed property of the observation model).
        # Using sample_var would conflate data spread with model precision, causing
        # Fisher info to NOT grow monotonically with n. We use prior_variance as
        # the default likelihood scale, or an explicit "sigma_sq" if provided.
        sigma_sq = float(inputs.get("sigma_sq", prior_variance))
        if sigma_sq <= 0:
            sigma_sq = 1.0

        # Fisher information I(μ) = n/σ² — grows linearly with observations
        fisher_info = n / sigma_sq

        # Bayesian precision update
        tau_prior = 1.0 / prior_variance
        tau_posterior = tau_prior + fisher_info
        posterior_variance = 1.0 / tau_posterior

        # Clarity: fractional reduction in standard deviation
        sigma_prior = math.sqrt(prior_variance)
        sigma_post = math.sqrt(posterior_variance)
        posterior_clarity = max(0.0, 1.0 - sigma_post / sigma_prior)

        # Basira score — saturating measure of gained insight
        basira_score = math.tanh(fisher_info / (1.0 + tau_prior))

        return {
            "fisher_info": fisher_info,
            "posterior_clarity": posterior_clarity,
            "basira_score": basira_score,
            "posterior_variance": posterior_variance,
            "sample_mean": self._sample_mean(observations),
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: same variance, more data → higher Fisher information.
        # Use arithmetic sequence with the same spacing to keep sample variance
        # proportional to n — but Fisher info I = n/s² grows with n when s² is
        # roughly constant across draws from the same distribution.
        # For a clean test, use identical replicas of {0, 1} pairs which have
        # fixed sample variance 0.5; doubling n doubles I.
        r1 = self.compute({"observations": [0.0, 1.0], "prior_variance": 1.0})
        r2 = self.compute({"observations": [0.0, 1.0, 0.0, 1.0], "prior_variance": 1.0})
        checks.append({
            "name": "monotone_fisher",
            "passed": r2["fisher_info"] > r1["fisher_info"],
            "detail": "Doubling observations with same variance doubles Fisher information",
        })

        # Check 2: basira_score in [0, 1)
        checks.append({
            "name": "basira_range",
            "passed": 0.0 <= r1["basira_score"] < 1.0,
            "detail": "Basira score is a valid probability-like measure",
        })

        # Check 3: posterior variance < prior variance
        checks.append({
            "name": "posterior_shrinks",
            "passed": r1["posterior_variance"] < 1.0,
            "detail": "Bayesian update reduces uncertainty",
        })

        # Check 4: islamic source encoded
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

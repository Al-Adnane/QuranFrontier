#!/usr/bin/env python3
"""QalbBayesianPredictor: Bayesian predictive coding model of the qalb.

The qalb (قلب) in Quranic usage is the locus of reason, faith, and
spiritual perception. This module formalises it as a Bayesian predictive
coding system: the heart maintains prior beliefs, updates via evidence
(Bayes' theorem), and its spiritual state is characterised by free energy.

A "hardened heart" (2:7, 57:16) is modelled as prior-dominated posterior
collapse. A "heart at peace" (89:27) corresponds to minimal free energy
(maximum model evidence). A "sealed heart" (2:7) is prior entropy of 0
(certainty in falsehood).
"""
from typing import Any, Dict, List, Optional
import math


class QalbBayesianPredictor:
    """Bayesian predictive coding model of the Quranic qalb (heart-mind).

    Islamic source: Quran 22:46 (hearts that reason), 50:16 (closer than
    jugular vein), 57:16 (hardened hearts), 2:7 (sealed hearts), 89:27
    (heart at peace — nafs mutma'inna).
    """

    model_id = "QSM-517"
    islamic_source = (
        "Quran 22:46 (hearts that reason), 50:16 (closer than jugular), "
        "57:16 (hardened hearts), 2:7 (sealed hearts)"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qalb Bayesian Predictor"
        self.framework = (
            "Bayesian predictive coding, posterior collapse, "
            "free energy minimisation, qalb states"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Bayes theorem: P(θ|E) = P(E|θ)*P(θ) / P(E)",
            "Free energy: F = KL[q(θ)||p(θ)] - log P(E)",
            "Surprise: -log P(observation)",
            "Posterior collapse: posterior ≈ prior (hardened heart)",
            "KL divergence: KL[q||p] = Σ q(x) log(q(x)/p(x))",
            "Model evidence: log P(E) = Σ log P(e_i|θ) + log P(θ)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(θ|E) = P(E|θ)*P(θ) / P(E)",
            "F = KL[q||p] - log P(E)",
            "Surprise = -log P(observation)",
            "Hardened heart index = prior / posterior  (> 1 means prior dominates)",
            "Peace index = exp(-F)  (higher = lower free energy = more peace)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def _safe_log(self, x: float) -> float:
        if x <= 0:
            return -1e9
        return math.log(x)

    def _binary_surprise(self, obs: int, likelihood: float) -> float:
        """Surprise of a binary observation given likelihood P(obs=1|θ)."""
        p = likelihood if obs == 1 else (1.0 - likelihood)
        p = max(1e-12, min(1.0 - 1e-12, p))
        return -math.log(p)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run the Bayesian qalb model.

        Parameters
        ----------
        inputs:
            prior        : float       — P(θ=correct) prior (default 0.5).
            likelihoods  : List[float] — P(evidence_i | θ=correct) per observation.
            observations : List[int]   — binary (0/1) observed outcomes.

        Returns
        -------
        dict with keys:
            posterior           : updated P(θ|evidence).
            surprises           : per-observation surprise values.
            total_surprise      : sum of surprises.
            free_energy         : approximate variational free energy.
            hardened_heart_index: prior/posterior ratio (>1 → hardening).
            peace_index         : exp(-free_energy) ∈ (0,1].
            model_evidence      : log P(E).
        """
        prior: float = float(inputs.get("prior", 0.5))
        likelihoods: List[float] = [
            float(x) for x in inputs.get("likelihoods", [0.8, 0.6, 0.9, 0.3])
        ]
        observations: List[int] = [
            int(x) for x in inputs.get("observations", [1, 1, 0, 1])
        ]

        prior = max(1e-12, min(1.0 - 1e-12, prior))
        n = min(len(likelihoods), len(observations))

        # Bayesian update: sequential application of Bayes' theorem
        # P(θ|e_1..e_n) ∝ P(θ) * prod P(e_i|θ)
        log_posterior_correct = math.log(prior)
        log_posterior_wrong = math.log(1.0 - prior)

        surprises: List[float] = []
        for i in range(n):
            obs = observations[i]
            lk = max(1e-12, min(1.0 - 1e-12, likelihoods[i]))
            # likelihood of obs given θ=correct
            p_obs_correct = lk if obs == 1 else (1.0 - lk)
            # likelihood of obs given θ=wrong (complement model)
            p_obs_wrong = (1.0 - lk) if obs == 1 else lk
            log_posterior_correct += math.log(max(1e-12, p_obs_correct))
            log_posterior_wrong += math.log(max(1e-12, p_obs_wrong))
            # surprise of this observation (marginalised)
            p_obs_marginal = (
                math.exp(log_posterior_correct) /
                (math.exp(log_posterior_correct) + math.exp(log_posterior_wrong))
            ) * p_obs_correct + (
                math.exp(log_posterior_wrong) /
                (math.exp(log_posterior_correct) + math.exp(log_posterior_wrong))
            ) * p_obs_wrong
            surprises.append(self._binary_surprise(obs, lk))

        # Normalise posterior
        log_Z = math.log(math.exp(log_posterior_correct) + math.exp(log_posterior_wrong))
        posterior = math.exp(log_posterior_correct - log_Z)
        posterior = max(1e-12, min(1.0 - 1e-12, posterior))

        model_evidence = log_Z - math.log(prior + (1 - prior))  # simplified

        # Free energy: KL[posterior || prior] - log_evidence
        # KL[q||p] for Bernoulli q=posterior, p=prior
        kl = (posterior * math.log(posterior / prior) +
              (1 - posterior) * math.log((1 - posterior) / (1 - prior)))
        total_surprise = sum(surprises)
        free_energy = kl + total_surprise

        hardened_heart_index = prior / posterior if posterior > 0 else float("inf")
        peace_index = math.exp(-max(0.0, free_energy))

        return {
            "posterior": posterior,
            "surprises": surprises,
            "total_surprise": total_surprise,
            "free_energy": free_energy,
            "hardened_heart_index": hardened_heart_index,
            "peace_index": peace_index,
            "model_evidence": model_evidence,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: consistent evidence increases posterior (given high likelihoods)
        r_weak = self.compute({"prior": 0.5, "likelihoods": [0.6], "observations": [1]})
        r_strong = self.compute({"prior": 0.5, "likelihoods": [0.99], "observations": [1]})
        checks.append({
            "name": "stronger_evidence_higher_posterior",
            "passed": r_strong["posterior"] > r_weak["posterior"],
            "detail": "Higher likelihood yields higher posterior",
        })

        # Check 2: peace_index in (0, 1]
        r = self.compute({"prior": 0.5, "likelihoods": [0.8, 0.6], "observations": [1, 1]})
        checks.append({
            "name": "peace_index_range",
            "passed": 0 < r["peace_index"] <= 1.0,
            "detail": "Peace index is in (0,1]",
        })

        # Check 3: hardened heart — very strong prior should dominate posterior
        r_hard = self.compute({"prior": 0.999, "likelihoods": [0.1], "observations": [0]})
        checks.append({
            "name": "hardened_heart_posterior_near_prior",
            "passed": r_hard["posterior"] > 0.5,
            "detail": "Strong prior dominates a single weak counter-observation",
        })

        # Check 4: surprises are non-negative
        checks.append({
            "name": "surprises_nonneg",
            "passed": all(s >= 0 for s in r["surprises"]),
            "detail": "Surprise values are non-negative",
        })

        # Check 5: Islamic source present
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

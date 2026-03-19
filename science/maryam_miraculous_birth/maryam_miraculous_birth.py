#!/usr/bin/env python3
"""MaryamMiraculousBirth: Parthenogenesis probability via Bayesian inference.

Maryam (مريم) — mentioned in Maryam:19-21. The miraculous birth is modelled
via Bayesian reasoning: the prior for miraculous events is updated by
prophetic context, yielding a Bayes factor for the event.
"""
from typing import Any, Dict, List, Optional
import math


class MaryamMiraculousBirth:
    """Bayesian inference model for miraculous birth probability.

    Islamic source: Maryam:19-21.
    Framework: Bayesian update, Bayes factor, prior probability of miraculous events.
    """

    model_id = "QSM-646"
    islamic_source = "Quran Maryam:19-21"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Maryam Miraculous Birth"
        self.framework = "Bayesian inference, Bayes factor, miraculous event probability"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Bayes theorem: P(H|E) = P(E|H)*P(H) / P(E)",
            "Bayes factor: K = P(E|H1) / P(E|H0)",
            "Posterior odds = prior odds * K",
            "P(miracle|prophet_context) >> P(miracle|random)",
            "Log-odds: log(P/(1-P))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(H|E) = P(E|H) * P(H) / P(E)",
            "K = P(E|miracle) / P(E|no_miracle)",
            "posterior_odds = prior_odds * K",
            "P_posterior = 1 / (1 + 1/posterior_odds)",
            "log_odds = log(P/(1-P))",
        ]

    def bayes_update(self, prior: float, likelihood_ratio: float) -> float:
        """Compute posterior probability via Bayes update.

        prior: P(H)
        likelihood_ratio: P(E|H) / P(E|~H)
        """
        prior = max(min(prior, 1.0 - 1e-15), 1e-15)
        prior_odds = prior / (1.0 - prior)
        posterior_odds = prior_odds * likelihood_ratio
        return posterior_odds / (1.0 + posterior_odds)

    def bayes_factor(self, P_E_given_H: float, P_E_given_notH: float) -> float:
        """K = P(E|H) / P(E|~H)."""
        return P_E_given_H / max(P_E_given_notH, 1e-300)

    def log_odds(self, p: float) -> float:
        """Log-odds = log(p/(1-p))."""
        p = max(min(p, 1 - 1e-15), 1e-15)
        return math.log(p / (1.0 - p))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Bayesian inference for miraculous event.

        Parameters
        ----------
        inputs:
            prior_miracle        : float — prior P(miracle) (default 1e-6)
            likelihood_prophet   : float — P(E|prophetic context) (default 0.9)
            likelihood_random    : float — P(E|random person) (default 1e-9)

        Returns
        -------
        dict with posterior_probability, bayes_factor, posterior_log_odds.
        """
        prior = float(inputs.get("prior_miracle", 1e-6))
        P_E_H = float(inputs.get("likelihood_prophet", 0.9))
        P_E_nH = float(inputs.get("likelihood_random", 1e-9))

        K = self.bayes_factor(P_E_H, P_E_nH)
        posterior = self.bayes_update(prior, K)
        log_o = self.log_odds(posterior)

        return {
            "prior_probability": prior,
            "bayes_factor": K,
            "posterior_probability": posterior,
            "posterior_log_odds": log_o,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Strong evidence increases posterior
        post_strong = self.bayes_update(0.01, 1000.0)
        post_weak = self.bayes_update(0.01, 1.0)
        checks.append({
            "name": "strong_evidence_increases_posterior",
            "passed": post_strong > post_weak,
            "detail": "Higher likelihood ratio gives higher posterior",
        })

        # Posterior in [0, 1]
        checks.append({
            "name": "posterior_in_unit_interval",
            "passed": 0.0 <= post_strong <= 1.0,
            "detail": "Posterior probability is in [0, 1]",
        })

        # Bayes factor > 1 when P(E|H) > P(E|~H)
        K = self.bayes_factor(0.9, 0.001)
        checks.append({
            "name": "bayes_factor_gt_1",
            "passed": K > 1.0,
            "detail": "Bayes factor > 1 supports the hypothesis",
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

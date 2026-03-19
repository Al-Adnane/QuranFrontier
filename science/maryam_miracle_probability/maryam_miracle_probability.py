#!/usr/bin/env python3
"""MaryamMiracleProbability: Bayesian updating for low-probability miraculous events.

The Quran states that Mary (Maryam) gave birth without a father (19:20-21),
described as a divine sign. This module models the epistemology of miracles
via Bayesian inference: how strong evidence from multiple witnesses updates a
rational prior on a low-probability event.
"""
from typing import Any, Dict, List, Optional
import math


class MaryamMiracleProbability:
    """Bayesian model for credibility updating of miraculous events.

    Islamic source: Quran 19:20-21 — virgin birth as divine miracle (ayah).
    """

    model_id = "QSM-319"
    islamic_source = "Quran 19:20-21 — virgin birth as divine miracle (ayah lil-alamin)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Maryam Miracle Probability"
        self.framework = "Bayesian updating for low-probability events, prior/posterior"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Bayes theorem: P(H|E) = P(E|H)*P(H) / P(E)",
            "Likelihood ratio: LR = P(E|miracle) / P(E|no miracle)",
            "Bayes factor: BF = P(E|H1) / P(E|H0)",
            "Posterior: P(H|E) = LR * P(H) / (LR * P(H) + (1-P(H)))",
            "Credibility: C = 1 - H(posterior) where H is binary entropy",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(H|E) = P(E|H)P(H)/P(E)",
            "P(E) = P(E|H)*P(H) + P(E|¬H)*(1-P(H))",
            "BF = P(E|H)/P(E|¬H)",
            "posterior_odds = BF * prior_odds",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Bayesian posterior probability for a miraculous event.

        Parameters
        ----------
        inputs:
            prior_prob      : float — prior P(miracle), default 1e-6.
            evidence_strength: float in (0,1) — P(evidence | miracle), default 0.99.
            n_witnesses     : int — independent confirmations, default 3.

        Returns
        -------
        dict: posterior_prob, bayes_factor, credibility, maryam_score.
        """
        prior = float(inputs.get("prior_prob", 1e-6))
        ev_strength = float(inputs.get("evidence_strength", 0.99))
        n_wit = int(inputs.get("n_witnesses", 3))

        prior = max(1e-12, min(1 - 1e-12, prior))
        ev_strength = max(1e-9, min(1 - 1e-9, ev_strength))
        n_wit = max(1, n_wit)

        # Likelihood of evidence given miracle (each witness independently confirms)
        p_e_given_h = ev_strength ** n_wit
        # Likelihood of evidence given no miracle (false witness rate)
        false_rate = 1.0 - ev_strength
        p_e_given_not_h = false_rate ** n_wit

        # Full probability of evidence
        p_e = p_e_given_h * prior + p_e_given_not_h * (1.0 - prior)
        if p_e < 1e-300:
            p_e = 1e-300

        posterior = (p_e_given_h * prior) / p_e
        posterior = max(0.0, min(1.0, posterior))

        # Bayes factor
        if p_e_given_not_h < 1e-300:
            bayes_factor = 1e300
        else:
            bayes_factor = p_e_given_h / p_e_given_not_h

        # Credibility: 1 - binary entropy of posterior
        def _h(p):
            if p <= 0 or p >= 1:
                return 0.0
            return -p * math.log2(p) - (1 - p) * math.log2(1 - p)

        credibility = max(0.0, 1.0 - _h(posterior))

        # Maryam score: log-odds compression via sigmoid
        log_odds = math.log(posterior / (1 - posterior + 1e-300) + 1e-300)
        maryam_score = 1.0 / (1.0 + math.exp(-log_odds / 10.0))

        return {
            "posterior_prob": posterior,
            "bayes_factor": bayes_factor,
            "credibility": credibility,
            "maryam_score": maryam_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_weak = self.compute({"prior_prob": 0.01, "evidence_strength": 0.6, "n_witnesses": 1})
        r_strong = self.compute({"prior_prob": 0.01, "evidence_strength": 0.99, "n_witnesses": 10})

        checks.append({
            "name": "posterior_increases_with_evidence",
            "passed": r_strong["posterior_prob"] >= r_weak["posterior_prob"],
            "detail": "Stronger evidence increases posterior",
        })
        checks.append({
            "name": "bayes_factor_positive",
            "passed": r_weak["bayes_factor"] > 0,
            "detail": "Bayes factor is positive",
        })
        checks.append({
            "name": "credibility_range",
            "passed": 0.0 <= r_weak["credibility"] <= 1.0,
            "detail": "Credibility in [0,1]",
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

#!/usr/bin/env python3
"""AlBayyinahBayesianEvidence: Bayesian evidence evaluation and likelihood ratio test.

Al-Bayyinah (البينة) means clear evidence or proof (Quran 98:1). This module
formalises evidence evaluation using sequential Bayesian updating: each piece
of evidence shifts the posterior toward truth, mirroring how clear evidence
overcomes doubt.
"""
from typing import Any, Dict, List, Optional
import math


class AlBayyinahBayesianEvidence:
    """Bayesian evidence model grounded in sequential posterior updating.

    Islamic source: Quran 98:1, "Those who disbelieve from the People of the Book
    would not stop until the clear evidence came to them".
    Each piece of bayyinah (clear evidence) updates the posterior via Bayes' rule,
    with the Bayes factor measuring the strength of evidence.
    """

    model_id = "QSM-398"
    islamic_source = "Quran 98:1, 'clear evidence (bayyinah) came to them'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Evidence strength thresholds (Jeffreys scale)
    EVIDENCE_THRESHOLDS = [
        (1.0, "anecdotal"),
        (3.0, "moderate"),
        (10.0, "strong"),
        (30.0, "very strong"),
        (100.0, "decisive"),
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Bayyinah Bayesian Evidence"
        self.framework = "Bayesian evidence evaluation, likelihood ratio test"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Bayes' theorem: P(H|E) = P(E|H)·P(H) / P(E)",
            "Likelihood ratio (Bayes factor): LR = P(E|H₁)/P(E|H₀)",
            "Posterior odds = LR × Prior odds",
            "Sequential update: apply LR n_pieces times",
            "Evidence strength via Jeffreys scale: anecdotal→moderate→strong→decisive",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "odds_posterior = LR × odds_prior",
            "P_posterior = odds / (1 + odds)",
            "Sequential: P_n = P_{n-1}·LR / (P_{n-1}·LR + (1-P_{n-1}))",
            "bayes_factor = LR^n_pieces",
            "bayyinah_score = tanh(log(bayes_factor))",
        ]

    def _classify_evidence(self, bayes_factor: float) -> str:
        """Classify evidence strength on Jeffreys scale."""
        if bayes_factor <= 0:
            return "no evidence"
        for threshold, label in reversed(self.EVIDENCE_THRESHOLDS):
            if bayes_factor >= threshold:
                return label
        return "anecdotal"

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute sequential Bayesian evidence update.

        Parameters
        ----------
        inputs:
            prior            : float — prior probability P(H) (default 0.5).
            likelihood_ratio : float — LR per piece of evidence (default 3.0).
            n_pieces         : int   — number of independent evidence pieces (default 5).

        Returns
        -------
        dict with keys: posterior, bayes_factor, evidence_strength, bayyinah_score.
        """
        prior = float(inputs.get("prior", 0.5))
        lr = float(inputs.get("likelihood_ratio", 3.0))
        n_pieces = int(inputs.get("n_pieces", 5))

        # Clamp inputs
        prior = max(1e-9, min(1.0 - 1e-9, prior))
        lr = max(1e-9, lr)
        n_pieces = max(1, n_pieces)

        # Sequential Bayesian update
        p = prior
        for _ in range(n_pieces):
            numerator = p * lr
            p = numerator / (numerator + (1.0 - p))

        posterior = p
        bayes_factor = lr ** n_pieces

        evidence_strength = self._classify_evidence(bayes_factor)

        # Bayyinah score: normalized log Bayes factor
        log_bf = math.log(bayes_factor) if bayes_factor > 0 else 0.0
        bayyinah_score = math.tanh(log_bf / 5.0)
        bayyinah_score = max(0.0, min(1.0, bayyinah_score))

        return {
            "posterior": round(posterior, 8),
            "bayes_factor": round(bayes_factor, 6),
            "evidence_strength": evidence_strength,
            "bayyinah_score": round(bayyinah_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"prior": 0.5, "likelihood_ratio": 3.0, "n_pieces": 1})
        # With prior=0.5 (odds=1) and LR=3: posterior_odds=3, posterior=3/4=0.75
        checks.append({
            "name": "single_update_correct",
            "passed": abs(r["posterior"] - 0.75) < 0.001,
            "detail": "Single Bayesian update: prior=0.5, LR=3 → posterior=0.75",
        })

        r_more = self.compute({"prior": 0.5, "likelihood_ratio": 3.0, "n_pieces": 10})
        checks.append({
            "name": "more_evidence_higher_posterior",
            "passed": r_more["posterior"] > r["posterior"],
            "detail": "More evidence pieces yield higher posterior",
        })

        r_strong = self.compute({"prior": 0.5, "likelihood_ratio": 100.0, "n_pieces": 3})
        checks.append({
            "name": "strong_evidence_classified",
            "passed": r_strong["evidence_strength"] in ["very strong", "decisive"],
            "detail": "High LR classified as very strong/decisive",
        })

        checks.append({
            "name": "bayyinah_score_range",
            "passed": 0.0 <= r["bayyinah_score"] <= 1.0,
            "detail": "Bayyinah score in [0,1]",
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

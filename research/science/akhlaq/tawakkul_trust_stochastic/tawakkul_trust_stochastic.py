#!/usr/bin/env python3
"""
Tawakkul Trust Stochastic Model (QSM-051)

Mathematical Framework: Bayesian inference + stochastic optimal stopping
Application: Modeling tawakkul (trust in Allah) as Bayesian prior updating
under uncertainty, with optimal stopping via the secretary problem.

Islamic Source:
  Quran 3:159 ("fa-tawakkal 'ala Allah inna Allah yuhibb al-mutawakkilin" —
    so place your trust in Allah; indeed Allah loves those who trust);
  Quran 65:3 ("wa man yatawakkal 'ala Allah fa huwa hasbuhu" —
    whoever trusts in Allah, He is sufficient for him);
  Hadith: "Tie your camel, then trust in Allah" (Tirmidhi) — tawakkul
    does not negate taking means (asbab), but relies on Allah for outcomes.

Tawakkul is modelled as a Bayesian agent whose prior confidence in Allah's
plan (θ₀) is updated through observed life events (evidence E):
  P(H|E) = P(E|H)·P(H) / P(E)   (Bayes' theorem)

Optimal stopping (when to act vs. wait) follows the classical secretary
problem: explore the first ⌊n/e⌋ candidates, then stop at the first
improvement — mirroring the Islamic principle of seeking the best timing
(tawakkul + asbab = acting at the right moment).
"""

from typing import Any, Dict, List, Optional
import math


class TawakkulTrustStochastic:
    """
    Tawakkul (trust in Allah) modelled via Bayesian inference and
    stochastic optimal stopping theory.

    Islamic Source: Quran 3:159, 65:3; Tirmidhi (tie your camel);
    Ibn Rajab al-Hanbali, Jami' al-Ulum wal-Hikam (on tawakkul and asbab).
    """

    model_id = "QSM-051"
    islamic_source = "Quran 3:159, 65:3; Hadith: 'tie your camel then trust Allah' (Tirmidhi)"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Tawakkul Trust Stochastic Model"
        self.framework = "Bayesian Inference + Stochastic Optimal Stopping"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Bayesian probability space (Omega, F, P)",
            "Prior distribution over trust parameter theta in [0, 1]",
            "Likelihood function P(E | H) for life-event evidence",
            "Posterior update via Bayes' theorem",
            "Secretary problem optimal stopping threshold n/e",
            "Expected-value functional E[V(tau)] over stopping times tau",
            "Beta distribution as conjugate prior for Bernoulli likelihoods",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Bayes' theorem: P(H|E) = P(E|H) * P(H) / P(E)",
            "Sequential Bayesian update: P_n(H) = P(E_n|H) * P_{n-1}(H) / Z_n",
            "Optimal stopping threshold: k* = floor(n / e)",
            "Secretary problem success probability: P_success -> 1/e as n -> inf",
            "Beta posterior: theta | data ~ Beta(alpha + successes, beta + failures)",
            "Expected posterior trust: E[theta | data] = alpha / (alpha + beta)",
            "Entropy of posterior: H(theta) = -sum p(theta) log p(theta)",
            "Tawakkul score: T = E[theta | data] * (1 - H(theta) / log(n+1))",
        ]

    def _beta_mean(self, alpha: float, beta: float) -> float:
        """Mean of Beta(alpha, beta) distribution."""
        return alpha / (alpha + beta) if (alpha + beta) > 0 else 0.5

    def _beta_variance(self, alpha: float, beta: float) -> float:
        """Variance of Beta(alpha, beta) distribution."""
        ab = alpha + beta
        if ab <= 0:
            return 0.25
        return (alpha * beta) / (ab * ab * (ab + 1))

    def _bayesian_update(self, prior: float, evidence_updates: List[float]) -> Dict[str, float]:
        """
        Sequential Bayesian update treating each evidence value in [0,1]
        as a soft likelihood ratio. Uses a Beta conjugate prior with
        alpha_0 = prior * 10, beta_0 = (1 - prior) * 10 (pseudo-count of 10).

        Each evidence e in [0,1]:
          - e > 0.5: supports H (positive update)
          - e < 0.5: weakens H (negative update)
        """
        pseudo_count = float(self.config.get("pseudo_count", 10.0))
        alpha = prior * pseudo_count
        beta = (1.0 - prior) * pseudo_count

        posterior_trace = [self._beta_mean(alpha, beta)]
        for e in evidence_updates:
            e_clamp = max(0.0001, min(0.9999, float(e)))
            # Soft likelihood: treat evidence as Bernoulli success rate
            # alpha increases proportionally to e, beta to (1-e)
            alpha += e_clamp
            beta += (1.0 - e_clamp)
            posterior_trace.append(self._beta_mean(alpha, beta))

        posterior_trust = self._beta_mean(alpha, beta)
        posterior_variance = self._beta_variance(alpha, beta)
        return {
            "alpha": alpha,
            "beta": beta,
            "posterior_trust": posterior_trust,
            "posterior_variance": posterior_variance,
            "posterior_trace": posterior_trace,
        }

    def _optimal_stopping_time(self, n: int, posterior_trust: float) -> Dict[str, Any]:
        """
        Secretary problem: given n decision opportunities, compute
        optimal stopping threshold k* = floor(n / e).
        Trust-weighted: if posterior_trust is high, agent is more patient
        (willing to wait longer), scaled as k_adjusted = k* * (1 + trust/2).
        """
        if n <= 0:
            return {"k_star": 0, "k_adjusted": 0, "success_probability": 0.0}

        k_star = max(1, math.floor(n / math.e))
        # Adjust stopping threshold based on trust level
        # High tawakkul => more patient, wait longer before committing
        patience_factor = 1.0 + posterior_trust / 2.0
        k_adjusted = min(n, max(1, round(k_star * patience_factor)))

        # Success probability for adjusted k
        if n > 0 and k_adjusted < n:
            # P(success | k) = (k/n) * sum_{j=k}^{n-1} 1/j
            p_sum = sum(1.0 / j for j in range(k_adjusted, n))
            success_prob = (k_adjusted / n) * p_sum
        else:
            success_prob = 1.0 / n if n > 0 else 0.0

        return {
            "k_star": k_star,
            "k_adjusted": k_adjusted,
            "success_probability": round(min(1.0, success_prob), 4),
            "patience_factor": round(patience_factor, 4),
        }

    def _expected_outcome(self, posterior_trust: float, posterior_variance: float,
                          optimal_stop: Dict[str, Any]) -> float:
        """
        Expected outcome score combining trust level, confidence (1/variance),
        and probability of optimal stopping success.
        E[outcome] = posterior_trust * success_prob * certainty_bonus
        where certainty_bonus = 1 / (1 + sqrt(variance))
        """
        certainty_bonus = 1.0 / (1.0 + math.sqrt(max(0.0, posterior_variance)))
        success_prob = optimal_stop.get("success_probability", 0.5)
        return round(posterior_trust * success_prob * certainty_bonus, 4)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute tawakkul metrics via Bayesian updating and optimal stopping.

        Args:
            inputs: dict with:
                - prior_confidence (float in [0,1]): initial trust level, default 0.5
                - evidence_updates (list of floats in [0,1]): observed events,
                  values > 0.5 strengthen trust, < 0.5 weaken it
                - n_decisions (int): total decision opportunities, default 10

        Returns:
            dict with:
                - posterior_trust: updated Bayesian trust level
                - optimal_stopping_time: k_adjusted from secretary problem
                - expected_outcome: composite score
                - bayesian_detail: alpha, beta, variance
                - stopping_detail: k_star, success_probability, patience_factor
                - tawakkul_score: final composite score in [0,1]
                - verse_reference: Islamic source
        """
        if not isinstance(inputs, dict):
            inputs = {}

        prior_confidence = float(inputs.get("prior_confidence", 0.5))
        prior_confidence = max(0.001, min(0.999, prior_confidence))

        evidence_updates = inputs.get("evidence_updates", [])
        if not isinstance(evidence_updates, list):
            evidence_updates = []

        n_decisions = int(inputs.get("n_decisions", max(10, len(evidence_updates) + 5)))

        # Step 1: Bayesian update
        bayes_result = self._bayesian_update(prior_confidence, evidence_updates)
        posterior_trust = bayes_result["posterior_trust"]
        posterior_variance = bayes_result["posterior_variance"]

        # Step 2: Optimal stopping
        stop_result = self._optimal_stopping_time(n_decisions, posterior_trust)

        # Step 3: Expected outcome
        expected_outcome = self._expected_outcome(posterior_trust, posterior_variance, stop_result)

        # Step 4: Tawakkul score — integrates trust level with epistemic certainty
        certainty = 1.0 - math.sqrt(max(0.0, posterior_variance))
        tawakkul_score = round(0.6 * posterior_trust + 0.4 * certainty, 4)

        return {
            "posterior_trust": round(posterior_trust, 4),
            "optimal_stopping_time": stop_result["k_adjusted"],
            "expected_outcome": expected_outcome,
            "tawakkul_score": tawakkul_score,
            "bayesian_detail": {
                "prior_confidence": round(prior_confidence, 4),
                "alpha": round(bayes_result["alpha"], 4),
                "beta": round(bayes_result["beta"], 4),
                "posterior_variance": round(posterior_variance, 6),
                "n_evidence_points": len(evidence_updates),
            },
            "stopping_detail": stop_result,
            "verse_reference": "Quran 3:159, 65:3; Tirmidhi: 'tie your camel then trust Allah'",
            "islamic_source": self.islamic_source,
            "framework": self.framework,
        }

    def verify(self) -> Dict[str, Any]:
        """Verify model correctness via internal consistency checks."""
        checks = []

        # Check 1: Bayesian update raises trust with positive evidence
        r1 = self._bayesian_update(0.5, [0.8, 0.9, 0.7])
        check1 = r1["posterior_trust"] > 0.5
        checks.append({"name": "positive_evidence_raises_trust", "passed": check1})

        # Check 2: Bayesian update lowers trust with negative evidence
        r2 = self._bayesian_update(0.5, [0.1, 0.2, 0.15])
        check2 = r2["posterior_trust"] < 0.5
        checks.append({"name": "negative_evidence_lowers_trust", "passed": check2})

        # Check 3: Optimal stopping threshold is within [1, n]
        s = self._optimal_stopping_time(20, 0.7)
        check3 = 1 <= s["k_adjusted"] <= 20
        checks.append({"name": "stopping_time_within_bounds", "passed": check3})

        # Check 4: compute returns all required keys
        result = self.compute({"prior_confidence": 0.6, "evidence_updates": [0.7, 0.8]})
        required_keys = ["posterior_trust", "optimal_stopping_time", "expected_outcome"]
        check4 = all(k in result for k in required_keys)
        checks.append({"name": "compute_returns_required_keys", "passed": check4})

        # Check 5: tawakkul_score in [0, 1]
        check5 = 0.0 <= result["tawakkul_score"] <= 1.0
        checks.append({"name": "tawakkul_score_in_unit_interval", "passed": check5})

        all_passed = all(c["passed"] for c in checks)
        return {"valid": all_passed, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}


if __name__ == "__main__":
    model = TawakkulTrustStochastic()
    result = model.compute({
        "prior_confidence": 0.6,
        "evidence_updates": [0.7, 0.8, 0.6, 0.9],
        "n_decisions": 15,
    })
    print(f"Posterior trust: {result['posterior_trust']}")
    print(f"Optimal stopping time: {result['optimal_stopping_time']}")
    print(f"Expected outcome: {result['expected_outcome']}")
    print(f"Tawakkul score: {result['tawakkul_score']}")
    v = model.verify()
    print(f"Verification: {v['valid']}, checks: {[c['name'] for c in v['checks'] if c['passed']]}")


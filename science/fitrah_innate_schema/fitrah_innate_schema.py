#!/usr/bin/env python3
"""FitrahInnateSchema: Fitrah (innate nature) as innate cognitive schema.

Ar-Rum 30 declares the fitrah as the original divine disposition on which
mankind is created; Al-A'raf 172 records the primordial covenant ('alastu
bi-rabbikum?'). Modelled as a Piagetian innate schema for moral recognition:
features activate the fitrah-schema; prior P(moral|feature) = P0 (innate);
Bayesian update incorporates experience.
"""
import math
from typing import Any, Dict, List, Optional


class FitrahInnateSchema:
    """Piagetian innate schema model of Quranic fitrah.

    Islamic source: Quran Ar-Rum:30; Al-A'raf:172 (fitrah as innate
    cognitive schema for moral recognition — Bayesian assimilation).
    """

    model_id = "QSM-695"
    islamic_source = "Quran Ar-Rum:30; Al-A'raf:172 (fitrah as innate moral schema — Bayesian update)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    FITRAH_PRIOR = 0.7  # innate prior P(moral) from fitrah

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Fitrah Innate Schema"
        self.framework = "Piagetian schema theory, Bayesian cognition, moral recognition, innate prior"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Schema activation: a = sum_i w_i * feature_i",
            "Fitrah prior: P(moral) = P0 = 0.7  (innate)",
            "Bayesian update: P(moral|evidence) = P(E|moral)*P0 / P(E)",
            "Posterior: P_post = P0 * L / (P0*L + (1-P0)*(1-L))",
            "Assimilation: schema_strength += delta * (new_input - schema_mean)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "a = sum_i w_i * f_i  (schema activation)",
            "P_post = P0*L / (P0*L + (1-P0)*(1-L))",
            "fitrah_prior = 0.7",
            "schema_update = alpha*(input - schema_mean)",
            "moral_recognition = P_post > 0.5",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute fitrah schema activation and Bayesian update.

        Parameters
        ----------
        inputs:
            features       : List[float] — binary/continuous moral features [0,1].
            weights        : List[float] — innate feature weights (default uniform).
            likelihood     : float — P(evidence | moral) in [0,1].
            prior          : float — prior P(moral); defaults to fitrah prior 0.7.

        Returns
        -------
        dict with keys:
            schema_activation  : weighted sum of features.
            posterior_moral    : P(moral | evidence) via Bayes.
            moral_recognised   : True if posterior > 0.5.
            fitrah_prior       : used prior (0.7 if default).
            prior_to_posterior : posterior - prior (belief shift).
        """
        features: List[float] = [float(x) for x in inputs.get("features", [0.8, 0.7, 0.9, 0.6])]
        weights: List[float] = [float(w) for w in inputs.get("weights", [])]
        L: float = float(inputs.get("likelihood", 0.8))
        P0: float = float(inputs.get("prior", self.FITRAH_PRIOR))

        n = len(features)
        if len(weights) < n:
            weights = weights + [1.0 / n] * (n - len(weights))
        w_total = sum(weights[:n])
        if w_total <= 0:
            w_total = 1.0
        norm_w = [weights[i] / w_total for i in range(n)]

        activation = sum(features[i] * norm_w[i] for i in range(n))

        L = max(0.0, min(1.0, L))
        P0 = max(0.0, min(1.0, P0))

        denom = P0 * L + (1.0 - P0) * (1.0 - L)
        if denom < 1e-12:
            posterior = P0
        else:
            posterior = P0 * L / denom

        return {
            "schema_activation": activation,
            "posterior_moral": posterior,
            "moral_recognised": posterior > 0.5,
            "fitrah_prior": P0,
            "prior_to_posterior": posterior - P0,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: strong evidence -> high posterior
        r = self.compute({"likelihood": 0.95, "prior": 0.7})
        checks.append({
            "name": "strong_evidence_high_posterior",
            "passed": r["posterior_moral"] > 0.85,
            "detail": "Strong evidence significantly raises posterior",
        })

        # Check 2: weak evidence -> posterior near prior
        r2 = self.compute({"likelihood": 0.5, "prior": 0.7})
        checks.append({
            "name": "weak_evidence_near_prior",
            "passed": abs(r2["posterior_moral"] - 0.7) < 0.15,
            "detail": "Likelihood=0.5 leaves posterior near prior",
        })

        # Check 3: posterior in [0,1]
        checks.append({
            "name": "posterior_range",
            "passed": 0.0 <= r["posterior_moral"] <= 1.0,
            "detail": "Posterior probability in [0,1]",
        })

        # Check 4: islamic source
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

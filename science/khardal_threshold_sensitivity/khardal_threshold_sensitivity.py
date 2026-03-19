#!/usr/bin/env python3
"""KhardalThresholdSensitivity: Mustard seed as minimum detectable evidence.

Khardal (خردل — mustard seed) appears in Luqman:16 and Al-Anbiya:47 as
the smallest unit of deed that Allah's accounting registers. This is
modelled as the detection threshold: the quantum of evidence below which
no inference is possible. Bayesian updating is triggered only when
likelihood ratio P(E|H) / P(E|~H) exceeds a threshold epsilon.
"""
from typing import Any, Dict, List, Optional
import math


class KhardalThresholdSensitivity:
    """Detection-threshold model of divine accounting (khardal).

    Islamic source: Quran Luqman:16 (ya bunayya innaha in taku mithqala
    habbatin min khardalin ya'ti biha Allah);
    Al-Anbiya:47 (wa nada'u al-mawaziyna al-qist li-yawm al-qiyamah).
    """

    model_id = "QSM-567"
    islamic_source = "Quran Luqman:16; Al-Anbiya:47"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Khardal Threshold Sensitivity"
        self.framework = (
            "Detection threshold; Bayesian likelihood ratio; "
            "minimum evidence quantum; signal detection theory; d-prime"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Detection: signal detected if LR = P(E|H)/P(E|~H) > epsilon",
            "Bayesian update: P(H|E) = P(E|H)*P(H) / P(E)",
            "d-prime: d' = (mu_signal - mu_noise) / sigma",
            "Threshold epsilon = khardal quantum of evidence",
            "Posterior change: |P(H|E) - P(H)| >= delta_threshold",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "LR = P(E|H) / P(E|~H)",
            "P(H|E) = P(E|H)*P(H) / (P(E|H)*P(H) + P(E|~H)*(1-P(H)))",
            "delta_E >= hbar*omega/2 (minimum detectable quantum)",
            "d' = (mu_s - mu_n) / sigma",
            "khardal_score = 1 - exp(-LR / epsilon)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute detection and Bayesian update metrics.

        Parameters
        ----------
        inputs:
            prior_H        : float — prior P(H) (default 0.5).
            p_E_given_H    : float — likelihood P(E|H) (default 0.9).
            p_E_given_notH : float — likelihood P(E|~H) (default 0.1).
            epsilon        : float — khardal threshold for detection (default 0.01).

        Returns
        -------
        dict with keys:
            likelihood_ratio : LR = P(E|H)/P(E|~H).
            posterior_H      : P(H|E).
            posterior_change : |posterior - prior|.
            detected         : bool — LR > epsilon.
            khardal_score    : 1 - exp(-LR/epsilon).
        """
        prior_H: float = float(inputs.get("prior_H", 0.5))
        p_E_H: float = float(inputs.get("p_E_given_H", 0.9))
        p_E_nH: float = float(inputs.get("p_E_given_notH", 0.1))
        epsilon: float = float(inputs.get("epsilon", 0.01))

        prior_H = max(1e-12, min(1.0 - 1e-12, prior_H))
        p_E_H = max(1e-12, min(1.0, p_E_H))
        p_E_nH = max(1e-12, min(1.0, p_E_nH))
        if epsilon <= 0:
            epsilon = 1e-12

        lr = p_E_H / p_E_nH
        # Bayes theorem
        numerator = p_E_H * prior_H
        denominator = p_E_H * prior_H + p_E_nH * (1.0 - prior_H)
        posterior_H = numerator / max(denominator, 1e-30)
        posterior_change = abs(posterior_H - prior_H)
        detected = lr > epsilon
        khardal_score = min(1.0, 1.0 - math.exp(-lr / epsilon))

        return {
            "likelihood_ratio": lr,
            "posterior_H": posterior_H,
            "posterior_change": posterior_change,
            "detected": detected,
            "khardal_score": khardal_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"prior_H": 0.5, "p_E_given_H": 0.9, "p_E_given_notH": 0.1})
        checks.append({
            "name": "lr_positive",
            "passed": r["likelihood_ratio"] > 0,
            "detail": "Likelihood ratio is positive",
        })
        checks.append({
            "name": "posterior_shifts",
            "passed": r["posterior_H"] > 0.5,
            "detail": "Strong evidence shifts posterior above prior",
        })
        checks.append({
            "name": "detection_active",
            "passed": r["detected"] is True,
            "detail": "LR > epsilon triggers detection",
        })
        checks.append({
            "name": "khardal_score_range",
            "passed": 0.0 <= r["khardal_score"] <= 1.0,
            "detail": "Khardal score in [0, 1]",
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

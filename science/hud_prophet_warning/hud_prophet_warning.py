#!/usr/bin/env python3
"""HudProphetWarning: Hud's warning as signal detection theory.

Hud (هود) — prophet mentioned in Hud:50-60. His warning to the people of Aad
is modelled via signal detection theory: discriminability d' and optimal
threshold for heeding a warning signal.
"""
from typing import Any, Dict, List, Optional
import math


class HudProphetWarning:
    """Signal detection theory model for prophetic warning reception.

    Islamic source: Hud:50-60.
    Framework: Signal detection theory, d-prime, ROC curve, optimal threshold.
    """

    model_id = "QSM-652"
    islamic_source = "Quran Hud:50-60"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hud Prophet Warning"
        self.framework = "Signal detection theory, d-prime discriminability, ROC analysis"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "d' = (mu_signal - mu_noise) / sigma",
            "Hit rate: H = P(respond | signal)",
            "False alarm: FA = P(respond | noise)",
            "Optimal threshold: beta = P(noise)/P(signal) * (cost_miss/cost_FA)",
            "AUC = area under ROC curve",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "d' = (mu_signal - mu_noise) / sigma",
            "criterion c = -0.5 * (z_H + z_FA)",
            "beta = exp(-d'*c)",
            "A' = 0.5 + (H - FA) * (1 + H - FA) / (4*H*(1 - FA))",
            "Optimal: respond if likelihood ratio > beta",
        ]

    def d_prime(self, mu_signal: float, mu_noise: float, sigma: float) -> float:
        """Discriminability d' = (mu_signal - mu_noise) / sigma."""
        return (mu_signal - mu_noise) / max(sigma, 1e-9)

    def phi_normal_cdf(self, z: float) -> float:
        """Standard normal CDF using erf approximation."""
        return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

    def hit_rate(self, d: float, criterion: float = 0.0) -> float:
        """Hit rate H = Phi(d'/2 - criterion) for symmetric criterion."""
        return self.phi_normal_cdf(d / 2.0 - criterion)

    def false_alarm_rate(self, d: float, criterion: float = 0.0) -> float:
        """False alarm rate FA = Phi(-d'/2 - criterion)."""
        return self.phi_normal_cdf(-d / 2.0 - criterion)

    def sensitivity_A_prime(self, H: float, FA: float) -> float:
        """Non-parametric sensitivity A'."""
        if H >= FA:
            return 0.5 + (H - FA) * (1.0 + H - FA) / (4.0 * max(H, 1e-9) * max(1.0 - FA, 1e-9))
        else:
            return 0.5 - (FA - H) * (1.0 + FA - H) / (4.0 * max(FA, 1e-9) * max(1.0 - H, 1e-9))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute signal detection parameters.

        Parameters
        ----------
        inputs:
            mu_signal  : float — mean of signal distribution (default 2.0)
            mu_noise   : float — mean of noise distribution (default 0.0)
            sigma      : float — common standard deviation (default 1.0)
            criterion  : float — decision criterion (default 0.0)

        Returns
        -------
        dict with d_prime, hit_rate, false_alarm_rate, sensitivity_A_prime.
        """
        mu_s = float(inputs.get("mu_signal", 2.0))
        mu_n = float(inputs.get("mu_noise", 0.0))
        sigma = float(inputs.get("sigma", 1.0))
        c = float(inputs.get("criterion", 0.0))

        d = self.d_prime(mu_s, mu_n, sigma)
        H = self.hit_rate(d, c)
        FA = self.false_alarm_rate(d, c)
        Ap = self.sensitivity_A_prime(H, FA)

        return {
            "d_prime": d,
            "hit_rate": H,
            "false_alarm_rate": FA,
            "sensitivity_A_prime": Ap,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # d' increases with signal strength
        d1 = self.d_prime(1.0, 0.0, 1.0)
        d2 = self.d_prime(3.0, 0.0, 1.0)
        checks.append({
            "name": "d_prime_increases",
            "passed": d2 > d1,
            "detail": "d' increases with signal-noise separation",
        })

        # Hit rate > FA rate for positive d'
        H = self.hit_rate(2.0)
        FA = self.false_alarm_rate(2.0)
        checks.append({
            "name": "hit_gt_fa",
            "passed": H > FA,
            "detail": "Hit rate > false alarm rate for positive d'",
        })

        # A' in [0, 1]
        Ap = self.sensitivity_A_prime(0.8, 0.2)
        checks.append({
            "name": "a_prime_range",
            "passed": 0.0 <= Ap <= 1.0,
            "detail": "A' is in [0, 1]",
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

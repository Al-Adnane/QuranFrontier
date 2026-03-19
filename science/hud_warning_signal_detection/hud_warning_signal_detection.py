#!/usr/bin/env python3
"""HudWarningSignalDetection: Signal detection theory for prophetic warning.

Prophet Hud (peace be upon him) warned the people of Aad (Quran 11:50-60)
before their destruction. This is modelled using signal detection theory (SDT):
the warning is a signal, and the question is whether observers can distinguish
it from noise. The d-prime statistic measures discriminability, and the ROC
curve captures the hit-rate/false-alarm trade-off.
"""
from typing import Any, Dict, List, Optional
import math


class HudWarningSignalDetection:
    """Signal detection theory model for prophetic warning discriminability.

    Islamic source: Quran 11:50-60, Prophet Hud warning Aad before destruction.
    """

    model_id = "QSM-311"
    islamic_source = "Quran 11:50-60, Prophet Hud warning Aad before destruction"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hud Warning Signal Detection"
        self.framework = "Signal detection theory, ROC analysis, d-prime discriminability"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "d' = (mu_signal - mu_noise) / sigma_pooled (discriminability index)",
            "Hit rate HR = P(response=yes | signal present)",
            "False alarm rate FAR = P(response=yes | signal absent)",
            "ROC curve: (FAR, HR) as threshold varies",
            "AUC: area under ROC curve, equals P(signal > noise)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "d' = (mu_s - mu_n) / sqrt((sigma_s^2 + sigma_n^2)/2)",
            "HR = P(X > threshold | signal), FAR = P(X > threshold | noise)",
            "AUC = Phi(d'/sqrt(2))  for equal-variance Gaussian",
            "hud_score = AUC * (1 - FAR + HR) / 2",
        ]

    @staticmethod
    def _erf(x: float) -> float:
        """Approximation of error function."""
        # Abramowitz & Stegun approximation
        sign = 1 if x >= 0 else -1
        x = abs(x)
        t = 1.0 / (1.0 + 0.3275911 * x)
        poly = t * (0.254829592 + t * (-0.284496736 + t * (1.421413741 +
               t * (-1.453152027 + t * 1.061405429))))
        return sign * (1.0 - poly * math.exp(-x * x))

    @staticmethod
    def _phi(x: float) -> float:
        """Standard normal CDF."""
        return 0.5 * (1.0 + HudWarningSignalDetection._erf(x / math.sqrt(2.0)))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute signal detection statistics.

        Parameters
        ----------
        inputs:
            signal_values: list[float] — observations when signal is present.
            noise_values : list[float] — observations under noise only.
            threshold    : float       — decision threshold (default: midpoint of means).

        Returns
        -------
        dict with keys:
            d_prime         : float — discriminability index.
            hit_rate        : float — P(detect | signal present).
            false_alarm_rate: float — P(detect | no signal).
            auc             : float — area under ROC curve.
            hud_score       : float — composite warning effectiveness [0,1].
        """
        signal_values: List[float] = inputs.get("signal_values", [2.0, 3.0, 2.5, 3.5, 2.8])
        noise_values: List[float] = inputs.get("noise_values", [0.5, 1.0, 0.8, 1.2, 0.9])
        threshold: float = inputs.get("threshold", None)

        if len(signal_values) == 0:
            signal_values = [2.0, 3.0]
        if len(noise_values) == 0:
            noise_values = [0.5, 1.0]

        mu_s = sum(signal_values) / len(signal_values)
        mu_n = sum(noise_values) / len(noise_values)

        var_s = sum((x - mu_s) ** 2 for x in signal_values) / max(1, len(signal_values) - 1) \
                if len(signal_values) > 1 else 1.0
        var_n = sum((x - mu_n) ** 2 for x in noise_values) / max(1, len(noise_values) - 1) \
                if len(noise_values) > 1 else 1.0

        sigma_pooled = math.sqrt((var_s + var_n) / 2.0)
        if sigma_pooled < 1e-9:
            sigma_pooled = 1e-9

        d_prime = (mu_s - mu_n) / sigma_pooled

        if threshold is None:
            threshold = (mu_s + mu_n) / 2.0

        # Hit rate and false alarm rate
        hit_rate = sum(1 for x in signal_values if x > threshold) / len(signal_values)
        false_alarm_rate = sum(1 for x in noise_values if x > threshold) / len(noise_values)

        # AUC for equal-variance Gaussian
        auc = self._phi(d_prime / math.sqrt(2.0))

        hud_score = min(1.0, auc * (1.0 - false_alarm_rate + hit_rate) / 2.0)

        return {
            "d_prime": d_prime,
            "hit_rate": hit_rate,
            "false_alarm_rate": false_alarm_rate,
            "auc": auc,
            "hud_score": hud_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({
            "signal_values": [3.0, 4.0, 3.5, 4.5],
            "noise_values": [0.5, 1.0, 0.8, 1.2],
            "threshold": 2.0,
        })

        checks.append({
            "name": "d_prime_positive",
            "passed": r["d_prime"] > 0,
            "detail": "Signal mean above noise mean → positive d-prime",
        })
        checks.append({
            "name": "auc_above_chance",
            "passed": r["auc"] > 0.5,
            "detail": "AUC above 0.5 for detectable signal",
        })
        checks.append({
            "name": "hit_rate_range",
            "passed": 0.0 <= r["hit_rate"] <= 1.0,
            "detail": "Hit rate is a valid probability",
        })
        checks.append({
            "name": "hud_score_range",
            "passed": 0.0 <= r["hud_score"] <= 1.0,
            "detail": "Hud score is in [0,1]",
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

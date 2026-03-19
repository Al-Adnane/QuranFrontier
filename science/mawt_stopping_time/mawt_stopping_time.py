#!/usr/bin/env python3
"""MawtStoppingTime: Death as optimal stopping time in a stochastic life process.

Mawt (موت) means death. Al-Baqarah:28 and Al-Imran:185 affirm that every soul
shall taste death at its appointed term (ajal). This model formalises ajal as
the optimal stopping time tau* in a stochastic process: the first time the value
process V(X_t) crosses a threshold. The Snell envelope gives the optimal value.
"""
from typing import Any, Dict, List, Optional
import math


class MawtStoppingTime:
    """Optimal stopping model for the Quranic concept of ajal (appointed term).

    Islamic source: Quran Al-Baqarah:28; Al-Imran:185
    ('kullu nafsin dha'iqatu al-mawt').
    """

    model_id = "QSM-575"
    islamic_source = "Quran Al-Baqarah:28; Al-Imran:185 ('kullu nafsin dha'iqatu al-mawt')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Mawt Stopping Time"
        self.framework = "Optimal stopping theory, Snell envelope, stochastic process"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Stopping time: tau* = inf{t >= 0 : V(X_t) >= threshold}",
            "Snell envelope: J(t, x) = sup_{tau >= t} E[V(X_tau) | X_t = x]",
            "Expected ajal: E[tau] = sum_t t * P(tau = t)",
            "Life value process: V(X_t) = e^{-r*t} * phi(X_t)",
            "Geometric Brownian motion: dX = mu*X*dt + sigma*X*dW",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "tau* = inf{t: V(X_t) >= threshold}",
            "E[tau] = ajal (expected death time)",
            "Snell envelope J(t,x) = optimal stopping value",
            "P(tau > t) = exp(-lambda * t)  (exponential lifetime)",
            "Hazard rate h(t) = f(t) / S(t)",
        ]

    def _exponential_survival(self, t: float, lam: float) -> float:
        """Survival function S(t) = exp(-lambda * t)."""
        return math.exp(-lam * t)

    def _expected_stopping_time(self, lam: float) -> float:
        """E[tau] = 1/lambda for exponential distribution."""
        if lam <= 0:
            return float("inf")
        return 1.0 / lam

    def _snell_envelope_approx(self, value_path: List[float], threshold: float) -> Dict[str, Any]:
        """Approximate Snell envelope: find first crossing of threshold."""
        tau_star = None
        for i, v in enumerate(value_path):
            if v >= threshold:
                tau_star = i
                break
        if tau_star is None:
            tau_star = len(value_path)
        snell_value = value_path[tau_star] if tau_star < len(value_path) else value_path[-1]
        return {"tau_star": tau_star, "snell_value": snell_value}

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute optimal stopping time metrics.

        Parameters
        ----------
        inputs:
            lambda_rate   : float      — hazard rate (default 0.05).
            threshold     : float      — stopping threshold (default 0.8).
            value_path    : list[float] — value process realisation (default increasing path).
            t_eval        : float      — time to evaluate survival (default 10.0).

        Returns
        -------
        dict with keys:
            expected_ajal    : E[tau] = 1/lambda.
            survival_prob    : P(tau > t_eval).
            tau_star         : optimal stopping index from value_path.
            snell_value      : value at optimal stopping.
            hazard_rate      : lambda.
        """
        lam: float = float(inputs.get("lambda_rate", 0.05))
        threshold: float = float(inputs.get("threshold", 0.8))
        t_eval: float = float(inputs.get("t_eval", 10.0))

        if lam <= 0:
            lam = 0.05

        default_path = [0.1 * i for i in range(20)]  # linear 0 to 1.9
        value_path: List[float] = inputs.get("value_path", default_path)

        expected_ajal = self._expected_stopping_time(lam)
        survival = self._exponential_survival(t_eval, lam)
        snell = self._snell_envelope_approx(value_path, threshold)

        return {
            "expected_ajal": expected_ajal,
            "survival_prob": survival,
            "tau_star": snell["tau_star"],
            "snell_value": snell["snell_value"],
            "hazard_rate": lam,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"lambda_rate": 0.1, "threshold": 0.5})
        checks.append({
            "name": "expected_ajal_positive",
            "passed": r["expected_ajal"] > 0,
            "detail": "Expected stopping time is positive",
        })
        checks.append({
            "name": "survival_prob_in_range",
            "passed": 0.0 <= r["survival_prob"] <= 1.0,
            "detail": "Survival probability is in [0,1]",
        })
        checks.append({
            "name": "higher_hazard_lower_expected",
            "passed": self.compute({"lambda_rate": 0.2})["expected_ajal"]
                      < self.compute({"lambda_rate": 0.1})["expected_ajal"],
            "detail": "Higher hazard rate implies shorter expected life",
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

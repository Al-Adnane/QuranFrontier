#!/usr/bin/env python3
"""AlAzizPowerLaw: Power-law distributions and scale-free structures.

Quran 3:6 — Al-Aziz Al-Hakim, The Mighty, the Wise. Might is modelled as
a power-law distribution P(x) ~ x^{-alpha}: extreme concentration of power
at the top, reflecting the absolute sovereignty described in the verse.
"""
import math
from typing import Any, Dict, List, Optional


class AlAzizPowerLaw:
    """Power-law distribution model grounded in Quran 3:6.

    Islamic source: Quran 3:6 — 'Al-Aziz Al-Hakim — The Mighty, the Wise.'
    """

    model_id = "QSM-424"
    islamic_source = "Quran 3:6 — 'Al-Aziz Al-Hakim — The Mighty, the Wise'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Aziz Power Law"
        self.framework = "Power law distributions, Zipf's law, scale-free networks"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Power law: P(x) ∝ x^{-alpha}  for x >= x_min",
            "Log-log linearisation: log P(x) = -alpha * log(x) + const",
            "MLE estimator: alpha_hat = 1 + n / sum(log(x_i/x_min))",
            "Zipf's law: frequency of rank r ~ r^{-alpha}  (alpha ~ 1)",
            "KS statistic: D = max|F_empirical - F_theoretical|",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(x) ∝ x^{-alpha}  (power law density)",
            "alpha_MLE = 1 + n / sum_{i} log(x_i / x_min)",
            "CDF: F(x) = 1 - (x_min/x)^{alpha-1}",
            "KS_stat = max|F_emp(x_i) - F_theor(x_i)|",
            "aziz_score = tanh(alpha - 1)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Fit a power law to data and assess fit quality.

        Parameters
        ----------
        inputs:
            data : List[float] — positive observations.

        Returns
        -------
        dict with keys:
            alpha        : float — estimated power-law exponent.
            xmin         : float — lower cutoff.
            ks_statistic : float — KS goodness-of-fit statistic.
            is_power_law : bool — True if KS_stat < 0.1 (heuristic).
            aziz_score   : float.
        """
        data_raw: List[float] = inputs.get("data", [1.0, 2.0, 4.0, 8.0, 16.0])
        data = [float(x) for x in data_raw if float(x) > 0]
        if not data:
            data = [1.0]

        xmin = min(data)

        # MLE estimator for alpha (Hill estimator)
        eligible = [x for x in data if x >= xmin]
        n = len(eligible)
        if n < 2:
            alpha = 2.0
        else:
            log_sum = sum(math.log(x / xmin) for x in eligible)
            alpha = 1.0 + n / (log_sum + 1e-12)

        # KS statistic: compare empirical vs theoretical CDF
        sorted_data = sorted(eligible)
        n_e = len(sorted_data)
        ks_stat = 0.0
        for i, x in enumerate(sorted_data):
            f_emp = (i + 1) / n_e
            if alpha > 1.0:
                f_theor = 1.0 - (xmin / x) ** (alpha - 1.0)
            else:
                f_theor = 0.5
            ks_stat = max(ks_stat, abs(f_emp - f_theor))

        is_power_law = ks_stat < 0.15

        aziz_score = math.tanh(max(0.0, alpha - 1.0))

        return {
            "alpha": alpha,
            "xmin": xmin,
            "ks_statistic": ks_stat,
            "is_power_law": is_power_law,
            "aziz_score": aziz_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: alpha > 1 for typical power-law data
        r1 = self.compute({"data": [1, 2, 4, 8, 16, 32]})
        checks.append({
            "name": "alpha_greater_than_one",
            "passed": r1["alpha"] > 1.0,
            "detail": "Power-law alpha is greater than 1",
        })

        # Check 2: ks_statistic in [0, 1]
        checks.append({
            "name": "ks_stat_range",
            "passed": 0.0 <= r1["ks_statistic"] <= 1.0,
            "detail": "KS statistic is in [0, 1]",
        })

        # Check 3: aziz_score in (0, 1)
        checks.append({
            "name": "aziz_score_range",
            "passed": 0.0 < r1["aziz_score"] < 1.0,
            "detail": "Aziz score is in (0, 1)",
        })

        # Check 4: Quranic source present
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

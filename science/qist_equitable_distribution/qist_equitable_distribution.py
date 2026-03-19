#!/usr/bin/env python3
"""QistEquitableDistribution: Qist as optimal transport.

Qist (قسط — equity/justice) is modelled as minimising the Wasserstein
(earth-mover) distance between an actual wealth distribution and the
perfectly just distribution. Perfect qist corresponds to W = 0.
The model uses a 1-D discrete approximation of optimal transport.
"""
from typing import Any, Dict, List, Optional
import math


class QistEquitableDistribution:
    """Optimal-transport model of Quranic equity (qist).

    Islamic source: Quran Al-Hadid:25 (wa anzalna ma'ahu al-kitaba
    wal-mizana li-yaquma al-nasu bil-qist);
    Al-Maidah:8 (kunu qawwamina lillahi shuhada'a bil-qist).
    """

    model_id = "QSM-559"
    islamic_source = "Quran Al-Hadid:25; Al-Maidah:8"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qist Equitable Distribution"
        self.framework = (
            "Optimal transport; Wasserstein distance; "
            "earth-mover distance; Gini coefficient; distributive justice"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Wasserstein-1: W_1(mu, nu) = inf_gamma E[|X-Y|]",
            "Discrete W_1: W_1 = sum_i |CDF_mu(i) - CDF_nu(i)|",
            "Gini coefficient: G = 1 - 2 * sum_i L_i / n",
            "Perfect qist: W_1 = 0, Gini = 0",
            "Qist score: 1 - W_1 / W_max",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "W_p(mu,nu) = inf_gamma (integral |x-y|^p d_gamma)^{1/p}",
            "minimum W_p = 0 iff mu = nu (perfect qist)",
            "W_1 discrete: sum |CDF_mu - CDF_nu| * delta_x",
            "Gini = (2 * sum(i * x_i) / (n * sum(x_i))) - (n+1)/n",
            "qist_score = exp(-W_1 / mean_wealth)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    @staticmethod
    def _gini(values: List[float]) -> float:
        """Gini coefficient for a list of non-negative values."""
        n = len(values)
        if n == 0:
            return 0.0
        s = sorted(values)
        total = sum(s)
        if total <= 0:
            return 0.0
        cumsum = 0.0
        for i, v in enumerate(s):
            cumsum += v
        # Standard formula
        numer = sum((2 * (i + 1) - n - 1) * s[i] for i in range(n))
        return numer / (n * total)

    @staticmethod
    def _wasserstein1_discrete(p: List[float], q: List[float]) -> float:
        """W_1 between two equal-length discrete distributions."""
        n = len(p)
        if n == 0:
            return 0.0
        sp, sq = sum(p), sum(q)
        if sp <= 0 or sq <= 0:
            return 0.0
        cp = [x / sp for x in p]
        cq = [x / sq for x in q]
        # CDF difference summed — 1-D W_1
        cdf_p, cdf_q = 0.0, 0.0
        w1 = 0.0
        for i in range(n):
            cdf_p += cp[i]
            cdf_q += cq[i]
            w1 += abs(cdf_p - cdf_q)
        return w1

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute qist metrics between actual and just distributions.

        Parameters
        ----------
        inputs:
            actual    : List[float] — actual wealth distribution (default unequal).
            just      : List[float] — target just distribution (default uniform).

        Returns
        -------
        dict with keys:
            wasserstein_1 : W_1 earth-mover distance.
            gini_actual   : Gini of actual distribution.
            gini_just     : Gini of just distribution.
            qist_score    : exp(-W_1) measure of equity in (0, 1].
            is_perfect    : bool — W_1 < tolerance.
        """
        actual: List[float] = [
            float(x) for x in inputs.get("actual", [10.0, 20.0, 30.0, 40.0])
        ]
        just: List[float] = [
            float(x) for x in inputs.get("just", [25.0, 25.0, 25.0, 25.0])
        ]

        if not actual:
            actual = [1.0]
        if not just:
            just = [1.0]
        # Align lengths
        n = max(len(actual), len(just))
        while len(actual) < n:
            actual.append(0.0)
        while len(just) < n:
            just.append(0.0)

        w1 = self._wasserstein1_discrete(actual, just)
        gini_actual = self._gini(actual)
        gini_just = self._gini(just)
        qist_score = math.exp(-w1)
        is_perfect = w1 < 1e-9

        return {
            "wasserstein_1": w1,
            "gini_actual": gini_actual,
            "gini_just": gini_just,
            "qist_score": qist_score,
            "is_perfect": is_perfect,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        perfect = self.compute({"actual": [1.0, 1.0, 1.0], "just": [1.0, 1.0, 1.0]})
        checks.append({
            "name": "perfect_qist_w1_zero",
            "passed": perfect["is_perfect"] is True,
            "detail": "Identical distributions have W_1 = 0",
        })
        checks.append({
            "name": "perfect_qist_score_one",
            "passed": abs(perfect["qist_score"] - 1.0) < 1e-9,
            "detail": "Perfect distribution has qist score = 1",
        })
        unequal = self.compute({"actual": [10.0, 90.0], "just": [50.0, 50.0]})
        checks.append({
            "name": "unequal_w1_positive",
            "passed": unequal["wasserstein_1"] > 0,
            "detail": "Unequal distribution has positive W_1",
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

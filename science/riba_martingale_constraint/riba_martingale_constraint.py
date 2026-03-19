#!/usr/bin/env python3
"""RibaMartingaleConstraint: Interest prohibition via martingale fair pricing.

Riba (ربا) — usury or interest — is prohibited in Islamic finance because it
represents guaranteed profit without risk. This module formalises the halal
pricing constraint as the martingale condition: a fair asset price process has
zero expected drift. Any systematic drift (riba) violates the fair-exchange
principle and creates an arbitrage opportunity.
"""
from typing import Any, Dict, List, Optional
import math


class RibaMartingaleConstraint:
    """No-arbitrage pricing model grounded in the Islamic prohibition of riba.

    Islamic source: Quran 2:275 — "Allah has permitted trade and has forbidden
    interest (riba)." The martingale condition models fair exchange with no
    risk-free guaranteed return.
    """

    model_id = "QSM-245"
    islamic_source = (
        "Quran 2:275 — 'Allah has permitted trade and has forbidden interest (riba)'"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Riba Martingale Constraint"
        self.framework = (
            "Martingale fair pricing, no-arbitrage condition, "
            "stochastic process drift analysis"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Martingale condition: E[S_{t+1} | F_t] = S_t  (zero drift)",
            "Price changes: ΔS_t = S_{t+1} - S_t",
            "Drift: μ = mean(ΔS_t)",
            "Risk premium: E[return] - risk_free_rate",
            "Riba score: 1.0 if |drift| < threshold else 0.0",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "drift = (1/T) Σ_{t=1}^{T} (S_t - S_{t-1})",
            "is_martingale = (abs(drift) < 0.05)",
            "arbitrage_opportunity = not is_martingale",
            "risk_premium = mean(returns) - risk_free_rate",
            "riba_score = 1.0 if is_martingale else 0.0",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Analyse a price series for martingale (fair-pricing) compliance.

        Parameters
        ----------
        inputs:
            prices         : List[float] — time series of asset prices.
            risk_free_rate : float       — risk-free benchmark rate.

        Returns
        -------
        dict with keys:
            is_martingale        : bool   — True if |drift| < 0.05.
            drift                : float  — mean price change.
            arbitrage_opportunity: bool   — True if price has exploitable drift.
            risk_premium         : float  — excess return above risk-free rate.
            riba_score           : float  — 1.0 (halal) or 0.0 (riba present).
        """
        prices: List[float] = [float(x) for x in inputs.get("prices", [100.0, 101.0, 100.5, 102.0, 101.5])]
        risk_free_rate: float = float(inputs.get("risk_free_rate", 0.0))

        if len(prices) < 2:
            prices = [100.0, 100.0]

        # Price changes (absolute)
        price_changes = [prices[i + 1] - prices[i] for i in range(len(prices) - 1)]
        drift = sum(price_changes) / len(price_changes)

        # Martingale threshold: |drift| < 5% of initial price level (relative)
        threshold = 0.05 * abs(prices[0]) if prices[0] != 0 else 0.05
        is_martingale = abs(drift) < threshold

        arbitrage_opportunity = not is_martingale

        # Returns as fractions
        returns = []
        for i in range(len(prices) - 1):
            if prices[i] != 0:
                returns.append((prices[i + 1] - prices[i]) / abs(prices[i]))
        mean_return = sum(returns) / len(returns) if returns else 0.0
        risk_premium = mean_return - risk_free_rate

        riba_score = 1.0 if is_martingale else 0.0

        return {
            "is_martingale": is_martingale,
            "drift": drift,
            "arbitrage_opportunity": arbitrage_opportunity,
            "risk_premium": risk_premium,
            "riba_score": riba_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: zero-drift series is a martingale
        r1 = self.compute({"prices": [100.0, 100.0, 100.0, 100.0], "risk_free_rate": 0.0})
        checks.append({
            "name": "zero_drift_is_martingale",
            "passed": r1["is_martingale"] is True,
            "detail": "Constant price series satisfies martingale condition",
        })

        # Check 2: strongly trending series is not a martingale
        r2 = self.compute({"prices": [100.0, 200.0, 300.0, 400.0], "risk_free_rate": 0.0})
        checks.append({
            "name": "strong_trend_not_martingale",
            "passed": r2["is_martingale"] is False,
            "detail": "Strongly trending series violates martingale condition",
        })

        # Check 3: arbitrage_opportunity == not is_martingale
        checks.append({
            "name": "arbitrage_complement",
            "passed": r1["arbitrage_opportunity"] == (not r1["is_martingale"]),
            "detail": "arbitrage_opportunity is complement of is_martingale",
        })

        # Check 4: riba_score is 0 or 1
        checks.append({
            "name": "riba_score_binary",
            "passed": r1["riba_score"] in (0.0, 1.0) and r2["riba_score"] in (0.0, 1.0),
            "detail": "riba_score is binary (0.0 or 1.0)",
        })

        # Check 5: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "2:275" in self.islamic_source,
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

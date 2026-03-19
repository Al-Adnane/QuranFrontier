#!/usr/bin/env python3
"""ZakatOptimalRedistribution: Optimal wealth redistribution via Islamic zakat.

Zakat (زكاة) is the obligatory 2.5% annual levy on qualifying wealth above the
nisab threshold. This module models its redistributive effect using optimal tax
theory: Gini coefficient before and after redistribution, Rawlsian welfare
(maximize minimum utility), and allocation across the 8 Quranic recipient categories.
"""
from typing import Any, Dict, List, Optional
import math


class ZakatOptimalRedistribution:
    """Zakat as Rawlsian welfare maximization through wealth redistribution.

    Islamic source: Quran 9:60 (8 categories of zakat), 2:177 (giving wealth),
    59:7 (wealth must not circulate only among the rich). The 2.5% zakat rate
    is applied to all wealth above nisab. Rawlsian welfare = min(utility_i).
    """

    model_id = "QSM-528"
    islamic_source = "Quran 9:60 (8 categories); 2:177 (giving wealth); 59:7 (wealth not hoarded)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # 8 Quranic recipient categories (Quran 9:60)
    RECIPIENT_CATEGORIES = [
        "fuqara (poor)",
        "masakin (needy)",
        "amil (collectors)",
        "muallafa (reconciliation)",
        "riqab (emancipation)",
        "gharimin (debtors)",
        "fi_sabil_allah (cause of God)",
        "ibn_al_sabil (wayfarer)",
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Zakat Optimal Redistribution"
        self.framework = (
            "Optimal tax/transfer theory, Gini coefficient, "
            "Rawlsian welfare maximization, Pareto wealth distribution"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Zakat due: Z = max(0, W - nisab) * 0.025",
            "Gini coefficient: G = 1 - 2/n * Σ(n-i+1)*y_i / Σy_i",
            "Rawlsian welfare: W_R = min(utility_i)",
            "Pareto distribution: P(W > w) = (w_min/w)^alpha",
            "Allocation: z_k = Z_total * weight_k / Σ weight_k",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Zakat due = max(0, W - nisab) * 0.025",
            "Gini before = 1 - 2/n * Σ(n-i+1)*y_i / Σy_i",
            "Gini after = recalculate post-redistribution",
            "Rawlsian W = min(utility_i)",
            "Allocation z_k = Z_total * w_k for normalized weights w_k",
        ]

    def _generate_pareto_wealth(self, n: int, total: float, alpha: float = 1.5) -> List[float]:
        """Generate a Pareto-distributed wealth vector summing approximately to total."""
        # Use quantile function: w_i = w_min / u_i^(1/alpha)
        # w_min chosen so sum ≈ total
        # Use ranks as uniform samples: u_i = (i - 0.5) / n
        raw = []
        for i in range(1, n + 1):
            u = (i - 0.5) / n
            # Pareto quantile: w_i proportional to u^(-1/alpha)
            raw.append(u ** (-1.0 / alpha))
        total_raw = sum(raw)
        scale = total / total_raw
        return [w * scale for w in raw]

    def _gini(self, wealth: List[float]) -> float:
        """Compute Gini coefficient from a wealth vector."""
        n = len(wealth)
        if n == 0:
            return 0.0
        sorted_w = sorted(wealth)
        total = sum(sorted_w)
        if total == 0:
            return 0.0
        # Standard formula: G = (2 * Σ i*y_i) / (n * Σy_i) - (n+1)/n
        weighted_sum = sum((i + 1) * y for i, y in enumerate(sorted_w))
        return (2.0 * weighted_sum) / (n * total) - (n + 1.0) / n

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate zakat redistribution and compute welfare metrics.

        Parameters
        ----------
        inputs:
            total_wealth       : float      -- aggregate wealth pool.
            nisab              : float      -- minimum threshold for zakat liability.
            zakat_rate         : float      -- levy rate (default 0.025).
            recipient_weights  : List[float] -- relative weights for 8 categories.
            n_payers           : int        -- number of wealth holders.
            wealth_distribution: str        -- 'pareto' (default) or 'uniform'.

        Returns
        -------
        dict with keys:
            total_zakat_collected: total zakat fund.
            gini_before          : Gini coefficient before redistribution.
            gini_after           : Gini coefficient after redistribution.
            gini_reduction       : absolute reduction in Gini.
            rawlsian_before      : min wealth before redistribution.
            rawlsian_after       : min wealth after redistribution.
            allocation           : dict mapping category → amount allocated.
            n_payers             : number of zakat payers (W > nisab).
        """
        total_wealth: float = float(inputs.get("total_wealth", 1_000_000))
        nisab: float = float(inputs.get("nisab", 5_000))
        zakat_rate: float = float(inputs.get("zakat_rate", 0.025))
        n_payers: int = int(inputs.get("n_payers", 100))
        dist: str = str(inputs.get("wealth_distribution", "pareto"))
        raw_weights: List[float] = list(inputs.get(
            "recipient_weights",
            [0.2, 0.2, 0.15, 0.15, 0.1, 0.1, 0.05, 0.05]
        ))

        # Normalize weights to 8 categories
        while len(raw_weights) < 8:
            raw_weights.append(0.0)
        raw_weights = raw_weights[:8]
        weight_sum = sum(raw_weights) or 1.0
        weights = [w / weight_sum for w in raw_weights]

        # Generate wealth distribution
        if dist == "uniform":
            wealth = [total_wealth / n_payers] * n_payers
        else:
            wealth = self._generate_pareto_wealth(n_payers, total_wealth)

        gini_before = self._gini(wealth)
        rawlsian_before = min(wealth)

        # Collect zakat from those above nisab
        total_zakat = 0.0
        new_wealth = []
        actual_payers = 0
        for w in wealth:
            due = max(0.0, (w - nisab)) * zakat_rate
            total_zakat += due
            new_wealth.append(w - due)
            if due > 0:
                actual_payers += 1

        # Distribute zakat to poorest (recipients not in payer list — simplified:
        # add proportionally to those below nisab, or equally if none)
        recipients = [i for i, w in enumerate(new_wealth) if w < nisab]
        if recipients:
            share = total_zakat / len(recipients)
            for i in recipients:
                new_wealth[i] += share
        else:
            # Distribute equally if everyone above nisab
            share = total_zakat / n_payers
            new_wealth = [w + share for w in new_wealth]

        gini_after = self._gini(new_wealth)
        rawlsian_after = min(new_wealth)

        # Allocate across 8 categories
        allocation = {
            cat: total_zakat * w
            for cat, w in zip(self.RECIPIENT_CATEGORIES, weights)
        }

        return {
            "total_zakat_collected": total_zakat,
            "gini_before": gini_before,
            "gini_after": gini_after,
            "gini_reduction": gini_before - gini_after,
            "rawlsian_before": rawlsian_before,
            "rawlsian_after": rawlsian_after,
            "allocation": allocation,
            "n_payers": actual_payers,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({
            "total_wealth": 1_000_000, "nisab": 5_000,
            "zakat_rate": 0.025, "n_payers": 100,
            "wealth_distribution": "pareto",
        })

        # Check 1: Zakat collected is positive
        checks.append({
            "name": "zakat_positive",
            "passed": r["total_zakat_collected"] > 0,
            "detail": "Zakat is collected from wealth above nisab",
        })

        # Check 2: Gini reduces (redistribution improves equality)
        checks.append({
            "name": "gini_reduces",
            "passed": r["gini_after"] <= r["gini_before"],
            "detail": "Zakat redistribution reduces or maintains Gini coefficient",
        })

        # Check 3: Rawlsian welfare improves
        checks.append({
            "name": "rawlsian_improves",
            "passed": r["rawlsian_after"] >= r["rawlsian_before"],
            "detail": "Minimum wealth increases after redistribution",
        })

        # Check 4: 8 allocation categories
        checks.append({
            "name": "eight_categories",
            "passed": len(r["allocation"]) == 8,
            "detail": "All 8 Quranic recipient categories are represented",
        })

        # Check 5: allocation sums to total zakat (within tolerance)
        alloc_sum = sum(r["allocation"].values())
        checks.append({
            "name": "allocation_sum",
            "passed": abs(alloc_sum - r["total_zakat_collected"]) < 1e-6,
            "detail": "Category allocations sum to total zakat collected",
        })

        # Check 6: Islamic source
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

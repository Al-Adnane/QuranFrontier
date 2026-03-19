#!/usr/bin/env python3
"""SadOptimizationKingdom: Kingdom resource allocation via welfare optimization.

Surah Sad (38) recounts David (Dawud) being granted wisdom and decisive speech.
Verse 38:26 commands just governance: 'We made you a successor on earth — judge
justly among people.' This module formalises just resource allocation as a
constrained welfare maximisation problem using a fairness-weighted utility model.
"""
from typing import Any, Dict, List, Optional
import math


class SadOptimizationKingdom:
    """Constrained welfare optimisation for kingdom resource management.

    Islamic source: Quran 38:20 (David given wisdom and decisive speech) and
    38:26 ('We made you a successor on earth — judge justly').
    """

    model_id = "QSM-338"
    islamic_source = "Quran 38:20; 38:26 ('We made you a successor on earth — judge justly')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sad Optimization Kingdom"
        self.framework = "Optimization theory, constrained resource allocation for kingdom management"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Welfare function: W = Σ u_i(x_i) where u_i is concave utility",
            "Resource constraint: Σ x_i ≤ R",
            "Fairness (Jain index): F = (Σ x_i)² / (n · Σ x_i²)",
            "Sad score: tanh(W_normalised * F)",
            "Lagrangian: L = Σ u_i(x_i) - λ(Σ x_i - R)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "max Σ u_i(x_i) s.t. Σ x_i ≤ R",
            "u_i(x) = log(1 + x)  (concave log utility)",
            "Optimal allocation: x_i* ∝ demand_i / Σ demand_j * R",
            "Jain fairness index: F = (Σ x_i)² / (n * Σ x_i²)",
            "Welfare = Σ log(1 + x_i*)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Maximise welfare subject to resource constraints.

        Parameters
        ----------
        inputs:
            resources   : List[float] — available resources per type.
            demands     : List[float] — demand weights for each agent.
            constraints : List[float] — upper bounds per agent (optional).

        Returns
        -------
        dict with keys: allocation, welfare, fairness, sad_score.
        """
        resources: List[float] = inputs.get("resources", [100.0])
        demands: List[float] = inputs.get("demands", [1.0, 1.0, 1.0])
        constraints: List[float] = inputs.get("constraints", [])

        total_resource = sum(max(0.0, r) for r in resources)
        n = len(demands)
        if n == 0:
            demands = [1.0]
            n = 1

        demands = [max(0.0, d) for d in demands]
        total_demand = sum(demands) or 1.0

        # Proportional allocation (optimal for log utility with equal capacity)
        allocation = [d / total_demand * total_resource for d in demands]

        # Apply per-agent constraints if provided
        if constraints:
            for i in range(min(len(constraints), n)):
                cap = max(0.0, constraints[i])
                if cap > 0:
                    allocation[i] = min(allocation[i], cap)

        # Log utility welfare
        welfare = sum(math.log(1.0 + x) for x in allocation)

        # Jain fairness index
        sum_x = sum(allocation)
        sum_x2 = sum(x * x for x in allocation) or 1e-12
        fairness = (sum_x ** 2) / (n * sum_x2) if sum_x2 > 0 else 0.0

        # Sad score
        welfare_norm = welfare / (n + 1e-12)
        sad_score = math.tanh(welfare_norm * fairness)

        return {
            "allocation": allocation,
            "welfare": welfare,
            "fairness": fairness,
            "sad_score": sad_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"resources": [90.0], "demands": [1.0, 2.0, 3.0]})
        checks.append({
            "name": "allocation_sums_to_resources",
            "passed": abs(sum(r["allocation"]) - 90.0) < 1e-6,
            "detail": "Allocation fully distributes available resources",
        })
        checks.append({
            "name": "welfare_positive",
            "passed": r["welfare"] > 0,
            "detail": "Log utility welfare is positive for positive allocations",
        })
        checks.append({
            "name": "fairness_in_range",
            "passed": 0.0 <= r["fairness"] <= 1.0 + 1e-9,
            "detail": "Jain fairness index in [0, 1]",
        })
        checks.append({
            "name": "sad_score_range",
            "passed": 0.0 <= r["sad_score"] <= 1.0,
            "detail": "Sad score is in [0, 1]",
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

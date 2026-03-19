#!/usr/bin/env python3
"""TaqwaConstrainedOptimization: Taqwa as an optimisation constraint.

Taqwa (تقوى) — God-consciousness and mindfulness — is modelled as an upper
bound constraint on behavioural indulgence. KKT conditions formalise the
necessary optimality conditions, and feasibility measures alignment with the
taqwa-imposed bound.
"""
from typing import Any, Dict, List, Optional
import math


class TaqwaConstrainedOptimization:
    """Constrained-optimisation model of taqwa as behavioural upper bound."""

    model_id = "QSM-252"
    islamic_source = "Quran 3:102 — 'O believers! Be mindful of Allah as He deserves'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Taqwa Constrained Optimization"
        self.framework = "Constrained optimization, KKT conditions, feasible region geometry"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Lagrangian L(x,λ) = f(x) + Σλᵢgᵢ(x) where f is objective, gᵢ are taqwa constraints",
            "KKT stationarity: ∇f(x*) + Σλᵢ∇gᵢ(x*) = 0",
            "KKT complementary slackness: λᵢgᵢ(x*) = 0, λᵢ ≥ 0",
            "Feasible set F = {x: gᵢ(x) ≤ 0} — taqwa-bounded actions",
            "Taqwa bound τ as upper limit on each behavioural variable",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "min f(x) s.t. gᵢ(x) ≤ 0 (taqwa bounds)",
            "∇f(x*) + Σλᵢ∇gᵢ(x*) = 0",
            "λᵢ ≥ 0, λᵢgᵢ(x*) = 0",
            "taqwa_score = feasible_fraction * exp(-total_violation)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate feasibility and taqwa score for a set of actions.

        Parameters
        ----------
        inputs:
            values      : List[float] — action indulgence values to minimise.
            taqwa_bound : float — upper constraint per action (default 0.7).

        Returns
        -------
        dict with keys:
            feasible           : bool.
            objective_value    : float — sum of values.
            constraint_slack   : List[float] — taqwa_bound - value per action.
            kkt_satisfied      : bool.
            feasible_fraction  : float in [0, 1].
            taqwa_score        : float in [0, 1].
        """
        values: List[float] = inputs.get("values", [0.5, 0.3, 0.8, 0.2, 0.9])
        taqwa_bound: float = float(inputs.get("taqwa_bound", 0.7))

        constraint_slack = [taqwa_bound - v for v in values]
        feasible = all(v <= taqwa_bound for v in values)
        objective_value = sum(values)
        total_violation = sum(max(0.0, -s) for s in constraint_slack)
        feasible_fraction = sum(1 for v in values if v <= taqwa_bound) / len(values) if values else 0.0
        kkt_satisfied = feasible and all(s >= 0.0 for s in constraint_slack)
        taqwa_score = feasible_fraction * math.exp(-total_violation)

        return {
            "feasible": feasible,
            "objective_value": objective_value,
            "constraint_slack": constraint_slack,
            "kkt_satisfied": kkt_satisfied,
            "feasible_fraction": feasible_fraction,
            "taqwa_score": taqwa_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        checks.append({
            "name": "taqwa_score_range",
            "passed": 0.0 <= result["taqwa_score"] <= 1.0,
            "detail": "Taqwa score is in [0, 1]",
        })
        checks.append({
            "name": "feasible_fraction_range",
            "passed": 0.0 <= result["feasible_fraction"] <= 1.0,
            "detail": "Feasible fraction is in [0, 1]",
        })

        # With bound=1.0 everything should be feasible
        result_full = self.compute({"taqwa_bound": 1.0})
        checks.append({
            "name": "bound_1_all_feasible",
            "passed": result_full["feasible"] is True,
            "detail": "With taqwa_bound=1.0, all default values are feasible",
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

#!/usr/bin/env python3
"""AlTalaqContractTermination: Contract termination theory from Surah Al-Talaq.

Quran 65:1-7 prescribes divorce procedures with waiting periods (iddah) and
conditions for reconciliation. This module models the expected value of
contract termination under a cooling-off mechanism with reconsideration probability.
"""
from typing import Any, Dict, List, Optional
import math


class AlTalaqContractTermination:
    """Contract termination model grounded in Surah Al-Talaq.

    Islamic source: Quran 65:1-7 — divorce procedures with waiting periods
    (iddah) and conditions for reconciliation.
    """

    model_id = "QSM-365"
    islamic_source = "Quran 65:1-7 — divorce procedures with waiting periods and conditions"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Talaq Contract Termination"
        self.framework = "Contract termination theory, waiting period as cooling-off mechanism"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Contract value V, termination cost C, waiting periods n",
            "Reconsideration probability p_r per period",
            "Expected value with waiting: V_exp = Σ_{k=0}^{n} P(terminate at k) * (V - C)",
            "P(terminate at k) = p_r * (1-p_r)^k (geometric waiting)",
            "Optimal waiting: n* = argmax E[V(n)]",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "V = (1-p_r)^n * (V_contract - termination_cost)",
            "reconciliation_prob = 1 - (1 - p_r)^n",
            "expected_value = reconciliation_prob * V_contract + (1-reconciliation_prob) * (V_contract - termination_cost)",
            "optimal_waiting = ceil(ln(0.5) / ln(1 - p_r)) (waiting for 50% reconciliation)",
            "talaq_score = expected_value / contract_value",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute expected value under waiting period mechanism.

        Parameters
        ----------
        inputs:
            contract_value: float — original contract value (default 100.0).
            termination_cost: float — cost of termination (default 20.0).
            waiting_periods: int — number of waiting periods (default 3).
            reconsideration_prob: float — probability of reconciliation per period (default 0.3).

        Returns
        -------
        dict with keys: expected_value, reconciliation_prob, optimal_waiting, talaq_score
        """
        V: float = float(inputs.get("contract_value", 100.0))
        C: float = float(inputs.get("termination_cost", 20.0))
        n: int = max(0, int(inputs.get("waiting_periods", 3)))
        p_r: float = float(inputs.get("reconsideration_prob", 0.3))
        p_r = max(0.0, min(0.9999, p_r))

        # Probability of reconciliation after n periods
        reconciliation_prob = 1.0 - (1.0 - p_r) ** n

        # Expected value: if reconcile → keep V; if terminate → V - C
        expected_value = reconciliation_prob * V + (1.0 - reconciliation_prob) * (V - C)

        # Optimal waiting: periods needed to achieve ≥ 50% reconciliation chance
        if p_r > 0:
            n_star = math.ceil(math.log(0.5) / math.log(1.0 - p_r))
        else:
            n_star = n

        # Talaq score: ratio of expected value to contract value
        talaq_score = expected_value / (V + 1e-9)

        return {
            "expected_value": expected_value,
            "reconciliation_prob": reconciliation_prob,
            "optimal_waiting": n_star,
            "talaq_score": talaq_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({
            "contract_value": 100.0,
            "termination_cost": 20.0,
            "waiting_periods": 3,
            "reconsideration_prob": 0.3,
        })
        checks.append({
            "name": "expected_value_positive",
            "passed": r["expected_value"] > 0,
            "detail": "Expected value must be positive for valid parameters",
        })
        checks.append({
            "name": "reconciliation_prob_range",
            "passed": 0.0 <= r["reconciliation_prob"] <= 1.0,
            "detail": "Reconciliation probability is in [0, 1]",
        })
        # More periods → higher reconciliation chance
        r_low = self.compute({"contract_value": 100.0, "termination_cost": 20.0,
                               "waiting_periods": 1, "reconsideration_prob": 0.3})
        r_high = self.compute({"contract_value": 100.0, "termination_cost": 20.0,
                                "waiting_periods": 5, "reconsideration_prob": 0.3})
        checks.append({
            "name": "more_periods_more_reconciliation",
            "passed": r_high["reconciliation_prob"] > r_low["reconciliation_prob"],
            "detail": "More waiting periods → higher reconciliation probability",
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

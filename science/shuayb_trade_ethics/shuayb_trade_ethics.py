#!/usr/bin/env python3
"""ShuaybTradeEthics: Shuayb's market ethics as mechanism design.

Shuayb (شعيب) — prophet mentioned in Hud:84-86 and Al-A'raf:85. His
insistence on fair measurement is modelled as an incentive-compatible
mechanism: VCG mechanism and truth-telling as dominant strategy.
"""
from typing import Any, Dict, List, Optional
import math


class ShuaybTradeEthics:
    """Mechanism design model for fair trade and truth-telling.

    Islamic source: Hud:84-86; Al-A'raf:85.
    Framework: VCG mechanism, incentive compatibility, social welfare maximisation.
    """

    model_id = "QSM-654"
    islamic_source = "Quran Hud:84-86; Al-A'raf:85"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Shuayb Trade Ethics"
        self.framework = "Mechanism design, VCG, incentive compatibility, fair measurement"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "IC constraint: u(truth) >= u(cheat) for all types",
            "Social welfare: W = sum_i v_i(x)",
            "VCG payment: t_i = sum_{j!=i} v_j(x*) - h_i(v_{-i})",
            "Cheating gain: G = q_actual - q_reported (negative = shortchange)",
            "Honest equilibrium: G = 0 (no gain from cheating)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "W = sum_i v_i  (social welfare)",
            "IC: v_i(q_true) + t_i >= v_i(q_false) + t_i'",
            "VCG: dominant strategy is truth-telling",
            "Fraud penalty: p > cheating_gain => IC holds",
            "Measurement error: delta = |q_actual - q_measured| / q_actual",
        ]

    def social_welfare(self, valuations: List[float]) -> float:
        """W = sum_i v_i."""
        return sum(valuations)

    def cheating_gain(self, q_actual: float, q_reported: float,
                      price_per_unit: float) -> float:
        """Gain from misreporting quantity: G = (q_actual - q_reported) * price."""
        return (q_actual - q_reported) * price_per_unit

    def is_incentive_compatible(self, gain: float, penalty: float) -> bool:
        """IC holds if penalty >= cheating gain."""
        return penalty >= gain

    def measurement_error_fraction(self, q_actual: float, q_measured: float) -> float:
        """Relative measurement error |q_actual - q_measured| / q_actual."""
        return abs(q_actual - q_measured) / max(abs(q_actual), 1e-9)

    def vcg_payment(self, own_value: float, others_values: List[float],
                    allocation: float = 1.0) -> float:
        """Simplified VCG payment = sum of others' values (Clarke pivot)."""
        return sum(others_values) * allocation

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute trade ethics mechanism design parameters.

        Parameters
        ----------
        inputs:
            valuations       : List[float] — agent valuations (default [10, 8, 6])
            q_actual         : float — actual quantity (default 1.0 kg)
            q_reported       : float — reported quantity (default 1.0 kg)
            price_per_unit   : float — unit price (default 5.0)
            penalty          : float — penalty for fraud (default 20.0)

        Returns
        -------
        dict with social_welfare, cheating_gain, is_IC, measurement_error.
        """
        vals = inputs.get("valuations", [10.0, 8.0, 6.0])
        q_a = float(inputs.get("q_actual", 1.0))
        q_r = float(inputs.get("q_reported", 1.0))
        price = float(inputs.get("price_per_unit", 5.0))
        penalty = float(inputs.get("penalty", 20.0))

        W = self.social_welfare(vals)
        G = self.cheating_gain(q_a, q_r, price)
        IC = self.is_incentive_compatible(G, penalty)
        err = self.measurement_error_fraction(q_a, q_r)

        return {
            "social_welfare": W,
            "cheating_gain": G,
            "is_incentive_compatible": IC,
            "measurement_error_fraction": err,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Honest reporting -> zero cheating gain
        G_honest = self.cheating_gain(1.0, 1.0, 5.0)
        checks.append({
            "name": "honest_zero_gain",
            "passed": G_honest == 0.0,
            "detail": "Honest measurement gives zero cheating gain",
        })

        # High penalty -> IC holds
        G_fraud = self.cheating_gain(1.0, 0.8, 5.0)
        IC_high = self.is_incentive_compatible(G_fraud, 100.0)
        checks.append({
            "name": "high_penalty_ic_holds",
            "passed": IC_high,
            "detail": "High penalty makes truth-telling incentive compatible",
        })

        # Social welfare sums correctly
        W = self.social_welfare([10.0, 8.0, 6.0])
        checks.append({
            "name": "welfare_sum_correct",
            "passed": abs(W - 24.0) < 1e-9,
            "detail": "Social welfare = sum of valuations",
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

#!/usr/bin/env python3
"""Amanah Trust Game Theory (QSM-111)
Islamic Source: Quran 33:72 (the Trust offered to heavens, earth, mountains); 4:58 (return trusts to owners)
Math Framework: Repeated games, reputation mechanism design, principal-agent theory
"""
from typing import Any, Dict, List, Optional
import math


class AmanahTrustGameTheory:
    model_id = "QSM-111"
    islamic_source = "Quran 33:72 (Trust offered to heavens and earth); 4:58 (return trusts to their owners)"
    SCHOLARLY_TIER = "TIER_2_APPLIED"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Amanah Trust Game Theory"
        self.framework = "Repeated games, reputation mechanism, principal-agent theory"
        # Discount factor for future payoffs (close to 1 = patient agent)
        self.delta = self.config.get("delta", 0.9)
        # Stakes scaling factor
        self.stakes_scale = self.config.get("stakes_scale", 1.0)

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Reputation score: r_i = (C_i + 1) / (C_i + D_i + 2)  [Laplace-smoothed Beta posterior]",
            "Trust network value: V = Σ_i Σ_j r_i * r_j * stakes / n",
            "Nash equilibrium in trust game: cooperate iff r_i >= threshold",
            "Folk theorem: cooperation sustained iff δ >= (T-R)/(T-P)",
            "Optimal contract: w* = argmax Σ_i r_i * payoff_i - cost",
            "Amanah equilibrium: mutual cooperation is Nash when δ >= δ_critical",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "r_i = (C_i + 1) / (C_i + D_i + 2)  [Laplace smoothing reputation]",
            "V_network = Σ_{i,j} r_i * r_j * s  [pairwise trust value]",
            "δ_critical = (T - R) / (T - P)  [Folk theorem threshold]",
            "Payoff_coop = R = 3, Payoff_defect = T = 5, Sucker = S = 0, Punishment = P = 1",
            "Contract wage: w_i = r_i * stakes  [linear reputation contract]",
            "Amanah score = mean(r_i)  [average trustworthiness]",
        ]

    def _laplace_reputation(self, cooperate: int, defect: int) -> float:
        """Laplace-smoothed reputation (Beta posterior mean with uniform prior)."""
        return (cooperate + 1) / (cooperate + defect + 2)

    def _folk_theorem_threshold(self) -> float:
        """Critical discount factor for cooperation to be a Nash equilibrium.
        Standard Prisoner's Dilemma payoffs: T=5, R=3, P=1, S=0.
        """
        T, R, P = 5.0, 3.0, 1.0
        return (T - R) / (T - P)

    def _trust_network_value(self, reputation_vector: List[float], stakes: float) -> float:
        """Sum of pairwise trust products scaled by stakes."""
        n = len(reputation_vector)
        if n < 2:
            return reputation_vector[0] * stakes if n == 1 else 0.0
        total = 0.0
        for i in range(n):
            for j in range(i + 1, n):
                total += reputation_vector[i] * reputation_vector[j] * stakes
        return total

    def _optimal_contract(self, reputation_vector: List[float], stakes: float) -> Dict:
        """Linear reputation contract: wage proportional to reputation score."""
        wages = [r * stakes for r in reputation_vector]
        total_wage = sum(wages)
        return {
            "wages": wages,
            "total_wage_bill": total_wage,
            "efficiency": sum(r ** 2 for r in reputation_vector) / len(reputation_vector),
        }

    def _amanah_equilibrium(self, reputation_vector: List[float]) -> Dict:
        """Check if amanah (trust) equilibrium is sustained under Folk theorem."""
        delta_crit = self._folk_theorem_threshold()
        cooperators = [r for r in reputation_vector if r >= 0.5]
        fraction_trustworthy = len(cooperators) / max(len(reputation_vector), 1)
        equilibrium_sustained = self.delta >= delta_crit
        return {
            "delta": self.delta,
            "delta_critical": delta_crit,
            "equilibrium_sustained": equilibrium_sustained,
            "fraction_trustworthy": fraction_trustworthy,
            "amanah_score": sum(reputation_vector) / max(len(reputation_vector), 1),
        }

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute trust game theory metrics.

        inputs:
            agents: list of dicts {'trust_score': float, 'defect_history': int, 'cooperate_history': int}
            stakes: float (default 1.0)

        returns:
            reputation_vector, optimal_contract, amanah_equilibrium, trust_network_value
        """
        agents = inputs.get("agents", [
            {"trust_score": 0.8, "defect_history": 1, "cooperate_history": 9},
            {"trust_score": 0.5, "defect_history": 5, "cooperate_history": 5},
            {"trust_score": 0.2, "defect_history": 8, "cooperate_history": 2},
        ])
        stakes = float(inputs.get("stakes", 1.0))

        reputation_vector = []
        for agent in agents:
            c = agent.get("cooperate_history", 0)
            d = agent.get("defect_history", 0)
            # If explicit cooperate/defect history present, use Laplace formula
            if c + d > 0:
                r = self._laplace_reputation(c, d)
            else:
                # Fall back to provided trust_score
                r = float(agent.get("trust_score", 0.5))
            reputation_vector.append(max(0.0, min(1.0, r)))

        network_value = self._trust_network_value(reputation_vector, stakes)
        contract = self._optimal_contract(reputation_vector, stakes)
        equilibrium = self._amanah_equilibrium(reputation_vector)

        return {
            "reputation_vector": reputation_vector,
            "optimal_contract": contract,
            "amanah_equilibrium": equilibrium,
            "trust_network_value": network_value,
        }

    def verify(self) -> Dict:
        """Verify mathematical properties of the model."""
        checks = []

        # Check Laplace reputation bounds
        r_all_coop = self._laplace_reputation(100, 0)
        r_all_defect = self._laplace_reputation(0, 100)
        r_mid = self._laplace_reputation(5, 5)
        checks.append(f"Laplace reputation upper bound: {r_all_coop:.4f} < 1.0 → {r_all_coop < 1.0}")
        checks.append(f"Laplace reputation lower bound: {r_all_defect:.4f} > 0.0 → {r_all_defect > 0.0}")
        checks.append(f"Laplace reputation mid point ≈ 0.5: {r_mid:.4f} → {abs(r_mid - 0.5) < 0.1}")

        # Folk theorem threshold
        delta_crit = self._folk_theorem_threshold()
        checks.append(f"Folk theorem δ_critical = {delta_crit:.4f} ∈ (0,1) → {0 < delta_crit < 1}")

        # Network value non-negative
        rep_vec = [0.8, 0.6, 0.9]
        nv = self._trust_network_value(rep_vec, 2.0)
        checks.append(f"Trust network value >= 0: {nv:.4f} → {nv >= 0}")

        # compute() returns all required keys
        result = self.compute({})
        required_keys = ["reputation_vector", "optimal_contract", "amanah_equilibrium", "trust_network_value"]
        all_keys_present = all(k in result for k in required_keys)
        checks.append(f"All output keys present → {all_keys_present}")

        valid = (
            r_all_coop < 1.0
            and r_all_defect > 0.0
            and 0 < delta_crit < 1
            and nv >= 0
            and all_keys_present
        )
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

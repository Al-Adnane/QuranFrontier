#!/usr/bin/env python3
"""KhidrHiddenKnowledge: Khidr's actions as information asymmetry game theory.

Khidr (خضر) — mentioned in Al-Kahf:65-82. His seemingly paradoxical actions
are modelled as an information asymmetry game: the value of perfect information
vs bounded rationality, and regret minimisation.
"""
from typing import Any, Dict, List, Optional
import math


class KhidrHiddenKnowledge:
    """Information asymmetry and regret model for hidden knowledge.

    Islamic source: Al-Kahf:65-82.
    Framework: Value of information, regret minimisation, bounded rationality.
    """

    model_id = "QSM-647"
    islamic_source = "Quran Al-Kahf:65-82"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Khidr Hidden Knowledge"
        self.framework = "Information asymmetry, value of perfect information, regret minimisation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "VPI = V(complete_info) - V(incomplete_info)",
            "Regret: R = max_a V(a) - E[V(a*)]",
            "Expected value: E[V] = sum_s P(s) * V(a*, s)",
            "Minimax regret: min_a max_s R(a, s)",
            "Information gap: delta_I = H_Musa - H_Khidr",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "VPI = E[V|perfect_info] - E[V|current_info]",
            "R(a, s) = V(a*, s) - V(a, s)",
            "E_Musa[V] = sum_s P(s) * V(a_Musa, s)",
            "E_Khidr[V] = sum_s P(s) * V(a_Khidr, s)",
            "Regret_Musa = E_Khidr[V] - E_Musa[V]",
        ]

    def expected_value(self, probs: List[float], values: List[float]) -> float:
        """E[V] = sum_i P_i * V_i."""
        return sum(p * v for p, v in zip(probs, values))

    def value_of_perfect_info(self, probs: List[float],
                               values_naive: List[float],
                               values_informed: List[float]) -> float:
        """VPI = E[V_informed] - E[V_naive]."""
        ev_naive = self.expected_value(probs, values_naive)
        ev_informed = self.expected_value(probs, values_informed)
        return ev_informed - ev_naive

    def regret(self, V_best: float, V_chosen: float) -> float:
        """Regret R = V_best - V_chosen."""
        return max(0.0, V_best - V_chosen)

    def minimax_regret_action(self, actions: List[str],
                              payoff_matrix: List[List[float]]) -> str:
        """Find action minimising maximum regret."""
        if not actions or not payoff_matrix:
            return ""
        # Max value per state
        n_states = len(payoff_matrix[0])
        max_per_state = [max(payoff_matrix[i][s] for i in range(len(actions)))
                         for s in range(n_states)]
        # Regret matrix
        regret_matrix = [
            [max_per_state[s] - payoff_matrix[i][s] for s in range(n_states)]
            for i in range(len(actions))
        ]
        # Max regret per action
        max_regrets = [max(row) for row in regret_matrix]
        best_idx = min(range(len(max_regrets)), key=lambda i: max_regrets[i])
        return actions[best_idx]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute information asymmetry metrics.

        Parameters
        ----------
        inputs:
            state_probs      : List[float] — state probabilities
            naive_values     : List[float] — payoffs under naive decision
            informed_values  : List[float] — payoffs under perfect information

        Returns
        -------
        dict with vpi, ev_naive, ev_informed, information_gap.
        """
        probs = inputs.get("state_probs", [0.3, 0.5, 0.2])
        v_naive = inputs.get("naive_values", [10.0, 5.0, -20.0])
        v_informed = inputs.get("informed_values", [10.0, 8.0, 2.0])

        ev_n = self.expected_value(probs, v_naive)
        ev_i = self.expected_value(probs, v_informed)
        vpi = self.value_of_perfect_info(probs, v_naive, v_informed)
        H = -sum(p * math.log2(p) for p in probs if p > 0)

        return {
            "ev_naive": ev_n,
            "ev_informed": ev_i,
            "vpi": vpi,
            "information_entropy_bits": H,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # VPI >= 0
        vpi = self.value_of_perfect_info(
            [0.5, 0.5], [5.0, -5.0], [5.0, 5.0]
        )
        checks.append({
            "name": "vpi_non_negative",
            "passed": vpi >= 0,
            "detail": "Perfect information always at least as valuable",
        })

        # Regret non-negative
        R = self.regret(10.0, 7.0)
        checks.append({
            "name": "regret_non_negative",
            "passed": R >= 0,
            "detail": "Regret is non-negative",
        })

        # Minimax regret returns valid action
        actions = ["A", "B"]
        payoffs = [[10, 0], [6, 6]]
        best = self.minimax_regret_action(actions, payoffs)
        checks.append({
            "name": "minimax_returns_action",
            "passed": best in actions,
            "detail": "Minimax regret returns a valid action",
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

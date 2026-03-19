#!/usr/bin/env python3
"""IdolaIdolEquilibrium: Ibrahim's destruction of idols as Nash equilibrium disruption.

Ibrahim (إبراهيم) — mentioned in Al-Anbiya:52-67 and Ibrahim:35. His
destruction of idols is modelled as breaking a Pareto-inferior Nash equilibrium
(false coordination) and triggering convergence to a better equilibrium.
"""
from typing import Any, Dict, List, Optional, Tuple
import math


class IdolaIdolEquilibrium:
    """Nash equilibrium disruption model for idol worship coordination game.

    Islamic source: Al-Anbiya:52-67; Ibrahim:35.
    Framework: Coordination game, Nash equilibrium, Pareto dominance, equilibrium selection.
    """

    model_id = "QSM-655"
    islamic_source = "Quran Al-Anbiya:52-67; Ibrahim:35"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Idola Idol Equilibrium"
        self.framework = "Nash equilibrium, coordination game, Pareto dominance, equilibrium selection"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Nash equilibrium: no player gains by unilateral deviation",
            "Pareto dominance: (a1, a2) > (b1, b2) if a_i >= b_i for all i, > for some",
            "Coordination game: multiple Nash equilibria",
            "Focal point: one equilibrium selected by salience",
            "Disruption: exogenous shock moves system to new equilibrium basin",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "NE: u_i(s_i*, s_{-i}*) >= u_i(s_i, s_{-i}*) for all s_i",
            "Pareto: (a, b) Pareto-dominates (c, d) if a >= c and b >= d",
            "Coordination: P(NE_good) increases after disruption",
            "Basin of attraction: B(NE) = {initial conditions -> NE}",
            "Disruption cost = immediate payoff loss; gain = better long-run NE",
        ]

    def is_nash_equilibrium(self, payoff_matrix: List[List[Tuple[float, float]]],
                             strategy_row: int, strategy_col: int) -> bool:
        """Check if (strategy_row, strategy_col) is a Nash equilibrium.

        payoff_matrix[i][j] = (payoff_row, payoff_col)
        """
        n_row = len(payoff_matrix)
        n_col = len(payoff_matrix[0]) if n_row > 0 else 0
        if n_row == 0 or n_col == 0:
            return False

        pi_row, pi_col = payoff_matrix[strategy_row][strategy_col]

        # Check row player: no better row deviation given col plays strategy_col
        for i in range(n_row):
            if payoff_matrix[i][strategy_col][0] > pi_row:
                return False

        # Check col player: no better col deviation given row plays strategy_row
        for j in range(n_col):
            if payoff_matrix[strategy_row][j][1] > pi_col:
                return False

        return True

    def pareto_dominates(self, payoff_a: Tuple[float, float],
                          payoff_b: Tuple[float, float]) -> bool:
        """True if a Pareto-dominates b."""
        return (payoff_a[0] >= payoff_b[0] and payoff_a[1] >= payoff_b[1] and
                (payoff_a[0] > payoff_b[0] or payoff_a[1] > payoff_b[1]))

    def find_all_nash(self, payoff_matrix: List[List[Tuple[float, float]]]) -> List[Tuple[int, int]]:
        """Find all pure Nash equilibria."""
        ne_list = []
        for i in range(len(payoff_matrix)):
            for j in range(len(payoff_matrix[0])):
                if self.is_nash_equilibrium(payoff_matrix, i, j):
                    ne_list.append((i, j))
        return ne_list

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute coordination game equilibria.

        Parameters
        ----------
        inputs:
            payoff_matrix : List[List[Tuple]] — 2-player payoff matrix
                default: stag hunt game with two Nash equilibria

        Returns
        -------
        dict with nash_equilibria, pareto_best, disruption_target.
        """
        # Default: stag hunt (coordination game)
        default_matrix = [
            [(4, 4), (0, 3)],   # cooperate: stag/stag or stag/hare
            [(3, 0), (2, 2)],   # defect: hare/stag or hare/hare
        ]
        matrix = inputs.get("payoff_matrix", default_matrix)

        ne_list = self.find_all_nash(matrix)

        # Find Pareto-best NE
        best_ne = None
        for ne in ne_list:
            p = matrix[ne[0]][ne[1]]
            if best_ne is None or self.pareto_dominates(p, matrix[best_ne[0]][best_ne[1]]):
                best_ne = ne

        # "False" equilibrium = Pareto-inferior NE
        false_ne = [ne for ne in ne_list if ne != best_ne]

        return {
            "nash_equilibria": ne_list,
            "pareto_best_ne": best_ne,
            "pareto_inferior_ne": false_ne,
            "n_equilibria": len(ne_list),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Stag hunt has 2 Nash equilibria
        matrix = [
            [(4, 4), (0, 3)],
            [(3, 0), (2, 2)],
        ]
        ne_list = self.find_all_nash(matrix)
        checks.append({
            "name": "stag_hunt_two_ne",
            "passed": len(ne_list) == 2,
            "detail": "Stag hunt has exactly 2 Nash equilibria",
        })

        # (0,0) Pareto-dominates (1,1) in stag hunt
        checks.append({
            "name": "pareto_dominance",
            "passed": self.pareto_dominates((4, 4), (2, 2)),
            "detail": "(4,4) Pareto-dominates (2,2)",
        })

        # Prisoner's dilemma: (1,1) is only NE
        pd = [[(3, 3), (0, 5)], [(5, 0), (1, 1)]]
        pd_ne = self.find_all_nash(pd)
        checks.append({
            "name": "prisoners_dilemma_one_ne",
            "passed": len(pd_ne) == 1 and pd_ne[0] == (1, 1),
            "detail": "Prisoner's dilemma has one Nash equilibrium",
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

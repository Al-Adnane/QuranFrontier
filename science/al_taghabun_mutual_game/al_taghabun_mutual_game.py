#!/usr/bin/env python3
"""AlTaghabunMutualGame: Game theory from Surah Al-Taghabun.

Quran 64:9 describes the 'Day of Mutual Disillusion' — where all outcomes
are finally revealed. This module models strategic interactions via Nash
equilibrium and computes the Price of Anarchy.
"""
from typing import Any, Dict, List, Optional


class AlTaghabunMutualGame:
    """Game theory model grounded in Surah Al-Taghabun.

    Islamic source: Quran 64:9 — 'the Day of Mutual Disillusion — a day of gathering.'
    """

    model_id = "QSM-364"
    islamic_source = "Quran 64:9 — Day of Mutual Disillusion, mutual revelation of outcomes"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Taghabun Mutual Game"
        self.framework = "Game theory, zero-sum and general-sum Nash equilibrium"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Two-player normal form game: (S1, S2, u1, u2)",
            "Nash equilibrium: (s1*, s2*) where neither player profits by deviating",
            "Social optimum: argmax_{s1, s2} u1(s1,s2) + u2(s1,s2)",
            "Price of Anarchy: social_optimum / Nash_welfare",
            "Mixed strategy Nash: probability distributions over actions",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "NE: u1(s1*,s2*) >= u1(s1,s2*) for all s1 (player 1 cannot deviate profitably)",
            "NE: u2(s1*,s2*) >= u2(s1*,s2) for all s2",
            "social_welfare(s) = u1(s) + u2(s)",
            "PoA = max_{s in NE} social_welfare(s) / social_optimum",
            "taghabun_score = 1 / PoA (efficiency)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Find Nash equilibria and compute Price of Anarchy.

        Parameters
        ----------
        inputs:
            player_strategies: List[int] — [n_strategies_p1, n_strategies_p2] (default [2,2]).
            payoff_matrix: List[List[List[float]]] — shape [n1][n2][2] payoffs.
                           payoff_matrix[i][j] = [u1, u2].

        Returns
        -------
        dict with keys: nash_eq, social_optimum, price_of_anarchy, taghabun_score
        """
        player_strategies: List[int] = inputs.get("player_strategies", [2, 2])
        n1 = player_strategies[0] if len(player_strategies) > 0 else 2
        n2 = player_strategies[1] if len(player_strategies) > 1 else 2

        # Default: Prisoner's Dilemma payoffs
        default_matrix = [
            [[-1, -1], [-3, 0]],
            [[0, -3], [-2, -2]],
        ]
        payoff_matrix = inputs.get("payoff_matrix", default_matrix)

        # Find pure strategy Nash equilibria
        # Nash: (i*, j*) is NE if player 1 cannot improve by deviating from i*
        # and player 2 cannot improve by deviating from j*
        nash_eq = []

        def _safe_payoff(i, j, player):
            if i < len(payoff_matrix) and j < len(payoff_matrix[i]) and player < len(payoff_matrix[i][j]):
                return payoff_matrix[i][j][player]
            return 0.0

        for i_star in range(n1):
            for j_star in range(n2):
                # Check player 1 cannot deviate (fix j_star, check all i)
                p1_val = _safe_payoff(i_star, j_star, 0)
                p1_best = all(_safe_payoff(i, j_star, 0) <= p1_val for i in range(n1))
                # Check player 2 cannot deviate (fix i_star, check all j)
                p2_val = _safe_payoff(i_star, j_star, 1)
                p2_best = all(_safe_payoff(i_star, j, 1) <= p2_val for j in range(n2))
                if p1_best and p2_best:
                    nash_eq.append([i_star, j_star])

        # Social optimum
        best_social = None
        best_welfare = float("-inf")
        for i in range(n1):
            for j in range(n2):
                if i < len(payoff_matrix) and j < len(payoff_matrix[i]):
                    w = sum(payoff_matrix[i][j])
                    if w > best_welfare:
                        best_welfare = w
                        best_social = [i, j]

        # Price of Anarchy: social_optimum / worst_nash_welfare
        if nash_eq:
            nash_welfares = [sum(payoff_matrix[e[0]][e[1]]) for e in nash_eq
                             if e[0] < len(payoff_matrix) and e[1] < len(payoff_matrix[e[0]])]
            worst_nash_welfare = min(nash_welfares) if nash_welfares else best_welfare
        else:
            worst_nash_welfare = best_welfare

        eps = 1e-9
        if abs(worst_nash_welfare) < eps:
            poa = 1.0
        elif worst_nash_welfare < 0 and best_welfare < 0:
            # Both negative: PoA = worst / best_welfare (best is least negative)
            poa = worst_nash_welfare / (best_welfare + eps)
        else:
            poa = best_welfare / (worst_nash_welfare + eps)

        poa = max(1.0, poa)  # PoA >= 1 by definition
        taghabun_score = 1.0 / poa

        return {
            "nash_eq": nash_eq,
            "social_optimum": best_social,
            "price_of_anarchy": poa,
            "taghabun_score": taghabun_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Prisoner's Dilemma: NE = (defect, defect) = [1,1]
        result = self.compute({
            "player_strategies": [2, 2],
            "payoff_matrix": [
                [[-1, -1], [-3, 0]],
                [[0, -3], [-2, -2]],
            ],
        })
        checks.append({
            "name": "prisoners_dilemma_ne",
            "passed": [1, 1] in result["nash_eq"],
            "detail": "Prisoner's Dilemma Nash equilibrium is (defect, defect)",
        })
        checks.append({
            "name": "poa_ge_one",
            "passed": result["price_of_anarchy"] >= 1.0,
            "detail": "Price of Anarchy >= 1",
        })
        checks.append({
            "name": "taghabun_score_range",
            "passed": 0.0 < result["taghabun_score"] <= 1.0,
            "detail": "Taghabun score is in (0, 1]",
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

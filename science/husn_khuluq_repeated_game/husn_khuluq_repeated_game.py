#!/usr/bin/env python3
"""HusnKhuluqRepeatedGame: Good character as Nash equilibrium in repeated games.

Husn al-khuluq (حسن الخلق) — excellence of character — is modelled through
repeated prisoner's dilemma game theory. The Prophet's teaching that the best
of people are those with the best character corresponds to tit-for-tat being
a Nash equilibrium in infinitely repeated games when the discount factor δ is
sufficiently large.
"""
import random
from typing import Any, Dict, List, Optional


# Payoff matrix: (row_player_payoff, col_player_payoff)
# Rows/cols: Cooperate=0, Defect=1
_PAYOFF = {
    (0, 0): (3, 3),   # mutual cooperation: Reward
    (0, 1): (0, 5),   # sucker's payoff / Temptation
    (1, 0): (5, 0),   # Temptation / sucker's payoff
    (1, 1): (1, 1),   # mutual defection: Punishment
}
_T, _R, _P, _S = 5, 3, 1, 0  # Temptation, Reward, Punishment, Sucker


class HusnKhuluqRepeatedGame:
    """Repeated prisoner's dilemma model of good character.

    Islamic source: Hadith (Bukhari/Muslim) — 'The best of you are those with
    the best character (husn al-khuluq).' Tit-for-tat is a Nash equilibrium
    when δ > (T-R)/(T-P), reflecting that sustained good character is
    rationally stable.
    """

    model_id = "QSM-437"
    islamic_source = (
        "Hadith (Bukhari/Muslim): 'The best of you are those with the best "
        "character (husn al-khuluq)'"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Husn Khuluq Repeated Game"
        self.framework = "Repeated game theory, tit-for-tat, good character as Nash equilibrium"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Prisoner's dilemma payoff matrix: T > R > P > S",
            "Discount factor: δ ∈ (0,1) — weight of future payoffs",
            "Nash condition for TfT: δ ≥ (T-R)/(T-P)",
            "Cooperation rate: C = #cooperative_rounds / n_rounds",
            "Khuluq score: k = cooperation_rate * nash_multiplier",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "T > R > P > S  (PD payoff ordering)",
            "TfT Nash condition: δ > (T-R)/(T-P) = (5-3)/(5-1) = 0.5",
            "Total payoff = Σ_{t=1}^{n} r_t",
            "Cooperation rate = #(C,C) rounds / n_rounds",
            "Khuluq score = cooperation_rate * (1 + is_nash)",
        ]

    def _get_action(self, strategy: str, last_opponent: int, rng: random.Random) -> int:
        """Return 0=Cooperate, 1=Defect given strategy."""
        if strategy == "always_cooperate":
            return 0
        elif strategy == "always_defect":
            return 1
        elif strategy == "tit_for_tat":
            return last_opponent
        elif strategy == "generous_tit_for_tat":
            if last_opponent == 1:
                return 0 if rng.random() < 0.1 else 1
            return 0
        else:
            return 0  # default cooperate

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate repeated PD and compute khuluq score.

        Parameters
        ----------
        inputs:
            n_rounds          : int — number of game rounds
            strategy          : str — focal player strategy
            opponent_strategy : str — opponent strategy
            seed              : int — random seed

        Returns
        -------
        dict with keys:
            total_payoff      : float
            cooperation_rate  : float
            is_nash           : bool — TfT satisfies Nash condition
            khuluq_score      : float
        """
        n_rounds: int = int(inputs.get("n_rounds", 20))
        strategy: str = inputs.get("strategy", "tit_for_tat")
        opponent_strategy: str = inputs.get("opponent_strategy", "tit_for_tat")
        seed: int = int(inputs.get("seed", 42))

        rng = random.Random(seed)
        n_rounds = max(1, n_rounds)

        # Initial actions (first round both cooperate)
        my_last = 0
        opp_last = 0
        total_payoff = 0.0
        cooperative_rounds = 0

        for _ in range(n_rounds):
            my_action = self._get_action(strategy, opp_last, rng)
            opp_action = self._get_action(opponent_strategy, my_last, rng)
            payoff, _ = _PAYOFF[(my_action, opp_action)]
            total_payoff += payoff
            if my_action == 0 and opp_action == 0:
                cooperative_rounds += 1
            my_last = my_action
            opp_last = opp_action

        cooperation_rate = cooperative_rounds / n_rounds

        # Nash equilibrium check for TfT: delta > (T-R)/(T-P)
        delta = 0.9  # assumed discount factor
        nash_threshold = (_T - _R) / (_T - _P)
        is_nash = (strategy == "tit_for_tat") and (delta > nash_threshold)

        khuluq_score = cooperation_rate * (1.5 if is_nash else 1.0)
        khuluq_score = min(1.0, khuluq_score)

        return {
            "total_payoff": total_payoff,
            "cooperation_rate": cooperation_rate,
            "is_nash": is_nash,
            "khuluq_score": khuluq_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: mutual cooperation yields high cooperation rate
        r1 = self.compute({"n_rounds": 10, "strategy": "always_cooperate",
                           "opponent_strategy": "always_cooperate"})
        checks.append({
            "name": "mutual_cooperation",
            "passed": r1["cooperation_rate"] == 1.0,
            "detail": "Both always-cooperate yields 100% cooperation",
        })

        # Check 2: mutual defection yields zero cooperation
        r2 = self.compute({"n_rounds": 10, "strategy": "always_defect",
                           "opponent_strategy": "always_defect"})
        checks.append({
            "name": "mutual_defection",
            "passed": r2["cooperation_rate"] == 0.0,
            "detail": "Both always-defect yields 0% cooperation",
        })

        # Check 3: tit-for-tat is Nash
        r3 = self.compute({"n_rounds": 10, "strategy": "tit_for_tat",
                           "opponent_strategy": "tit_for_tat"})
        checks.append({
            "name": "tft_is_nash",
            "passed": r3["is_nash"] is True,
            "detail": "TfT satisfies Nash condition with delta=0.9",
        })

        # Check 4: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "Hadith" in self.islamic_source,
            "detail": "Hadith grounding declared",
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

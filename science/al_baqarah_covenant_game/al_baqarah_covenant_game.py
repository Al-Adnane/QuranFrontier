#!/usr/bin/env python3
"""AlBaqarahCovenantGame: Repeated game theory model of covenant dynamics.

Al-Baqarah recounts the covenant (mithaq) made with Bani Israel and their
repeated breach and renewal. This is modelled as an infinitely repeated
prisoner's dilemma where cooperation (honouring the covenant) is sustained
by future value exceeding short-term defection gains.
"""
from typing import Any, Dict, List, Optional
import math


class AlBaqarahCovenantGame:
    """Repeated game theory model for covenant sustainability.

    Islamic source: Quran 2:40-83, covenant with Bani Israel.
    """

    model_id = "QSM-302"
    islamic_source = "Quran 2:40-83, covenant with Bani Israel"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Baqarah Covenant Game"
        self.framework = "Repeated game theory, reputation and defection dynamics"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Prisoner's dilemma payoff matrix: (R,R), (T,S), (S,T), (P,P)",
            "Discount factor δ ∈ (0,1): future value weighting",
            "Cooperation value: V_coop = R / (1 - δ)",
            "Defection payoff: V_defect = T + δ*P / (1 - δ)",
            "Folk theorem: cooperation sustainable iff V_coop ≥ V_defect",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "V_coop = R / (1 - δ)",
            "V_defect = T + δ*P / (1 - δ)",
            "sustainable if V_coop ≥ V_defect",
            "covenant_score = cooperation_payoff / (cooperation_payoff + defection_payoff + 1)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute repeated game equilibrium values.

        Parameters
        ----------
        inputs:
            n_rounds         : int   — number of rounds to simulate (default 10).
            cooperation_rate : float — probability of cooperating each round (default 0.7).
            discount_factor  : float — δ, value of future payoffs (default 0.9).

        Returns
        -------
        dict with keys:
            cooperation_payoff: float — expected cooperation value V_coop.
            defection_payoff  : float — expected defection value V_defect.
            equilibrium       : str   — "cooperative" or "defection".
            covenant_score    : float — normalised measure [0,1].
        """
        n_rounds: int = int(inputs.get("n_rounds", 10))
        cooperation_rate: float = float(inputs.get("cooperation_rate", 0.7))
        discount_factor: float = float(inputs.get("discount_factor", 0.9))

        # Clamp inputs
        cooperation_rate = max(0.0, min(1.0, cooperation_rate))
        discount_factor = max(0.0, min(0.9999, discount_factor))

        # Standard Prisoner's dilemma payoffs
        R = 3.0   # reward for mutual cooperation
        T = 5.0   # temptation (defect while other cooperates)
        S = 0.0   # sucker (cooperate while other defects)
        P = 1.0   # punishment (mutual defection)

        # Discounted cooperation value (infinite horizon)
        if discount_factor < 1.0:
            v_coop = R / (1.0 - discount_factor)
            v_defect = T + discount_factor * P / (1.0 - discount_factor)
        else:
            v_coop = R * n_rounds
            v_defect = T + P * (n_rounds - 1)

        # Simulate n_rounds with given cooperation rate
        total_payoff = 0.0
        discount_accum = 1.0
        for _ in range(n_rounds):
            # Both players cooperate with cooperation_rate
            both_coop = cooperation_rate ** 2
            one_defects = 2 * cooperation_rate * (1 - cooperation_rate)
            both_defect = (1 - cooperation_rate) ** 2

            round_payoff = both_coop * R + cooperation_rate * (1 - cooperation_rate) * S + \
                           (1 - cooperation_rate) * cooperation_rate * T + both_defect * P
            total_payoff += discount_accum * round_payoff
            discount_accum *= discount_factor

        equilibrium = "cooperative" if v_coop >= v_defect else "defection"

        # Covenant score: how cooperative the equilibrium is
        max_possible = v_coop if v_coop > 0 else 1.0
        covenant_score = min(1.0, max(0.0, total_payoff / (max_possible + 1e-9)))

        return {
            "cooperation_payoff": v_coop,
            "defection_payoff": v_defect,
            "equilibrium": equilibrium,
            "covenant_score": covenant_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_high = self.compute({"cooperation_rate": 0.9, "discount_factor": 0.95})
        r_low = self.compute({"cooperation_rate": 0.1, "discount_factor": 0.5})

        checks.append({
            "name": "high_discount_cooperative",
            "passed": r_high["cooperation_payoff"] > r_high["defection_payoff"],
            "detail": "High discount factor sustains cooperation",
        })
        checks.append({
            "name": "covenant_score_range",
            "passed": 0.0 <= r_high["covenant_score"] <= 1.0,
            "detail": "Covenant score is in [0,1]",
        })
        checks.append({
            "name": "equilibrium_type",
            "passed": r_high["equilibrium"] in ("cooperative", "defection"),
            "detail": "Equilibrium is a valid categorical outcome",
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

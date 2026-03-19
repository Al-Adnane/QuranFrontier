#!/usr/bin/env python3
"""AlFattahResolutionOperator: Al-Fattah as Nash bargaining dispute resolution.

Al-Fattah (الفتاح) — The Opener/Judge — appears in Saba:26 and Al-A'raf:89.
Fattah means to open (resolve) what is closed (disputed). This model formalises
Al-Fattah as the Nash bargaining solution: the unique outcome that maximises the
product (u1-d1)*(u2-d2) subject to disagreement points d. The solution splits
the surplus equally: u1* = u2* = (u1_max + u2_max)/2 in symmetric cases.
"""
from typing import Any, Dict, List, Optional
import math


class AlFattahResolutionOperator:
    """Nash bargaining resolution model of Al-Fattah (The Opener/Judge).

    Islamic source: Quran Saba:26; Al-A'raf:89
    ('Al-Fattah Al-'Alim'; 'iftah baynana wa bayna qawmina bi al-haqq').
    """

    model_id = "QSM-587"
    islamic_source = "Quran Saba:26; Al-A'raf:89 ('Al-Fattah Al-Alim')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Fattah Resolution Operator"
        self.framework = "Nash bargaining, dispute resolution, cooperative game theory"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Nash product: N(u1,u2) = (u1 - d1) * (u2 - d2)",
            "Nash solution: max N(u1,u2) subject to u1+u2 <= S",
            "Disagreement point: d = (d1, d2)",
            "Equal split: u1* = u2* = (S - d1 - d2)/2 + d_i (symmetric)",
            "Pareto efficiency: u1 + u2 = S at optimum",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "(u1* - d1)*(u2* - d2) maximized",
            "u1* = (S + d1 - d2)/2, u2* = (S + d2 - d1)/2  (linear utility)",
            "Nash product at solution: ((S-d1-d2)/2)^2",
            "Disagreement cost: loss if no agreement reached",
            "Fattah opens: Nash solution is unique and fair",
        ]

    def _nash_solution(self, surplus: float, d1: float, d2: float) -> Dict[str, float]:
        """Compute Nash bargaining solution for linear utility on [d1+d2, surplus]."""
        # Feasible surplus above disagreement
        net = surplus - d1 - d2
        if net <= 0:
            # No surplus: disagree
            return {"u1": d1, "u2": d2, "nash_product": 0.0}

        # Equal split of surplus
        half = net / 2.0
        u1 = d1 + half
        u2 = d2 + half
        nash_product = (u1 - d1) * (u2 - d2)
        return {"u1": u1, "u2": u2, "nash_product": nash_product}

    def _nash_product(self, u1: float, u2: float, d1: float, d2: float) -> float:
        """Compute Nash product for arbitrary allocation."""
        return max(0.0, (u1 - d1)) * max(0.0, (u2 - d2))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Nash bargaining resolution.

        Parameters
        ----------
        inputs:
            surplus     : float — total value to be divided (default 10.0).
            d1          : float — party 1 disagreement payoff (default 1.0).
            d2          : float — party 2 disagreement payoff (default 1.0).

        Returns
        -------
        dict with keys:
            u1_star         : Nash solution payoff for party 1.
            u2_star         : Nash solution payoff for party 2.
            nash_product    : (u1*-d1)*(u2*-d2).
            is_pareto       : True (u1+u2 = surplus).
            equal_split     : True if u1* == u2* (symmetric case).
        """
        surplus: float = float(inputs.get("surplus", 10.0))
        d1: float = float(inputs.get("d1", 1.0))
        d2: float = float(inputs.get("d2", 1.0))

        sol = self._nash_solution(surplus, d1, d2)
        u1, u2 = sol["u1"], sol["u2"]

        is_pareto = abs(u1 + u2 - surplus) < 1e-9
        equal_split = abs(u1 - u2) < 1e-9

        return {
            "u1_star": u1,
            "u2_star": u2,
            "nash_product": sol["nash_product"],
            "is_pareto": is_pareto,
            "equal_split": equal_split,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"surplus": 10.0, "d1": 1.0, "d2": 1.0})
        checks.append({
            "name": "equal_split_symmetric",
            "passed": r["equal_split"] is True,
            "detail": "Symmetric case yields equal split",
        })
        checks.append({
            "name": "pareto_efficient",
            "passed": r["is_pareto"] is True,
            "detail": "Nash solution is Pareto efficient",
        })
        checks.append({
            "name": "nash_product_positive",
            "passed": r["nash_product"] > 0,
            "detail": "Nash product is positive at solution",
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

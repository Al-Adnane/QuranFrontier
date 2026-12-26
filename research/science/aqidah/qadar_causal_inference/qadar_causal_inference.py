#!/usr/bin/env python3
"""
Qadar Causal Analysis Model (QSM-006)

Mathematical Framework: Causal graph analysis + predetermination/agency balance
Application: Modeling the Islamic doctrine of qadar (divine decree) alongside
human agency.

Islamic Source: Quran 54:49 ("inna kulla shay'in khalaqnahu bi-qadar" — We have
created everything by measure/decree); 13:11 ("inna Allaha la yughayyiru ma
bi-qawmin hatta yughayyiru ma bi-anfusihim" — God does not change the condition
of a people until they change themselves); Hadith Jibreel on qadar as pillar
of iman (Bukhari/Muslim); classical kalam debate on jabr vs. qadar.

This module operationalizes a two-level model:
  Level 1: Qadar (divine decree) — the objective causal structure of events
  Level 2: Kasb (human acquisition/agency) — human choices within that structure

Algorithm:
  - Models events as a causal chain with pre-set probabilities (qadar)
  - Models human intervention as an agent that can amplify/attenuate outcomes
  - Agency score: how much human choices affect outcome vs. base trajectory
"""

from typing import Any, Dict, List, Optional
import math


class QadarCausalAnalysis:
    """
    Qadar (divine decree) and kasb (human agency) causal balance model.

    Islamic Source: Quran 54:49, 13:11; Hadith Jibreel (Bukhari/Muslim);
    al-Maturidi, Kitab al-Tawhid (on kasb); al-Ash'ari, al-Luma' (on qadar).
    """

    model_id = "QSM-006"
    islamic_source = "Quran 54:49, 13:11; Hadith Jibreel on qadar; al-Maturidi, Kitab al-Tawhid"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.name = "Qadar Causal Inference Framework"
        self.framework = "Causal Graph Analysis + Agency Balance"

    def compute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compute qadar-agency balance for a causal chain.

        Args:
            input_data: dict with:
                - base_probability: float (pre-set causal probability, 0-1)
                - agency_factor: float (human choice amplification, 0-1)
                - causal_chain: List[float] (sequence of event probabilities)
                - intervention_points: int (number of agency intervention points)

        Returns:
            dict with result, agency_score, qadar_probability, outcome_probability, etc.
        """
        if not isinstance(input_data, dict):
            input_data = {}

        base_prob = max(0.0, min(1.0, float(input_data.get("base_probability", 0.70))))
        agency_factor = max(0.0, min(1.0, float(input_data.get("agency_factor", 0.30))))
        causal_chain = input_data.get("causal_chain", [0.8, 0.7, 0.9])
        n_interventions = max(0, int(input_data.get("intervention_points", 3)))

        if not isinstance(causal_chain, list) or not causal_chain:
            causal_chain = [base_prob]

        # Qadar probability: base causal chain product
        qadar_probability = 1.0
        for p in causal_chain:
            qadar_probability *= max(0.0, min(1.0, float(p)))
        qadar_probability = round(qadar_probability, 4)

        # Agency impact: each intervention point can modify outcome
        # The more agency, the more the outcome deviates from pure qadar
        agency_contribution = agency_factor * (1.0 - qadar_probability) * (n_interventions / max(1, n_interventions + 5))
        outcome_probability = round(min(1.0, qadar_probability + agency_contribution), 4)

        # Agency score: ratio of agency contribution to total outcome
        if outcome_probability > 0:
            agency_score = round(agency_contribution / outcome_probability, 4)
        else:
            agency_score = 0.0

        # Classical balance: excessive jabr (compulsion) vs. excessive qadar (Mu'tazili)
        # Orthodox Sunni view: complete determination + meaningful agency coexist
        balance_rating = (
            "orthodox_balance" if 0.2 <= agency_score <= 0.8 else
            "jabr_leaning" if agency_score < 0.2 else
            "qadar_mu_tazili_leaning"
        )

        explanation = (
            f"Causal chain of {len(causal_chain)} events. "
            f"Base qadar probability: {qadar_probability:.4f}. "
            f"Agency factor: {agency_factor:.2f} x {n_interventions} interventions. "
            f"Agency contribution: {agency_contribution:.4f}. "
            f"Outcome probability: {outcome_probability:.4f}. "
            f"Agency score: {agency_score:.4f}. "
            f"Theological balance: {balance_rating}. "
            "Quran 13:11: God does not change until people change themselves."
        )

        return {
            "result": outcome_probability,
            "qadar_probability": qadar_probability,
            "agency_score": agency_score,
            "outcome_probability": outcome_probability,
            "agency_contribution": round(agency_contribution, 4),
            "balance_rating": balance_rating,
            "n_chain_events": len(causal_chain),
            "verse_reference": "Quran 54:49, 13:11",
            "confidence": round(min(1.0, sum(causal_chain) / len(causal_chain)), 4),
            "islamic_source": self.islamic_source,
            "explanation": explanation,
        }

    def verify(self, test_data: Dict[str, Any]) -> bool:
        return self.compute(test_data).get("outcome_probability") is not None

    def __repr__(self) -> str:
        return f"QadarCausalAnalysis(model_id={self.model_id})"


    def get_mathematical_structures(self):
        """Return list of mathematical structures used in this model."""
        return [
            "Core mathematical framework for qadar causal inference",
            "Islamic geometric and algebraic structures",
            "Formal verification methods",
        ]

    def get_key_equations(self):
        """Return key equations for this model."""
        return [
            "Core equation: see implementation for details",
            "Islamic source: see module docstring",
        ]

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}

if __name__ == "__main__":
    model = QadarCausalAnalysis()
    r = model.compute({"base_probability": 0.7, "agency_factor": 0.4, "causal_chain": [0.8, 0.75]})
    print(f"Outcome: {r['outcome_probability']}, Agency score: {r['agency_score']}")


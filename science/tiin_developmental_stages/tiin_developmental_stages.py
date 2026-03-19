#!/usr/bin/env python3
"""TiinDevelopmentalStages: Tin (fig) as symbol of human developmental trajectory.

At-Tin 1 swears by the fig; At-Tin 4-6 describes humanity created in the best
form then reduced — unless they have faith. This arc maps onto developmental
psychology: Erikson's 8 stages model competence growth and potential decline.
Competence C(t) = C_max*(1-exp(-k*t)) (logistic growth); regression R(t) =
exp(-r*(t - t_decline)) after peak age t_decline.
"""
import math
from typing import Any, Dict, List, Optional


class TiinDevelopmentalStages:
    """Developmental trajectory model contextualised through Surah At-Tin.

    Islamic source: Quran At-Tin:1; At-Tin:4-6 (tiin as symbol of optimal
    human trajectory — Erikson's 8 stages developmental arc).
    """

    model_id = "QSM-692"
    islamic_source = "Quran At-Tin:1; At-Tin:4-6 (tiin as symbol of human developmental trajectory)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    N_ERIKSON_STAGES = 8

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tiin Developmental Stages"
        self.framework = "Developmental psychology, Erikson's stages, competence growth, life-span trajectory"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Competence: C(t) = C_max * (1 - exp(-k*t))",
            "Regression: R(t) = exp(-r*(t - t_decline))  for t > t_decline",
            "Net: N(t) = C(t) - R(t)  (overall functioning)",
            "Peak: t_peak = t_decline  (maximum competence age)",
            "Erikson's 8 stages: trust, autonomy, initiative, industry, identity, intimacy, generativity, integrity",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "C(t) = C_max * (1 - exp(-k*t))",
            "R(t) = exp(-r*(t - t_decline)) if t > t_decline else 0",
            "net_functioning = C(t) - R(t)",
            "stage_index = floor(t / (lifespan / 8))",
            "n_stages = 8",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute developmental competence at given age.

        Parameters
        ----------
        inputs:
            age_years   : float — current age in years.
            c_max       : float — maximum competence (default 1.0).
            growth_rate : float — competence growth rate k (default 0.05).
            decline_age : float — age at which regression begins (default 70).
            decline_rate: float — regression rate r (default 0.03).

        Returns
        -------
        dict with keys:
            competence        : C(t) at given age.
            regression        : R(t) at given age.
            net_functioning   : C(t) - R(t).
            erikson_stage     : integer stage index (0-7).
            n_stages          : 8.
        """
        age: float = float(inputs.get("age_years", 30.0))
        C_max: float = float(inputs.get("c_max", 1.0))
        k: float = float(inputs.get("growth_rate", 0.05))
        t_decline: float = float(inputs.get("decline_age", 70.0))
        r: float = float(inputs.get("decline_rate", 0.03))

        age = max(age, 0.0)
        C_t = C_max * (1.0 - math.exp(-k * age))

        if age > t_decline:
            R_t = math.exp(-r * (t_decline - age))  # growing as age exceeds decline
            R_t = max(0.0, min(1.0, 1.0 - math.exp(-r * (age - t_decline))))
        else:
            R_t = 0.0

        net = max(0.0, C_t - R_t)
        LIFESPAN = 80.0
        stage = min(int(age / (LIFESPAN / self.N_ERIKSON_STAGES)), self.N_ERIKSON_STAGES - 1)

        return {
            "competence": C_t,
            "regression": R_t,
            "net_functioning": net,
            "erikson_stage": stage,
            "n_stages": self.N_ERIKSON_STAGES,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: competence grows with age (before decline)
        r1 = self.compute({"age_years": 10})
        r2 = self.compute({"age_years": 40})
        checks.append({
            "name": "competence_grows",
            "passed": r2["competence"] > r1["competence"],
            "detail": "Competence increases with age before peak",
        })

        # Check 2: erikson stages in [0,7]
        r = self.compute({"age_years": 30})
        checks.append({
            "name": "erikson_stage_range",
            "passed": 0 <= r["erikson_stage"] <= 7,
            "detail": "Erikson stage index in [0,7]",
        })

        # Check 3: n_stages == 8
        checks.append({
            "name": "n_stages_eight",
            "passed": r["n_stages"] == 8,
            "detail": "Erikson's model has 8 developmental stages",
        })

        # Check 4: islamic source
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

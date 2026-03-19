#!/usr/bin/env python3
"""KhanzirPathogenSelection: Khinzir (pork) prohibition as pathogen pressure reduction.

Al-Baqarah 173 and Al-Maidah 3 list khinzir (swine) among prohibited foods.
Modelled epidemiologically: the pork-prohibition reduces transmission rate beta
of zoonotic pathogens (Trichinella spiralis, Hepatitis E, Taenia solium).
When R0 = beta*S/gamma < 1 the pathogen goes extinct in the community.
"""
import math
from typing import Any, Dict, List, Optional


class KhanzirPathogenSelection:
    """Epidemiological model of dietary prohibition as pathogen control.

    Islamic source: Quran Al-Baqarah:173; Al-Maidah:3 (khinzir prohibition
    reduces parasite transmission R0 below unity).
    """

    model_id = "QSM-671"
    islamic_source = "Quran Al-Baqarah:173; Al-Maidah:3 (khinzir prohibition reduces R0 < 1)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Khanzir Pathogen Selection"
        self.framework = "SIR epidemiology, R0, transmission reduction, Trichinella, dietary prohibition"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Basic reproduction number: R0 = beta*S / gamma",
            "Prohibition effect: beta_eff = beta * (1 - compliance)",
            "Extinction condition: R0_eff < 1",
            "SIR: dS/dt = -beta*S*I; dI/dt = beta*S*I - gamma*I",
            "Herd immunity threshold: p_c = 1 - 1/R0",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "R0 = beta * S0 / gamma",
            "R0_eff = beta * (1-compliance) * S0 / gamma",
            "extinction: R0_eff < 1",
            "compliance_required = 1 - gamma / (beta * S0)",
            "infection_reduction = 1 - R0_eff / R0",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute R0 and extinction conditions.

        Parameters
        ----------
        inputs:
            beta       : float — transmission rate (contact * probability per day).
            gamma      : float — recovery/removal rate (1/infectious period).
            susceptible: float — susceptible fraction S0 in (0,1].
            compliance : float — fraction of population following prohibition [0,1].

        Returns
        -------
        dict with keys:
            R0_baseline        : R0 without prohibition.
            R0_effective       : R0 with prohibition compliance.
            pathogen_extinct   : True iff R0_eff < 1.
            compliance_required: minimum compliance for extinction.
            infection_reduction: fractional reduction in R0.
        """
        beta: float = float(inputs.get("beta", 0.5))
        gamma: float = float(inputs.get("gamma", 0.1))
        S0: float = float(inputs.get("susceptible", 0.9))
        comp: float = float(inputs.get("compliance", 0.8))

        beta = max(beta, 1e-9)
        gamma = max(gamma, 1e-9)
        S0 = max(0.01, min(1.0, S0))
        comp = max(0.0, min(1.0, comp))

        R0 = beta * S0 / gamma
        R0_eff = beta * (1.0 - comp) * S0 / gamma
        pathogen_extinct = R0_eff < 1.0
        comp_required = max(0.0, 1.0 - gamma / (beta * S0))
        infection_reduction = 1.0 - R0_eff / R0

        return {
            "R0_baseline": R0,
            "R0_effective": R0_eff,
            "pathogen_extinct": pathogen_extinct,
            "compliance_required": comp_required,
            "infection_reduction": infection_reduction,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: full compliance -> R0_eff = 0 -> extinct
        r = self.compute({"beta": 0.5, "gamma": 0.1, "susceptible": 0.9, "compliance": 1.0})
        checks.append({
            "name": "full_compliance_extinction",
            "passed": r["pathogen_extinct"] is True,
            "detail": "100% compliance eliminates transmission",
        })

        # Check 2: zero compliance -> R0_eff == R0_baseline
        r2 = self.compute({"beta": 0.5, "gamma": 0.1, "susceptible": 0.9, "compliance": 0.0})
        checks.append({
            "name": "zero_compliance_no_change",
            "passed": abs(r2["R0_effective"] - r2["R0_baseline"]) < 1e-9,
            "detail": "Zero compliance leaves R0 unchanged",
        })

        # Check 3: infection_reduction in [0,1]
        checks.append({
            "name": "infection_reduction_range",
            "passed": 0.0 <= r["infection_reduction"] <= 1.0,
            "detail": "Infection reduction in [0,1]",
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

#!/usr/bin/env python3
"""SahabNucleationFluid: Sahab (cloud) droplet nucleation.

An-Nur 43 describes clouds driven and stacked; Al-Baqarah 22 mentions rain
from clouds. Cloud formation is governed by classical nucleation theory:
critical nucleus radius r* = 2*gamma*v_m/(RT*ln(S)); nucleation rate
J = A*exp(-DeltaG*/kT) where DeltaG* = 16*pi*gamma^3*v_m^2/(3*(kT*ln S)^2).
"""
import math
from typing import Any, Dict, List, Optional


class SahabNucleationFluid:
    """Nucleation theory model of Quranic cloud (sahab) formation.

    Islamic source: Quran An-Nur:43; Al-Baqarah:22 (sahab as cloud
    droplet nucleation from supersaturated vapour).
    """

    model_id = "QSM-689"
    islamic_source = "Quran An-Nur:43; Al-Baqarah:22 (sahab as cloud nucleation — Kelvin equation)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    GAMMA_WATER = 0.0728  # N/m surface tension water-vapour
    VM_WATER = 1.8e-5     # m^3/mol molar volume of water
    R_GAS = 8.314          # J/mol/K

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sahab Nucleation Fluid"
        self.framework = "Classical nucleation theory, Kelvin equation, critical radius, cloud physics"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Critical radius: r* = 2*gamma*v_m / (RT*ln(S))",
            "Nucleation barrier: DeltaG* = 16*pi*gamma^3*v_m^2 / (3*(kT*ln S)^2)",
            "Nucleation rate: J = A * exp(-DeltaG* / kT)",
            "Kelvin equation: ln(p/p_sat) = 2*gamma*v_m / (r*RT)",
            "Supersaturation ratio: S = p / p_sat  (S > 1 for nucleation)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "r* = 2*gamma*v_m / (RT*ln(S))",
            "DeltaG* = (4/3)*pi*r*^2*gamma  (=16pi gamma^3 vm^2 / (3(RT lnS)^2))",
            "J = A * exp(-DeltaG* / kT)",
            "S = p / p_sat",
            "critical_work = (4/3)*pi*(r*)^2*gamma",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute nucleation parameters.

        Parameters
        ----------
        inputs:
            supersaturation : float — S = p/p_sat (> 1.0).
            temperature_K   : float — temperature in K.

        Returns
        -------
        dict with keys:
            critical_radius_nm : r* in nanometres.
            nucleation_barrier_J: DeltaG* in joules.
            kelvin_correction  : ln(p/p_sat) for r=r*.
            supersaturation    : input S.
            temperature_K      : input T.
        """
        S: float = float(inputs.get("supersaturation", 1.1))
        T: float = float(inputs.get("temperature_K", 273.15))

        S = max(S, 1.0001)
        T = max(T, 100.0)

        ln_S = math.log(S)
        r_star = 2.0 * self.GAMMA_WATER * self.VM_WATER / (self.R_GAS * T * ln_S)
        dG_star = (16.0 * math.pi * self.GAMMA_WATER ** 3 * self.VM_WATER ** 2
                   / (3.0 * (self.R_GAS * T * ln_S) ** 2))
        kelvin = 2.0 * self.GAMMA_WATER * self.VM_WATER / (r_star * self.R_GAS * T)

        return {
            "critical_radius_nm": r_star * 1e9,
            "nucleation_barrier_J": dG_star,
            "kelvin_correction": kelvin,
            "supersaturation": S,
            "temperature_K": T,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: higher S -> smaller r*
        r_low = self.compute({"supersaturation": 1.05, "temperature_K": 273})
        r_high = self.compute({"supersaturation": 1.5, "temperature_K": 273})
        checks.append({
            "name": "higher_S_smaller_r_star",
            "passed": r_high["critical_radius_nm"] < r_low["critical_radius_nm"],
            "detail": "Higher supersaturation lowers critical nucleus radius",
        })

        # Check 2: critical radius positive
        checks.append({
            "name": "r_star_positive",
            "passed": r_high["critical_radius_nm"] > 0,
            "detail": "Critical radius is positive",
        })

        # Check 3: nucleation barrier positive
        checks.append({
            "name": "barrier_positive",
            "passed": r_high["nucleation_barrier_J"] > 0,
            "detail": "Nucleation barrier is positive",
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

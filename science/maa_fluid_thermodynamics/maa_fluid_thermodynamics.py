#!/usr/bin/env python3
"""MaaFluidThermodynamics: Maa (water) fluid thermodynamics.

Al-Anbiya 30 states 'wa ja'alna min al-ma'i kulla shay'in hayy' (We made
every living thing from water); Al-Furqan 54 says He created man from water.
Water has extraordinary thermodynamic properties: specific heat c_p=4186 J/kgK,
dynamic viscosity eta=1e-3 Pa.s at 20C, surface tension gamma=0.0728 N/m.
Reynolds number Re=rho*v*L/eta governs laminar vs turbulent flow.
"""
from typing import Any, Dict, List, Optional


class MaaFluidThermodynamics:
    """Fluid thermodynamics model of Quranic maa (water).

    Islamic source: Quran Al-Anbiya:30; Al-Furqan:54 (maa as universal
    life-giving fluid with extraordinary thermodynamic properties).
    """

    model_id = "QSM-687"
    islamic_source = "Quran Al-Anbiya:30; Al-Furqan:54 (maa as fluid thermodynamic basis of life)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    CP_J_KGK = 4186.0
    ETA_PA_S = 1e-3
    GAMMA_N_M = 0.0728
    RHO_KG_M3 = 998.0
    RE_TRANSITION = 2300.0

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Maa Fluid Thermodynamics"
        self.framework = "Fluid mechanics, thermodynamics, Reynolds number, viscosity, surface tension"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Specific heat: c_p = 4186 J/kgK (water at 20C)",
            "Reynolds number: Re = rho*v*L / eta",
            "Surface tension: gamma = 0.0728 N/m (water-air at 20C)",
            "Nusselt number: Nu = h*L/k  (convective heat transfer)",
            "Capillary length: lambda_c = sqrt(gamma/(rho*g))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Re = rho * v * L / eta",
            "laminar: Re < 2300; turbulent: Re > 4000",
            "Q_thermal = m * c_p * delta_T",
            "capillary_length = sqrt(gamma/(rho*g))",
            "Bond number = rho*g*L^2/gamma",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute water flow and thermal properties.

        Parameters
        ----------
        inputs:
            velocity_m_s  : float — flow velocity in m/s.
            length_m      : float — characteristic length in m.
            delta_T_K     : float — temperature change in K.
            mass_kg       : float — mass of water.

        Returns
        -------
        dict with keys:
            reynolds_number   : Re.
            is_turbulent      : True if Re > 2300.
            thermal_energy_J  : Q = m * c_p * delta_T.
            capillary_length_m: sqrt(gamma/(rho*g)).
            surface_tension   : gamma in N/m.
        """
        v: float = float(inputs.get("velocity_m_s", 1.0))
        L: float = float(inputs.get("length_m", 0.01))
        dT: float = float(inputs.get("delta_T_K", 10.0))
        m: float = float(inputs.get("mass_kg", 1.0))

        import math
        g = 9.81

        Re = self.RHO_KG_M3 * v * L / self.ETA_PA_S
        thermal_energy = m * self.CP_J_KGK * dT
        cap_length = math.sqrt(self.GAMMA_N_M / (self.RHO_KG_M3 * g))

        return {
            "reynolds_number": Re,
            "is_turbulent": Re > self.RE_TRANSITION,
            "thermal_energy_J": thermal_energy,
            "capillary_length_m": cap_length,
            "surface_tension": self.GAMMA_N_M,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: high velocity -> turbulent
        r = self.compute({"velocity_m_s": 10.0, "length_m": 0.1})
        checks.append({
            "name": "high_v_turbulent",
            "passed": r["is_turbulent"] is True,
            "detail": "High velocity flow is turbulent",
        })

        # Check 2: low velocity -> laminar
        r2 = self.compute({"velocity_m_s": 0.001, "length_m": 0.001})
        checks.append({
            "name": "low_v_laminar",
            "passed": r2["is_turbulent"] is False,
            "detail": "Low velocity flow is laminar",
        })

        # Check 3: thermal energy proportional to mass
        r3 = self.compute({"mass_kg": 1.0, "delta_T_K": 10.0})
        r4 = self.compute({"mass_kg": 2.0, "delta_T_K": 10.0})
        checks.append({
            "name": "thermal_energy_scales_mass",
            "passed": abs(r4["thermal_energy_J"] - 2 * r3["thermal_energy_J"]) < 1e-6,
            "detail": "Thermal energy doubles with doubled mass",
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

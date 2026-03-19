#!/usr/bin/env python3
"""MatarRainHydrology: Matar (rain) as the hydrological cycle.

Matar (مطر) — rain mentioned in Al-Baqarah:22 and Al-An'am:99. Modelled as
the hydrological cycle: evaporation flux, condensation efficiency, precipitation,
and surface runoff balance.
"""
from typing import Any, Dict, List, Optional
import math


class MatarRainHydrology:
    """Hydrological cycle model for rain formation and runoff.

    Islamic source: Al-Baqarah:22; Al-An'am:99.
    Framework: Evaporation, condensation, precipitation, runoff water balance.
    """

    model_id = "QSM-630"
    islamic_source = "Quran Al-Baqarah:22; Al-An'am:99"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Physical constants
    L_v = 2.501e6   # J/kg latent heat of vaporisation at 0 C
    rho_air = 1.225  # kg/m^3 density of air

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Matar Rain Hydrology"
        self.framework = "Hydrological cycle, evaporation flux, precipitation, runoff balance"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Evaporation: E = rho_air * C_E * V * (q_s - q_a)",
            "Precipitation: P = E * condensation_efficiency",
            "Water balance: Runoff Q = P - E_actual - Infiltration",
            "Saturation specific humidity: q_s ~ 0.622 * e_s / p",
            "Latent heat flux: LE = rho_air * L_v * E",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "E = rho_air * C_E * V * (q_s - q_a)  [kg/m^2/s]",
            "P = E * eta_condensation",
            "Q_runoff = P - E_actual - I_infiltration",
            "q_s(T) = 0.622 * 6.1078e2 * exp(17.27*T/(T+237.3)) / p_hPa",
            "LE = rho_air * L_v * E  [W/m^2]",
        ]

    def saturation_specific_humidity(self, T_C: float, p_hPa: float = 1013.25) -> float:
        """Approximate saturation specific humidity q_s (kg/kg)."""
        e_s = 6.1078 * math.exp(17.27 * T_C / (T_C + 237.3))  # hPa
        return 0.622 * e_s / p_hPa

    def evaporation_flux(self, wind_speed: float, T_surface_C: float,
                         q_air: float, C_E: float = 1.3e-3,
                         p_hPa: float = 1013.25) -> float:
        """Bulk aerodynamic evaporation E (kg/m^2/s)."""
        q_s = self.saturation_specific_humidity(T_surface_C, p_hPa)
        delta_q = max(q_s - q_air, 0.0)
        return self.rho_air * C_E * wind_speed * delta_q

    def latent_heat_flux(self, E: float) -> float:
        """Latent heat flux LE = rho_air * L_v * E (W/m^2) — note E is already
        in kg/m^2/s so LE = L_v * E."""
        return self.L_v * E

    def runoff(self, precipitation: float, evapotranspiration: float,
               infiltration: float) -> float:
        """Surface runoff Q = P - ET - I (mm/day, non-negative)."""
        return max(0.0, precipitation - evapotranspiration - infiltration)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute hydrological cycle components.

        Parameters
        ----------
        inputs:
            wind_speed_m_s       : float — wind speed (default 5.0)
            T_surface_C          : float — surface temperature (default 25.0)
            q_air_kg_per_kg      : float — air specific humidity (default 0.01)
            condensation_eff     : float — 0-1 efficiency (default 0.7)
            precipitation_mm_day : float — observed precipitation (default 5.0)
            infiltration_mm_day  : float — infiltration (default 1.5)

        Returns
        -------
        dict with evaporation_kg_m2_s, latent_heat_W_m2, precipitation_mm_day,
        runoff_mm_day, water_balance_mm_day.
        """
        V = float(inputs.get("wind_speed_m_s", 5.0))
        T_s = float(inputs.get("T_surface_C", 25.0))
        q_a = float(inputs.get("q_air_kg_per_kg", 0.01))
        eta = float(inputs.get("condensation_eff", 0.7))
        P_obs = float(inputs.get("precipitation_mm_day", 5.0))
        I = float(inputs.get("infiltration_mm_day", 1.5))

        E = self.evaporation_flux(V, T_s, q_a)
        LE = self.latent_heat_flux(E)
        # Convert E (kg/m^2/s) to mm/day: 1 kg/m^2 = 1 mm; *86400 s/day
        E_mm_day = E * 86400.0
        P_calc = E_mm_day * eta
        Q = self.runoff(P_obs, E_mm_day * (1 - eta), I)

        return {
            "evaporation_kg_m2_s": E,
            "latent_heat_W_m2": LE,
            "evaporation_mm_day": E_mm_day,
            "precipitation_mm_day": P_calc,
            "runoff_mm_day": Q,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Higher wind speed -> more evaporation
        E1 = self.evaporation_flux(2.0, 25.0, 0.01)
        E2 = self.evaporation_flux(10.0, 25.0, 0.01)
        checks.append({
            "name": "wind_drives_evaporation",
            "passed": E2 > E1,
            "detail": "Higher wind speed increases evaporation flux",
        })

        # Runoff non-negative
        Q = self.runoff(2.0, 3.0, 1.0)
        checks.append({
            "name": "runoff_non_negative",
            "passed": Q >= 0.0,
            "detail": "Runoff cannot be negative",
        })

        # q_s increases with temperature
        q1 = self.saturation_specific_humidity(10.0)
        q2 = self.saturation_specific_humidity(30.0)
        checks.append({
            "name": "q_s_increases_with_T",
            "passed": q2 > q1,
            "detail": "Warmer air holds more moisture",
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

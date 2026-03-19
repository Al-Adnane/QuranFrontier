#!/usr/bin/env python3
"""IbilCamelThermoregulation: Ibil (camel) water conservation and heat tolerance.

Ibil (إبل) — camel mentioned in Al-Ghashiyah:17 and Al-Baqarah:173. Modelled
as thermoregulation: heat storage capacity, evaporative water loss, and the
camel's remarkable 6°C body temperature tolerance.
"""
from typing import Any, Dict, List, Optional
import math


class IbilCamelThermoregulation:
    """Thermoregulation model for camel water conservation.

    Islamic source: Al-Ghashiyah:17; Al-Baqarah:173.
    Framework: Heat storage, evaporative cooling, hyperthermia tolerance.
    """

    model_id = "QSM-643"
    islamic_source = "Quran Al-Ghashiyah:17; Al-Baqarah:173"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    L_V = 2.44e6     # J/kg latent heat of vaporisation at 35C
    C_BODY = 3500.0  # J/(kg·K) specific heat capacity of body tissue
    DELTA_T_TOLERANCE = 6.0  # °C camel body temperature range

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ibil Camel Thermoregulation"
        self.framework = "Thermoregulation, heat storage, evaporative water loss, hyperthermia tolerance"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Heat stored: Q = m * c * Delta_T",
            "Evaporative loss: Q_evap = m_water * L_v",
            "Water saved: m_water = Q_stored / L_v",
            "Tolerance: Delta_T = 6 C (34-40 C body temp range)",
            "Water loss rate = Q_solar / L_v",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Q_stored = m_body * c * Delta_T",
            "m_water_saved = Q_stored / L_v",
            "t_survival = m_water_reserve / (Q_solar / L_v)",
            "Delta_T_max = 6 C",
            "Efficiency = 1 - m_water_needed / m_water_reserve",
        ]

    def heat_stored(self, mass_kg: float, delta_T: float) -> float:
        """Heat stored Q = m * c * Delta_T (J)."""
        return mass_kg * self.C_BODY * delta_T

    def water_saved_kg(self, heat_J: float) -> float:
        """Water mass saved by not sweating: m = Q / L_v (kg)."""
        return heat_J / self.L_V

    def water_loss_rate(self, Q_solar_W: float) -> float:
        """Water loss rate from evaporative cooling (kg/s)."""
        return Q_solar_W / self.L_V

    def survival_time_hours(self, water_reserve_kg: float, Q_solar_W: float) -> float:
        """Hours before dehydration: t = reserve / loss_rate (hours)."""
        loss_rate = self.water_loss_rate(Q_solar_W)
        return (water_reserve_kg / max(loss_rate, 1e-12)) / 3600.0

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute camel thermoregulation parameters.

        Parameters
        ----------
        inputs:
            body_mass_kg      : float — camel mass (default 500 kg)
            delta_T_C         : float — body temperature rise tolerated (default 6.0 C)
            Q_solar_W         : float — solar heat load (default 500 W)
            water_reserve_kg  : float — total body water reserve (default 50 kg)

        Returns
        -------
        dict with heat_stored_J, water_saved_kg, survival_time_h.
        """
        m = float(inputs.get("body_mass_kg", 500.0))
        dT = float(inputs.get("delta_T_C", self.DELTA_T_TOLERANCE))
        Q_sol = float(inputs.get("Q_solar_W", 500.0))
        w_res = float(inputs.get("water_reserve_kg", 50.0))

        Q = self.heat_stored(m, dT)
        w_saved = self.water_saved_kg(Q)
        t_surv = self.survival_time_hours(w_res, Q_sol)

        return {
            "heat_stored_J": Q,
            "water_saved_kg": w_saved,
            "survival_time_h": t_surv,
            "delta_T_C": dT,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Large camel stores more heat
        Q1 = self.heat_stored(300.0, 6.0)
        Q2 = self.heat_stored(600.0, 6.0)
        checks.append({
            "name": "heat_scales_with_mass",
            "passed": abs(Q2 / Q1 - 2.0) < 0.001,
            "detail": "Heat storage scales linearly with mass",
        })

        # Water saved is positive
        w = self.water_saved_kg(self.heat_stored(500.0, 6.0))
        checks.append({
            "name": "water_saved_positive",
            "passed": w > 0,
            "detail": "Heat storage saves water",
        })

        # Survival time positive
        t = self.survival_time_hours(50.0, 500.0)
        checks.append({
            "name": "survival_time_positive",
            "passed": t > 0,
            "detail": "Positive survival time",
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

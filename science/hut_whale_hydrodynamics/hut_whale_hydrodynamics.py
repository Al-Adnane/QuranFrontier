#!/usr/bin/env python3
"""HutWhaleHydrodynamics: Hut (whale/large fish) swimming hydrodynamics.

Hut (حوت) — whale/large fish mentioned in Al-Qalam:48 and Yunus:98. Modelled
as high-Reynolds-number drag and propulsive power for cetacean swimming.
"""
from typing import Any, Dict, List, Optional
import math


class HutWhaleHydrodynamics:
    """Cetacean swimming hydrodynamics model.

    Islamic source: Al-Qalam:48; Yunus:98.
    Framework: Turbulent drag, Reynolds number, propulsive power for large aquatic animals.
    """

    model_id = "QSM-641"
    islamic_source = "Quran Al-Qalam:48; Yunus:98"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    RHO_WATER = 1025.0  # kg/m^3 seawater
    MU_WATER = 1.08e-3  # Pa·s dynamic viscosity seawater

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hut Whale Hydrodynamics"
        self.framework = "Turbulent drag, Reynolds number, cetacean swimming power"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Reynolds: Re = rho * v * L / mu",
            "Turbulent drag: C_D ~ 0.004 (streamlined body)",
            "Drag force: F_D = 0.5 * C_D * rho * v^2 * A",
            "Power: P = 0.5 * C_D * rho * v^3 * A",
            "Thrust = Drag at constant speed",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Re = rho * v * L / mu  (> 1e6 for large whale)",
            "F_D = 0.5 * C_D * rho * v^2 * A",
            "P = F_D * v = 0.5 * C_D * rho * v^3 * A",
            "C_D ~ 0.004 (turbulent streamlined)",
            "Specific resistance: COT = P / (m * g * v)",
        ]

    def reynolds_number(self, v: float, L: float) -> float:
        """Re = rho * v * L / mu."""
        return self.RHO_WATER * v * L / self.MU_WATER

    def drag_force(self, v: float, A: float, C_D: float = 0.004) -> float:
        """Drag force F_D = 0.5 * C_D * rho * v^2 * A (N)."""
        return 0.5 * C_D * self.RHO_WATER * v ** 2 * A

    def propulsive_power(self, v: float, A: float, C_D: float = 0.004) -> float:
        """Propulsive power P = F_D * v (W)."""
        return self.drag_force(v, A, C_D) * v

    def cost_of_transport(self, P: float, mass_kg: float, v: float,
                          G: float = 9.81) -> float:
        """COT = P / (m * g * v) — dimensionless."""
        return P / max(mass_kg * G * v, 1e-12)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute whale swimming parameters.

        Parameters
        ----------
        inputs:
            velocity_m_s  : float — swimming speed (default 5.0 m/s)
            body_length_m : float — whale body length (default 20.0 m)
            wetted_area_m2: float — wetted surface area (default 200.0 m^2)
            mass_kg       : float — whale mass (default 50000 kg)

        Returns
        -------
        dict with reynolds_number, drag_force_N, power_W, cost_of_transport.
        """
        v = float(inputs.get("velocity_m_s", 5.0))
        L = float(inputs.get("body_length_m", 20.0))
        A = float(inputs.get("wetted_area_m2", 200.0))
        m = float(inputs.get("mass_kg", 50000.0))

        Re = self.reynolds_number(v, L)
        F_D = self.drag_force(v, A)
        P = self.propulsive_power(v, A)
        COT = self.cost_of_transport(P, m, v)

        return {
            "reynolds_number": Re,
            "drag_force_N": F_D,
            "power_W": P,
            "cost_of_transport": COT,
            "is_turbulent": Re > 1e6,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Re > 1e6 for large whale
        Re = self.reynolds_number(5.0, 20.0)
        checks.append({
            "name": "whale_turbulent_regime",
            "passed": Re > 1e6,
            "detail": "Whale swimming is in turbulent regime Re > 1e6",
        })

        # Power increases with v^3
        P1 = self.propulsive_power(2.0, 100.0)
        P2 = self.propulsive_power(4.0, 100.0)
        checks.append({
            "name": "power_scales_v_cubed",
            "passed": abs(P2 / P1 - 8.0) < 0.01,
            "detail": "Propulsive power scales as v^3",
        })

        # Drag positive
        checks.append({
            "name": "drag_positive",
            "passed": self.drag_force(5.0, 100.0) > 0,
            "detail": "Drag force is positive",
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

#!/usr/bin/env python3
"""TayrBirdFlight: Tayr (birds) avian flight aerodynamics.

Tayr (طير) — birds mentioned in Al-Mulk:19 and An-Nahl:79. Modelled via
lift and drag equations, glide ratio optimisation, and minimum sink rate.
"""
from typing import Any, Dict, List, Optional
import math


class TayrBirdFlight:
    """Avian flight aerodynamics model based on lift-drag theory.

    Islamic source: Al-Mulk:19; An-Nahl:79.
    Framework: Lift L = 0.5*rho*v^2*S*C_L, drag D, glide ratio L/D.
    """

    model_id = "QSM-640"
    islamic_source = "Quran Al-Mulk:19; An-Nahl:79"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    RHO_AIR = 1.225  # kg/m^3 sea-level air density
    G = 9.81

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tayr Bird Flight"
        self.framework = "Avian aerodynamics, lift-drag, glide ratio optimisation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Lift: L = 0.5 * rho * v^2 * S * C_L",
            "Drag: D = 0.5 * rho * v^2 * S * C_D",
            "Glide ratio: L/D = C_L / C_D",
            "Minimum drag speed: v_md = sqrt(2W/(rho*S)) * (C_D0/k)^0.25",
            "Power required: P = D * v",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "L = 0.5 * rho * v^2 * S * C_L",
            "D = 0.5 * rho * v^2 * S * C_D",
            "glide_ratio = L / D",
            "P_req = D * v",
            "range ~ (L/D) * h  (gliding)",
        ]

    def lift(self, v: float, S: float, C_L: float, rho: float = None) -> float:
        """Lift force L (N)."""
        if rho is None:
            rho = self.RHO_AIR
        return 0.5 * rho * v ** 2 * S * C_L

    def drag(self, v: float, S: float, C_D: float, rho: float = None) -> float:
        """Drag force D (N)."""
        if rho is None:
            rho = self.RHO_AIR
        return 0.5 * rho * v ** 2 * S * C_D

    def glide_ratio(self, C_L: float, C_D: float) -> float:
        """Aerodynamic efficiency L/D = C_L/C_D."""
        return C_L / max(C_D, 1e-9)

    def level_flight_speed(self, weight_N: float, S: float, C_L: float,
                           rho: float = None) -> float:
        """Speed for level flight (L = W): v = sqrt(2W/(rho*S*C_L))."""
        if rho is None:
            rho = self.RHO_AIR
        return math.sqrt(2.0 * weight_N / (rho * S * max(C_L, 1e-6)))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute avian flight parameters.

        Parameters
        ----------
        inputs:
            velocity_m_s  : float — airspeed (default 10.0 m/s)
            wing_area_m2  : float — wing area (default 0.05 m^2)
            C_L           : float — lift coefficient (default 1.0)
            C_D           : float — drag coefficient (default 0.1)
            mass_kg       : float — bird mass (default 0.5 kg)

        Returns
        -------
        dict with lift_N, drag_N, glide_ratio, power_W, level_flight_speed.
        """
        v = float(inputs.get("velocity_m_s", 10.0))
        S = float(inputs.get("wing_area_m2", 0.05))
        C_L = float(inputs.get("C_L", 1.0))
        C_D = float(inputs.get("C_D", 0.1))
        m = float(inputs.get("mass_kg", 0.5))

        L = self.lift(v, S, C_L)
        D = self.drag(v, S, C_D)
        LD = self.glide_ratio(C_L, C_D)
        P = D * v
        v_level = self.level_flight_speed(m * self.G, S, C_L)

        return {
            "lift_N": L,
            "drag_N": D,
            "glide_ratio": LD,
            "power_W": P,
            "level_flight_speed_m_s": v_level,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Lift increases with velocity squared
        L1 = self.lift(10.0, 0.05, 1.0)
        L2 = self.lift(20.0, 0.05, 1.0)
        checks.append({
            "name": "lift_scales_v_squared",
            "passed": abs(L2 / L1 - 4.0) < 0.001,
            "detail": "Lift scales with v^2: doubling v quadruples L",
        })

        # Glide ratio = C_L/C_D
        LD = self.glide_ratio(1.2, 0.06)
        checks.append({
            "name": "glide_ratio_correct",
            "passed": abs(LD - 20.0) < 0.001,
            "detail": "Glide ratio = C_L/C_D",
        })

        # L/D > 1 for plausible coefficients
        checks.append({
            "name": "ld_greater_than_1",
            "passed": LD > 1.0,
            "detail": "Birds have L/D > 1 for efficient flight",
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

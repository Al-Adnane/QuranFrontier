#!/usr/bin/env python3
"""FulkShipHydrodynamics: Ship buoyancy and sail lift from Quranic navigation.

Fulk (فلك) means ship in the Quran. Ya-Sin:41-42 mentions ships carrying
offspring of Adam, and Al-Baqarah:164 describes ships sailing the sea as signs.
This model applies Archimedes' buoyancy principle and Bernoulli's equation for
sail aerodynamics to compute buoyant force and sail lift.
"""
from typing import Any, Dict, List, Optional
import math


class FulkShipHydrodynamics:
    """Hydrodynamics model of Quranic ship navigation.

    Islamic source: Quran Ya-Sin:41-42; Al-Baqarah:164
    ('wa al-fulki allati tajri fi al-bahr').
    """

    model_id = "QSM-572"
    islamic_source = "Quran Ya-Sin:41-42; Al-Baqarah:164 ('wa al-fulki allati tajri fi al-bahr')"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Physical constants
    RHO_WATER = 1025.0   # kg/m^3 (seawater)
    RHO_AIR = 1.225      # kg/m^3
    G = 9.81             # m/s^2

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Fulk Ship Hydrodynamics"
        self.framework = "Archimedes buoyancy, Bernoulli equation, aerodynamic lift"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Buoyancy: F_b = rho_water * g * V_displaced",
            "Bernoulli: P + 0.5 * rho * v^2 = constant (along streamline)",
            "Sail lift: L = 0.5 * rho_air * v^2 * A * C_L",
            "Sail drag: D = 0.5 * rho_air * v^2 * A * C_D",
            "Net thrust: T = L * sin(alpha) - D * cos(alpha)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "F_b = rho * g * V",
            "Bernoulli: P1 + 0.5*rho*v1^2 = P2 + 0.5*rho*v2^2",
            "Lift = 0.5 * rho_air * v^2 * A * C_L",
            "Drag = 0.5 * rho_air * v^2 * A * C_D",
            "Froude number: Fr = v / sqrt(g * L)",
        ]

    def _buoyant_force(self, volume: float, rho: float = None) -> float:
        """Archimedes buoyant force in Newtons."""
        if rho is None:
            rho = self.RHO_WATER
        return rho * self.G * volume

    def _sail_lift(self, wind_speed: float, sail_area: float, c_l: float) -> float:
        """Aerodynamic lift force on sail."""
        return 0.5 * self.RHO_AIR * wind_speed ** 2 * sail_area * c_l

    def _sail_drag(self, wind_speed: float, sail_area: float, c_d: float) -> float:
        """Aerodynamic drag force on sail."""
        return 0.5 * self.RHO_AIR * wind_speed ** 2 * sail_area * c_d

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute buoyancy and sail forces.

        Parameters
        ----------
        inputs:
            displaced_volume : float — water displaced in m^3 (default 500).
            ship_mass_kg     : float — ship mass in kg (default 400000).
            wind_speed_ms    : float — wind speed in m/s (default 10).
            sail_area_m2     : float — sail area in m^2 (default 200).
            c_l              : float — lift coefficient (default 1.2).
            c_d              : float — drag coefficient (default 0.3).

        Returns
        -------
        dict with keys:
            buoyant_force_N : Archimedes buoyant force.
            weight_N        : gravitational weight of ship.
            net_vertical_N  : net vertical force (positive = floats).
            sail_lift_N     : aerodynamic sail lift.
            sail_drag_N     : aerodynamic sail drag.
            froude_number   : dimensionless speed ratio.
        """
        volume: float = float(inputs.get("displaced_volume", 500.0))
        mass: float = float(inputs.get("ship_mass_kg", 400000.0))
        wind: float = float(inputs.get("wind_speed_ms", 10.0))
        sail_area: float = float(inputs.get("sail_area_m2", 200.0))
        c_l: float = float(inputs.get("c_l", 1.2))
        c_d: float = float(inputs.get("c_d", 0.3))

        if volume <= 0:
            volume = 1.0
        if sail_area <= 0:
            sail_area = 1.0

        f_b = self._buoyant_force(volume)
        weight = mass * self.G
        net_vertical = f_b - weight

        lift = self._sail_lift(wind, sail_area, c_l)
        drag = self._sail_drag(wind, sail_area, c_d)

        # Froude number using ship length ~ V^(1/3)
        ship_length = volume ** (1.0 / 3.0)
        froude = wind / math.sqrt(self.G * max(ship_length, 1e-6))

        return {
            "buoyant_force_N": f_b,
            "weight_N": weight,
            "net_vertical_N": net_vertical,
            "sail_lift_N": lift,
            "sail_drag_N": drag,
            "froude_number": froude,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Ship that floats: displaced volume large enough
        r = self.compute({"displaced_volume": 500.0, "ship_mass_kg": 400000.0})
        checks.append({
            "name": "buoyancy_positive",
            "passed": r["buoyant_force_N"] > 0,
            "detail": "Buoyant force is positive",
        })
        checks.append({
            "name": "sail_lift_positive",
            "passed": r["sail_lift_N"] > 0,
            "detail": "Sail lift is positive for non-zero wind",
        })
        # Heavier ship → more weight
        r2 = self.compute({"displaced_volume": 500.0, "ship_mass_kg": 800000.0})
        checks.append({
            "name": "heavier_ship_more_weight",
            "passed": r2["weight_N"] > r["weight_N"],
            "detail": "Heavier ship has larger weight",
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

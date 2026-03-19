#!/usr/bin/env python3
"""IdrisCelestialElevation: Idris raised to high place as orbital mechanics.

Idris (إدريس) — mentioned in Maryam:56-57. His elevation to makan aliy
(high place) is modelled via orbital mechanics: escape velocity and the
gravitational potential approaching zero at infinity.
"""
from typing import Any, Dict, List, Optional
import math


class IdrisCelestialElevation:
    """Orbital mechanics model for celestial elevation.

    Islamic source: Maryam:56-57.
    Framework: Escape velocity, gravitational potential, orbital energy.
    """

    model_id = "QSM-651"
    islamic_source = "Quran Maryam:56-57"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    G = 6.674e-11   # N m^2 kg^-2
    M_EARTH = 5.972e24  # kg
    R_EARTH = 6.371e6   # m

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Idris Celestial Elevation"
        self.framework = "Orbital mechanics, escape velocity, gravitational potential energy"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Escape velocity: v_esc = sqrt(2*G*M/r)",
            "Gravitational potential: U = -G*M*m/r",
            "U -> 0 as r -> infinity (makan aliy)",
            "Orbital energy: E = K + U = 0 at escape",
            "Circular orbit: v_circ = sqrt(G*M/r)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "v_escape = sqrt(2 * G * M / r)",
            "U(r) = -G * M * m / r",
            "E_total = 0.5*m*v^2 - G*M*m/r",
            "E = 0 at escape (parabolic trajectory)",
            "v_circ = sqrt(G*M/r) < v_escape",
        ]

    def escape_velocity(self, r: float, M: float = None) -> float:
        """v_esc = sqrt(2*G*M/r) (m/s)."""
        if M is None:
            M = self.M_EARTH
        return math.sqrt(2.0 * self.G * M / max(r, 1.0))

    def circular_orbit_velocity(self, r: float, M: float = None) -> float:
        """v_circ = sqrt(G*M/r) (m/s)."""
        if M is None:
            M = self.M_EARTH
        return math.sqrt(self.G * M / max(r, 1.0))

    def gravitational_potential(self, r: float, M: float = None,
                                 m: float = 1.0) -> float:
        """U = -G*M*m/r (J)."""
        if M is None:
            M = self.M_EARTH
        return -self.G * M * m / max(r, 1.0)

    def orbital_energy(self, v: float, r: float, M: float = None,
                       m: float = 1.0) -> float:
        """Total orbital energy E = 0.5*m*v^2 - G*M*m/r (J)."""
        if M is None:
            M = self.M_EARTH
        K = 0.5 * m * v ** 2
        U = self.gravitational_potential(r, M, m)
        return K + U

    def altitude_for_escape(self) -> float:
        """Nominal escape altitude (r -> infinity): returns Earth radius as reference."""
        return float('inf')

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute celestial elevation parameters.

        Parameters
        ----------
        inputs:
            altitude_m    : float — altitude above Earth's surface (default 0)
            mass_kg       : float — object mass (default 70 kg)

        Returns
        -------
        dict with escape_velocity_m_s, circular_orbit_v, potential_J, orbital_radius_m.
        """
        alt = float(inputs.get("altitude_m", 0.0))
        m = float(inputs.get("mass_kg", 70.0))

        r = self.R_EARTH + alt
        v_esc = self.escape_velocity(r)
        v_circ = self.circular_orbit_velocity(r)
        U = self.gravitational_potential(r, m=m)

        return {
            "orbital_radius_m": r,
            "escape_velocity_m_s": v_esc,
            "circular_orbit_v_m_s": v_circ,
            "potential_energy_J": U,
            "v_esc_to_v_circ_ratio": v_esc / max(v_circ, 1e-9),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # v_esc = sqrt(2) * v_circ
        v_esc = self.escape_velocity(self.R_EARTH)
        v_circ = self.circular_orbit_velocity(self.R_EARTH)
        checks.append({
            "name": "escape_is_sqrt2_times_circular",
            "passed": abs(v_esc / v_circ - math.sqrt(2)) < 1e-6,
            "detail": "v_escape = sqrt(2) * v_circular",
        })

        # Escape velocity at surface ~11.2 km/s
        checks.append({
            "name": "earth_escape_velocity",
            "passed": abs(v_esc / 1000.0 - 11.2) < 0.2,
            "detail": "Earth escape velocity ~11.2 km/s",
        })

        # Potential energy negative (bound)
        U = self.gravitational_potential(self.R_EARTH)
        checks.append({
            "name": "potential_negative",
            "passed": U < 0,
            "detail": "Gravitational potential is negative (bound state)",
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

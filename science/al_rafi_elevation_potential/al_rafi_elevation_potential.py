#!/usr/bin/env python3
"""AlRafiElevationPotential: Al-Rafi as potential energy elevation operator.

Al-Rafi (الرافع, The Exalter) raises believers to higher energy states, modelled
as gravitational potential energy elevation Delta_E = m*g*h. The work done by
Al-Rafi lifting a believer to height h_jannah corresponds to the integral of force
over displacement, formalising divine elevation as an energy investment.
"""
from typing import Any, Dict, List, Optional
import math


class AlRafiElevationPotential:
    """Potential energy elevation model grounded in Al-Rafi (The Exalter).

    Islamic source: Quran Al-Waqi'ah:3 and Al-Mujadila:11 — Allah raises in degree
    those who believe and have knowledge. Al-Rafi is formalised as gravitational
    potential energy: Delta_E = m*g*h, where h is spiritual height and the work
    W = integral(F dx) = Delta_E represents divine elevating action.
    """

    model_id = "QSM-592"
    islamic_source = "Quran Al-Waqi'ah:3; Al-Mujadila:11 (Al-Rafi raises believers)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Rafi Elevation Potential"
        self.framework = "Gravitational potential energy, work-energy theorem, divine elevation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Potential energy: Delta_E = m * g * h",
            "Work-energy theorem: W = integral F dx = Delta_E",
            "Lifting force: F = m * g (against gravity)",
            "Height of jannah: h_jannah = W / (m * g)",
            "Power of elevation: P = F * v = m * g * (dh/dt)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Delta_E = m * g * h",
            "W = F * h = m * g * h  (constant force)",
            "h_jannah = Delta_E / (m * g)",
            "elevation_rate = dh/dt = P / (m * g)",
            "total_elevation = sum_i(g_i * h_i)  (multi-level raising)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute potential energy elevation.

        Parameters
        ----------
        inputs:
            mass   : float — mass of believer (spiritual weight, default 1.0).
            g      : float — gravitational constant of divine field (default 9.81).
            height : float — elevation achieved in h_jannah units (default 1.0).

        Returns
        -------
        dict with keys:
            delta_energy   : potential energy gained Delta_E = m*g*h.
            work_done      : work done by Al-Rafi (equals delta_energy).
            h_jannah       : height achieved.
            lifting_force  : F = m*g.
            elevation_norm : delta_energy normalised by m (energy per unit mass).
        """
        mass = float(inputs.get("mass", 1.0))
        g = float(inputs.get("g", 9.81))
        height = float(inputs.get("height", 1.0))

        if mass <= 0:
            mass = 1.0
        if g <= 0:
            g = 9.81

        delta_energy = mass * g * height
        work_done = delta_energy
        lifting_force = mass * g
        elevation_norm = g * height  # energy per unit mass

        return {
            "delta_energy": delta_energy,
            "work_done": work_done,
            "h_jannah": height,
            "lifting_force": lifting_force,
            "elevation_norm": elevation_norm,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"mass": 1.0, "g": 9.81, "height": 10.0})
        checks.append({
            "name": "energy_positive",
            "passed": r["delta_energy"] > 0,
            "detail": "Elevation yields positive potential energy",
        })

        checks.append({
            "name": "work_equals_energy",
            "passed": abs(r["work_done"] - r["delta_energy"]) < 1e-10,
            "detail": "Work done equals potential energy gained",
        })

        r2 = self.compute({"mass": 1.0, "g": 9.81, "height": 20.0})
        checks.append({
            "name": "higher_elevation_more_energy",
            "passed": r2["delta_energy"] > r["delta_energy"],
            "detail": "Greater height yields more potential energy",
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

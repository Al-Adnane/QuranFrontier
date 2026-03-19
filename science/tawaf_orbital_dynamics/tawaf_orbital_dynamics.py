#!/usr/bin/env python3
"""TawafOrbitalDynamics: Circumambulation of the Kaaba modelled as polar orbital mechanics.

Tawaf (طواف) is the ritual of circling the Kaaba seven times counter-clockwise.
This module models it through angular momentum conservation and polar orbital
equations, treating each pilgrim as a mass in orbit around the sacred centre.
"""
from typing import Any, Dict, List, Optional
import math


class TawafOrbitalDynamics:
    """Polar orbital mechanics model for Tawaf circumambulation.

    Islamic source: Quran 2:125 — "And We charged Abraham and Ishmael:
    Purify My House for those who circle it (tawaf)."
    The Kaaba acts as the gravitational centre; L = m·r²·ω governs each orbit.
    """

    model_id = "QSM-201"
    islamic_source = "Quran 2:125 — 'Make My House a place of circulation for the people'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tawaf Orbital Dynamics"
        self.framework = "Polar orbital mechanics, angular momentum conservation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Angular momentum: L = m·r²·ω",
            "Polar orbit: r(θ) = r₀ + ε·cos(kθ)",
            "Orbital period: T = 2π/ω",
            "Kinetic energy: KE = 0.5·m·(r·ω)²",
            "Tawaf score: tanh(L / (1 + r))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "L = m·r²·ω  (angular momentum)",
            "r(θ) = r₀ + ε·cos(kθ)  (perturbed polar orbit)",
            "T = 2π / ω  (orbital period per revolution)",
            "KE = 0.5·m·(r·ω)²  (kinetic energy)",
            "tawaf_score = tanh(L / (1000·(1 + r)))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute orbital mechanics of Tawaf.

        Parameters
        ----------
        inputs:
            radius        : float — orbital radius in metres (default 20.0)
            mass          : float — pilgrim mass in kg (default 70.0)
            omega         : float — angular velocity in rad/s (default 0.1)
            n_revolutions : int   — number of circuits (default 7)

        Returns
        -------
        dict with keys:
            angular_momentum, orbital_period, total_angle,
            kinetic_energy, tawaf_score
        """
        radius: float = float(inputs.get("radius", 20.0))
        mass: float = float(inputs.get("mass", 70.0))
        omega: float = float(inputs.get("omega", 0.1))
        n_revolutions: int = int(inputs.get("n_revolutions", 7))

        if radius <= 0:
            radius = 1.0
        if mass <= 0:
            mass = 1.0
        if omega == 0:
            omega = 1e-9

        angular_momentum = mass * radius ** 2 * omega
        orbital_period = 2.0 * math.pi / abs(omega)
        total_angle = 2.0 * math.pi * n_revolutions
        kinetic_energy = 0.5 * mass * (radius * omega) ** 2
        # Normalise by a characteristic scale so score stays in (0,1) for typical inputs
        tawaf_score = math.tanh(angular_momentum / (1.0 + radius) / 1000.0)

        return {
            "angular_momentum": angular_momentum,
            "orbital_period": orbital_period,
            "total_angle": total_angle,
            "kinetic_energy": kinetic_energy,
            "tawaf_score": tawaf_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: doubling mass doubles angular momentum
        r1 = self.compute({"radius": 20.0, "mass": 70.0, "omega": 0.1})
        r2 = self.compute({"radius": 20.0, "mass": 140.0, "omega": 0.1})
        checks.append({
            "name": "angular_momentum_scales_with_mass",
            "passed": abs(r2["angular_momentum"] / r1["angular_momentum"] - 2.0) < 1e-9,
            "detail": "Doubling mass doubles angular momentum",
        })

        # Check 2: tawaf_score in [0, 1)
        checks.append({
            "name": "tawaf_score_range",
            "passed": 0.0 <= r1["tawaf_score"] < 1.0,
            "detail": "Tawaf score is a valid tanh measure",
        })

        # Check 3: total_angle for 7 revolutions = 14π
        checks.append({
            "name": "total_angle_seven_circuits",
            "passed": abs(r1["total_angle"] - 14.0 * math.pi) < 1e-9,
            "detail": "Seven Tawaf circuits span 14π radians",
        })

        # Check 4: Islamic source present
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

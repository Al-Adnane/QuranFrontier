#!/usr/bin/env python3
"""FarasHorseDynamics: Faras (horse) gallop spring-mass dynamics.

Faras (فرس) — horse mentioned in Al-Adiyat:1-5 and Al-Anfal:60. Modelled as
spring-mass running model with metabolic cost scaling.
"""
from typing import Any, Dict, List, Optional
import math


class FarasHorseDynamics:
    """Spring-mass gallop dynamics and metabolic cost for horse locomotion.

    Islamic source: Al-Adiyat:1-5; Al-Anfal:60.
    Framework: Spring-mass model, Froude number, metabolic power scaling.
    """

    model_id = "QSM-642"
    islamic_source = "Quran Al-Adiyat:1-5; Al-Anfal:60"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    G = 9.81

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Faras Horse Dynamics"
        self.framework = "Spring-mass gallop model, Froude number, metabolic cost"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Kinetic energy: E_k = 0.5 * m * v^2",
            "Froude number: Fr = v^2 / (g * L)",
            "Stride frequency: f ~ v / L_stride",
            "Metabolic power: P = m * g * v / eta",
            "Spring-mass: k_leg ~ m * omega^2",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "E_k = 0.5 * m * v^2",
            "Fr = v^2 / (g * L_leg)",
            "f_stride = v / L_stride",
            "P_metabolic = m * g * v / eta",
            "k_spring = m * (2*pi*f)^2",
        ]

    def kinetic_energy(self, mass_kg: float, velocity: float) -> float:
        """E_k = 0.5 * m * v^2 (J)."""
        return 0.5 * mass_kg * velocity ** 2

    def froude_number(self, v: float, leg_length: float) -> float:
        """Fr = v^2 / (g * L)."""
        return v ** 2 / (self.G * max(leg_length, 0.01))

    def stride_frequency(self, v: float, stride_length: float) -> float:
        """f = v / L_stride (Hz)."""
        return v / max(stride_length, 0.01)

    def metabolic_power(self, mass_kg: float, v: float, eta: float = 0.25) -> float:
        """Metabolic power P = m * g * v / eta (W)."""
        return mass_kg * self.G * v / max(eta, 0.01)

    def leg_spring_stiffness(self, mass_kg: float, f_stride: float) -> float:
        """Spring stiffness k = m * (2*pi*f)^2 (N/m)."""
        omega = 2.0 * math.pi * f_stride
        return mass_kg * omega ** 2

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute horse gallop dynamics.

        Parameters
        ----------
        inputs:
            velocity_m_s   : float — gallop speed (default 15.0 m/s)
            mass_kg        : float — horse mass (default 500 kg)
            leg_length_m   : float — leg length (default 1.2 m)
            stride_length_m: float — stride length (default 3.0 m)

        Returns
        -------
        dict with kinetic_energy_J, froude_number, stride_freq_Hz,
        metabolic_power_W, spring_stiffness_N_m.
        """
        v = float(inputs.get("velocity_m_s", 15.0))
        m = float(inputs.get("mass_kg", 500.0))
        L = float(inputs.get("leg_length_m", 1.2))
        L_s = float(inputs.get("stride_length_m", 3.0))

        E_k = self.kinetic_energy(m, v)
        Fr = self.froude_number(v, L)
        f = self.stride_frequency(v, L_s)
        P = self.metabolic_power(m, v)
        k = self.leg_spring_stiffness(m, f)

        return {
            "kinetic_energy_J": E_k,
            "froude_number": Fr,
            "stride_freq_Hz": f,
            "metabolic_power_W": P,
            "spring_stiffness_N_m": k,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # E_k scales v^2
        E1 = self.kinetic_energy(500.0, 10.0)
        E2 = self.kinetic_energy(500.0, 20.0)
        checks.append({
            "name": "ek_scales_v_squared",
            "passed": abs(E2 / E1 - 4.0) < 0.001,
            "detail": "Kinetic energy scales as v^2",
        })

        # Fr > 1 at gallop speed (above walk-trot transition)
        Fr = self.froude_number(15.0, 1.2)
        checks.append({
            "name": "gallop_high_froude",
            "passed": Fr > 1.0,
            "detail": "Horse at gallop has Fr > 1",
        })

        # Metabolic power positive
        P = self.metabolic_power(500.0, 10.0)
        checks.append({
            "name": "metabolic_power_positive",
            "passed": P > 0,
            "detail": "Metabolic power is positive",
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

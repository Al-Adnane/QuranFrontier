#!/usr/bin/env python3
"""ZahfReptileLocomotion: Zahf (crawling) undulatory wave propagation.

Zahf (زحف) — crawling creatures mentioned in An-Nur:45. Modelled as
undulatory wave locomotion: body wave propagation speed and propulsive thrust.
"""
from typing import Any, Dict, List, Optional
import math


class ZahfReptileLocomotion:
    """Undulatory wave locomotion model for crawling reptiles.

    Islamic source: An-Nur:45.
    Framework: Travelling wave body kinematics, propulsive force, Lighthill theory.
    """

    model_id = "QSM-639"
    islamic_source = "Quran An-Nur:45"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Zahf Reptile Locomotion"
        self.framework = "Undulatory wave propagation, body kinematics, propulsive thrust"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Body wave: y(x,t) = A * sin(k*x - omega*t)",
            "Phase speed: v_wave = omega / k",
            "Propulsive speed: v_body < v_wave (slip ratio)",
            "Thrust: F_thrust ~ rho * A^2 * omega * k * L",
            "Efficiency: eta = v_body / v_wave",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "y(x,t) = A * sin(2*pi*x/lambda - 2*pi*f*t)",
            "v_wave = lambda * f",
            "v_body = v_wave * (1 - slip)",
            "F_thrust = C * rho * A^2 * omega^2 / k",
            "eta = F_thrust * v_body / P_input",
        ]

    def wave_displacement(self, A: float, k: float, omega: float,
                          x: float, t: float) -> float:
        """Transverse displacement y(x,t) = A*sin(kx - omega*t)."""
        return A * math.sin(k * x - omega * t)

    def phase_speed(self, omega: float, k: float) -> float:
        """Wave propagation speed v = omega/k (m/s)."""
        return omega / max(k, 1e-12)

    def body_speed(self, v_wave: float, slip: float = 0.3) -> float:
        """Propulsive body speed = v_wave * (1 - slip)."""
        return v_wave * max(0.0, 1.0 - slip)

    def stride_efficiency(self, v_body: float, v_wave: float) -> float:
        """Froude efficiency eta = v_body / v_wave."""
        return v_body / max(v_wave, 1e-9)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute reptile locomotion parameters.

        Parameters
        ----------
        inputs:
            amplitude_m    : float — wave amplitude (default 0.05 m)
            wavelength_m   : float — body wavelength (default 0.3 m)
            frequency_Hz   : float — undulation frequency (default 2.0 Hz)
            slip_ratio     : float — slip (default 0.3)

        Returns
        -------
        dict with wave_speed, body_speed, efficiency, angular_frequency.
        """
        A = float(inputs.get("amplitude_m", 0.05))
        lam = float(inputs.get("wavelength_m", 0.3))
        f = float(inputs.get("frequency_Hz", 2.0))
        slip = float(inputs.get("slip_ratio", 0.3))

        k = 2.0 * math.pi / max(lam, 1e-6)
        omega = 2.0 * math.pi * f
        v_wave = self.phase_speed(omega, k)
        v_body = self.body_speed(v_wave, slip)
        eta = self.stride_efficiency(v_body, v_wave)

        return {
            "wave_speed_m_s": v_wave,
            "body_speed_m_s": v_body,
            "efficiency": eta,
            "angular_frequency_rad_s": omega,
            "wavenumber_rad_m": k,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # v_wave = lambda * f
        lam, f = 0.4, 2.0
        k = 2 * math.pi / lam
        omega = 2 * math.pi * f
        v = self.phase_speed(omega, k)
        checks.append({
            "name": "wave_speed_equals_lambda_f",
            "passed": abs(v - lam * f) < 1e-9,
            "detail": "v_wave = lambda * f dispersion relation",
        })

        # Body speed < wave speed with slip
        v_body = self.body_speed(1.0, 0.3)
        checks.append({
            "name": "body_slower_than_wave",
            "passed": v_body < 1.0,
            "detail": "Slip means body travels slower than wave",
        })

        # Efficiency in [0, 1]
        eta = self.stride_efficiency(0.7, 1.0)
        checks.append({
            "name": "efficiency_in_range",
            "passed": 0.0 <= eta <= 1.0,
            "detail": "Froude efficiency is between 0 and 1",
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

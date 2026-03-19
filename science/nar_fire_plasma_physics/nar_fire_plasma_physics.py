#!/usr/bin/env python3
"""NarFirePlasmaPhysics: Nar as ionised plasma with Debye shielding.

Nar (نار) — fire — is modelled as a plasma: an ionised gas characterised by
the Debye shielding length lambda_D and the plasma frequency omega_p. These
two parameters define the collective electrostatic behaviour of the plasma.
"""
from typing import Any, Dict, List, Optional
import math


class NarFirePlasmaPhysics:
    """Plasma physics model grounded in Nar.

    Islamic source: Al-Baqarah 2:24; Ar-Rahman 55:15
    ('He created man from clay like pottery, and created jinn from a
    smokeless flame of fire.')
    """

    model_id = "QSM-620"
    islamic_source = "Quran 2:24 (Al-Baqarah); 55:15 (Ar-Rahman)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Physical constants (SI)
    EPSILON_0 = 8.854187817e-12  # F/m
    K_B = 1.380649e-23            # J/K
    E_CHARGE = 1.602176634e-19    # C
    M_ELECTRON = 9.1093837015e-31  # kg

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nar Fire Plasma Physics"
        self.framework = (
            "Plasma: lambda_D = sqrt(epsilon_0*k_B*T/(n*e^2)); "
            "omega_p = sqrt(n*e^2/(m*epsilon_0)); Debye shielding"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Debye length: lambda_D = sqrt(epsilon_0 * k_B * T / (n * e^2))",
            "Plasma frequency: omega_p = sqrt(n * e^2 / (m_e * epsilon_0))",
            "Plasma parameter: Lambda = n * lambda_D^3  (must be >> 1)",
            "Cyclotron frequency: omega_c = e * B / m_e",
            "Debye shielding: phi(r) = (q / 4*pi*epsilon_0*r) * exp(-r/lambda_D)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "lambda_D = sqrt(epsilon_0 * k_B * T / (n * e^2))",
            "omega_p = sqrt(n * e^2 / (m_e * epsilon_0))",
            "f_p = omega_p / (2*pi)  [plasma frequency in Hz]",
            "Lambda_D = n * lambda_D^3  [Debye number, >> 1 for valid plasma]",
            "beta_plasma = n * k_B * T / (B^2 / (2*mu_0))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Debye length and plasma frequency.

        Parameters
        ----------
        inputs:
            n_density : float — electron number density in m^-3 (default 1e18).
            T_kelvin  : float — electron temperature in K (default 10000).

        Returns
        -------
        dict with keys:
            debye_length    : lambda_D in metres.
            plasma_frequency: omega_p in rad/s.
            plasma_freq_hz  : f_p in Hz.
            debye_number    : Lambda = n * lambda_D^3.
            is_plasma       : bool, Lambda > 1.
            T_kelvin        : input temperature.
            n_density       : input density.
        """
        n = float(inputs.get("n_density", 1e18))
        T = float(inputs.get("T_kelvin", 10000.0))

        if n <= 0:
            n = 1e18
        if T <= 0:
            T = 10000.0

        lambda_D = math.sqrt(
            self.EPSILON_0 * self.K_B * T / (n * self.E_CHARGE ** 2)
        )
        omega_p = math.sqrt(
            n * self.E_CHARGE ** 2 / (self.M_ELECTRON * self.EPSILON_0)
        )
        f_p = omega_p / (2.0 * math.pi)
        Lambda_D = n * lambda_D ** 3

        return {
            "debye_length": lambda_D,
            "plasma_frequency": omega_p,
            "plasma_freq_hz": f_p,
            "debye_number": Lambda_D,
            "is_plasma": Lambda_D > 1.0,
            "T_kelvin": T,
            "n_density": n,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"n_density": 1e18, "T_kelvin": 10000.0})
        checks.append({
            "name": "debye_length_positive",
            "passed": r1["debye_length"] > 0.0,
            "detail": "Debye length is positive",
        })

        checks.append({
            "name": "plasma_frequency_positive",
            "passed": r1["plasma_frequency"] > 0.0,
            "detail": "Plasma frequency is positive",
        })

        # Higher density → shorter Debye length
        r_dense = self.compute({"n_density": 1e20, "T_kelvin": 10000.0})
        checks.append({
            "name": "higher_density_shorter_debye",
            "passed": r_dense["debye_length"] < r1["debye_length"],
            "detail": "Increasing density shortens Debye length",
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

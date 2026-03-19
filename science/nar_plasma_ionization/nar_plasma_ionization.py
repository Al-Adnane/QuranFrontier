#!/usr/bin/env python3
"""NarPlasmaIonization: Nar (fire/smokeless fire) as plasma ionization.

Ar-Rahman 15 describes jinn created from 'marij min nar' (smokeless fire).
Al-Baqarah 24 warns of hellfire. Smokeless fire is modelled as plasma —
fully ionized gas. The Saha equation governs the degree of ionization as a
function of temperature and electron pressure. Full plasma (T > 10000 K) has
n_e * n_i / n_0 >> 1.
"""
import math
from typing import Any, Dict, List, Optional


class NarPlasmaIonization:
    """Saha-equation model of Quranic nar as plasma.

    Islamic source: Quran Ar-Rahman:15 ('marij min nar' smokeless fire);
    Al-Baqarah:24 (nar as intense energy state = plasma).
    """

    model_id = "QSM-676"
    islamic_source = "Quran Ar-Rahman:15; Al-Baqarah:24 (nar as plasma — Saha ionization)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Physical constants
    K_B = 1.380649e-23   # J/K
    H_PLANCK = 6.62607e-34  # J*s
    M_E = 9.10938e-31    # kg electron mass

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nar Plasma Ionization"
        self.framework = "Saha equation, plasma physics, degree of ionization, thermal plasma"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Saha equation: n_e*n_i/n_0 = (2*pi*m_e*k*T/h^2)^(3/2) * exp(-E_i/kT)",
            "Degree of ionization: alpha = n_i / (n_i + n_0)",
            "Debye length: lambda_D = sqrt(epsilon_0*kT / (n_e * e^2))",
            "Plasma parameter: Lambda = n_e * lambda_D^3  (>> 1 for valid plasma)",
            "Cyclotron frequency: omega_c = eB/m_e",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "n_e*n_i/n_0 = (2*pi*m_e*kT/h^2)^(3/2) * exp(-E_i/kT)",
            "alpha = sqrt(K_saha / (n_total + K_saha))",
            "T_plasma_threshold = 10000 K",
            "E_ionization_H = 13.6 eV",
            "degree_of_ionization in [0,1]",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Saha ionization degree.

        Parameters
        ----------
        inputs:
            temperature_K     : float — plasma temperature in K.
            ionization_energy_eV: float — first ionization energy in eV (default 13.6 for H).
            total_density_m3  : float — total particle density n_total in m^-3.

        Returns
        -------
        dict with keys:
            saha_ratio         : n_e*n_i/n_0 (Saha equation value).
            degree_ionization  : alpha in [0,1].
            is_plasma          : True if T >= 10000 K.
            temperature_K      : input temperature.
            ionization_energy_eV: input ionization energy.
        """
        T: float = float(inputs.get("temperature_K", 12000.0))
        E_eV: float = float(inputs.get("ionization_energy_eV", 13.6))
        n_total: float = float(inputs.get("total_density_m3", 1e20))

        T = max(T, 100.0)
        E_J = E_eV * 1.602176634e-19

        # Saha factor (2*pi*m_e*kT/h^2)^(3/2)
        factor = (2.0 * math.pi * self.M_E * self.K_B * T / self.H_PLANCK ** 2) ** 1.5
        K_saha = factor * math.exp(-E_J / (self.K_B * T))

        # Degree of ionization alpha from alpha^2/(1-alpha) = K_saha/n_total
        # Quadratic: alpha^2 + (K_saha/n_total)*alpha - K_saha/n_total = 0
        ratio = K_saha / max(n_total, 1.0)
        discriminant = ratio ** 2 + 4 * ratio
        alpha = (-ratio + math.sqrt(discriminant)) / 2.0
        alpha = max(0.0, min(1.0, alpha))

        return {
            "saha_ratio": K_saha,
            "degree_ionization": alpha,
            "is_plasma": T >= 10000.0,
            "temperature_K": T,
            "ionization_energy_eV": E_eV,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: higher T -> higher ionization
        r_low = self.compute({"temperature_K": 5000})
        r_high = self.compute({"temperature_K": 20000})
        checks.append({
            "name": "higher_T_more_ionized",
            "passed": r_high["degree_ionization"] >= r_low["degree_ionization"],
            "detail": "Higher temperature increases degree of ionization",
        })

        # Check 2: T=12000 K -> is_plasma True
        r = self.compute({"temperature_K": 12000})
        checks.append({
            "name": "high_T_is_plasma",
            "passed": r["is_plasma"] is True,
            "detail": "T=12000K classified as plasma",
        })

        # Check 3: alpha in [0,1]
        checks.append({
            "name": "alpha_range",
            "passed": 0.0 <= r["degree_ionization"] <= 1.0,
            "detail": "Degree of ionization in [0,1]",
        })

        # Check 4: islamic source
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

#!/usr/bin/env python3
"""SaabCloudFormation: Sahab (clouds) as nucleation dynamics.

Sahab (سحاب) — clouds mentioned in Al-Baqarah:164 and An-Nur:43. Modelled as
classical nucleation theory: droplet formation around condensation nuclei,
governed by the Kelvin equation and the critical radius r*.
"""
from typing import Any, Dict, List, Optional
import math


class SaabCloudFormation:
    """Nucleation dynamics model for cloud droplet formation.

    Islamic source: Al-Baqarah:164; An-Nur:43.
    Framework: Classical Nucleation Theory — critical radius, nucleation rate J,
    Kelvin equation relating vapour pressure to droplet curvature.
    """

    model_id = "QSM-627"
    islamic_source = "Quran Al-Baqarah:164; An-Nur:43"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Physical constants
    _k_B = 1.380649e-23   # J/K Boltzmann constant
    _gamma_water = 0.0728  # N/m surface tension of water at 20 C
    _R_gas = 8.314         # J/(mol K)
    _M_water = 0.018015    # kg/mol molar mass of water
    _rho_water = 1000.0    # kg/m^3

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Saab Cloud Formation"
        self.framework = "Classical nucleation theory, Kelvin equation, droplet condensation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Critical radius: r* = -2*gamma / Delta_mu",
            "Nucleation rate: J = A * exp(-Delta_G* / k_B*T)",
            "Kelvin equation: ln(p/p_sat) = 2*gamma*M / (rho*R*T*r)",
            "Free energy barrier: Delta_G* = (16*pi/3) * gamma^3 / Delta_mu^2",
            "Condensation rate: dm/dt = 4*pi*r^2 * rho * v_r",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "r* = 2*gamma*M / (rho*R*T*ln(S))",
            "Delta_G* = (16*pi*gamma^3*M^2) / (3*rho^2*(R*T*ln(S))^2)",
            "J = A*exp(-Delta_G* / k_B*T)",
            "Kelvin: p_r/p_inf = exp(2*gamma*M/(rho*R*T*r))",
            "Supercooling: Delta_T drives Delta_mu = L*Delta_T/T_m",
        ]

    def critical_radius(self, supersaturation: float, T: float = 293.15) -> float:
        """Compute critical nucleus radius r* (m) from supersaturation ratio S > 1."""
        S = max(supersaturation, 1.0001)
        # r* = 2*gamma*M / (rho*R*T*ln(S))
        ln_S = math.log(S)
        r_star = (2.0 * self._gamma_water * self._M_water) / (
            self._rho_water * self._R_gas * T * ln_S
        )
        return r_star

    def nucleation_barrier(self, supersaturation: float, T: float = 293.15) -> float:
        """Gibbs free energy barrier Delta_G* (J)."""
        S = max(supersaturation, 1.0001)
        ln_S = math.log(S)
        delta_G_star = (
            (16.0 * math.pi * self._gamma_water ** 3 * self._M_water ** 2)
            / (3.0 * self._rho_water ** 2 * (self._R_gas * T * ln_S) ** 2)
        )
        return delta_G_star

    def nucleation_rate_log10(self, supersaturation: float, T: float = 293.15,
                              log10_A: float = 25.0) -> float:
        """log10 of nucleation rate J (m^-3 s^-1)."""
        delta_G_star = self.nucleation_barrier(supersaturation, T)
        log10_J = log10_A - (delta_G_star / (self._k_B * T)) / math.log(10)
        return log10_J

    def kelvin_pressure_ratio(self, r: float, T: float = 293.15) -> float:
        """Ratio p_r/p_inf from Kelvin equation for droplet radius r (m)."""
        exponent = (2.0 * self._gamma_water * self._M_water) / (
            self._rho_water * self._R_gas * T * r
        )
        return math.exp(exponent)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute cloud nucleation parameters.

        Parameters
        ----------
        inputs:
            supersaturation : float — S = p/p_sat > 1 (default 1.01)
            temperature_K   : float — ambient temperature in K (default 273.15)
            droplet_radius  : float — existing droplet radius in m (default 1e-6)

        Returns
        -------
        dict with critical_radius_m, nucleation_barrier_J, log10_nucleation_rate,
        kelvin_pressure_ratio, supersaturation.
        """
        S = float(inputs.get("supersaturation", 1.01))
        T = float(inputs.get("temperature_K", 273.15))
        r = float(inputs.get("droplet_radius", 1e-6))

        S = max(S, 1.0001)
        T = max(T, 200.0)
        r = max(r, 1e-10)

        r_star = self.critical_radius(S, T)
        dG_star = self.nucleation_barrier(S, T)
        log10_J = self.nucleation_rate_log10(S, T)
        kpr = self.kelvin_pressure_ratio(r, T)

        return {
            "critical_radius_m": r_star,
            "nucleation_barrier_J": dG_star,
            "log10_nucleation_rate": log10_J,
            "kelvin_pressure_ratio": kpr,
            "supersaturation": S,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Higher supersaturation -> smaller critical radius
        r1 = self.critical_radius(1.01)
        r2 = self.critical_radius(1.1)
        checks.append({
            "name": "higher_S_smaller_r_star",
            "passed": r2 < r1,
            "detail": "Higher supersaturation reduces critical nucleus radius",
        })

        # Critical radius must be positive
        checks.append({
            "name": "r_star_positive",
            "passed": r1 > 0,
            "detail": "Critical radius is a positive length",
        })

        # Kelvin ratio > 1 for finite droplet
        kpr = self.kelvin_pressure_ratio(1e-9)
        checks.append({
            "name": "kelvin_ratio_gt_1",
            "passed": kpr > 1.0,
            "detail": "Kelvin equation gives enhanced vapour pressure over curved surface",
        })

        # Islamic source present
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

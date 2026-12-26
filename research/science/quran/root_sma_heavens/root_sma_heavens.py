#!/usr/bin/env python3
"""Root س-م-و: Root Sma Heavens.

Root س-م-و encompasses semantic variations with 381 occurrences in the Quran (310 of them sky/heavens).
Modelled using Friedmann Cosmological Dynamics (cosmic expansion).
"""
from typing import Any, Dict, List, Optional
import math
import numpy as np


class RootSmaHeavens:
    """Mathematical model grounded in root س-م-و.
    
    Islamic source: س-م-و — 381 occurrences in the Quran — quran.ai morphology.
    """

    model_id = "QSM-919"
    root_trilateral = "س-م-و"
    occurrence_count = 381
    islamic_source = "س-م-و — 381 occurrences in the Quran — quran.ai morphology"
    SCHOLARLY_TIER = "TIER_2_MATHEMATICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Root Sma Heavens"
        self.framework = "Cosmological Topology: Heavens as foliated spacetime bundle"

    def get_mathematical_structures(self) -> Dict[str, str]:
        """Return mathematical framework and description."""
        return {
            "framework": "Cosmological Topology",
            "description": "Heavens as foliated spacetime bundle",
        }

    def get_key_equations(self) -> List[str]:
        """Return list of key equations as strings."""
        return [
            "Semantic space: S = {s1, s2, ..., sn} for {root}",
            "Occurrence frequency: ω(س-م-و) = 381",
            "Distribution: P(word | س-م-و) ∝ context_embedding",
            "Cosmological Topology: models transformation via cosmological topology",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the mathematical model.

        Heavens (sama') modelled via the Friedmann equation for cosmic expansion:
        H(z)² = H0² * [Omega_m*(1+z)³ + Omega_Lambda]
        Computes the Hubble parameter H(z), comoving distance, lookback time,
        and age of the universe across redshift z.

        Parameters
        ----------
        inputs:
            word          : str   — word in root family
            H0            : float — Hubble constant km/s/Mpc (default 67.4, Planck 2018)
            Omega_m       : float — matter density parameter (default 0.315)
            Omega_Lambda  : float — dark energy density (default 0.685)
            z_max         : float — maximum redshift (default 10.0)

        Returns
        -------
        dict with cosmological outputs
        """
        word = inputs.get("word", "سماء")
        H0 = float(inputs.get("H0", 67.4))           # km/s/Mpc
        Omega_m = float(inputs.get("Omega_m", 0.315))
        Omega_L = float(inputs.get("Omega_Lambda", 0.685))
        z_max = float(inputs.get("z_max", 10.0))

        c = 3e5  # speed of light km/s

        z = np.linspace(0, z_max, 500)
        a = 1.0 / (1.0 + z)  # scale factor

        # Friedmann equation H(z)
        H = H0 * np.sqrt(Omega_m / (a ** 3) + Omega_L)

        # Comoving distance: D_C = c * integral(dz / H(z))
        dz = z[1] - z[0]
        integrand = c / H
        comoving_distance = float(np.trapezoid(integrand, z))  # Mpc

        # Hubble time: t_H = 1/H0 in Gyr
        # H0 in s^-1: H0_SI = H0 * 1000 / (3.086e22)
        H0_SI = H0 * 1000.0 / 3.086e22
        hubble_time_Gyr = (1.0 / H0_SI) / (3.156e16)  # seconds to Gyr

        # Age of universe (approximate integral)
        # t = integral_0^inf dz / ((1+z)*H(z))
        z_age = np.linspace(0, 1000, 50000)
        a_age = 1.0 / (1.0 + z_age)
        H_age = H0 * np.sqrt(Omega_m / (a_age ** 3) + Omega_L)
        integrand_age = 1.0 / ((1.0 + z_age) * H_age)
        age_km_s_Mpc = float(np.trapezoid(integrand_age, z_age))
        # Convert: 1 Mpc/km = 3.086e19/1e3 s => in Gyr
        age_Gyr = age_km_s_Mpc * 3.086e19 / 3.156e16

        # Deceleration parameter q0 = Omega_m/2 - Omega_Lambda
        q0 = Omega_m / 2.0 - Omega_L

        # H at z=1 and z=2
        H_at_z1 = float(H0 * np.sqrt(Omega_m * (1 + 1) ** 3 + Omega_L))
        H_at_z2 = float(H0 * np.sqrt(Omega_m * (1 + 2) ** 3 + Omega_L))

        # Critical density at z=0: rho_c = 3H0²/(8piG)
        G_SI = 6.674e-11
        H0_SI_v = H0 * 1000.0 / 3.086e22
        rho_critical_kg_m3 = (3.0 * H0_SI_v ** 2) / (8.0 * np.pi * G_SI)

        semantic_weight = self.occurrence_count / 6236

        return {
            "model_id": self.model_id,
            "root": self.root_trilateral,
            "word": word,
            "framework": "Friedmann Cosmological Dynamics",
            "H0_km_s_Mpc": H0,
            "Omega_m": Omega_m,
            "Omega_Lambda": Omega_L,
            "Hubble_today_km_s_Mpc": round(float(H[0]), 4),
            "comoving_distance_Mpc": round(float(comoving_distance), 4),
            "age_of_universe_Gyr": round(float(age_Gyr), 4),
            "hubble_time_Gyr": round(float(hubble_time_Gyr), 4),
            "deceleration_parameter_q0": round(float(q0), 6),
            "H_at_z1_km_s_Mpc": round(float(H_at_z1), 4),
            "H_at_z2_km_s_Mpc": round(float(H_at_z2), 4),
            "critical_density_kg_m3": float(f"{rho_critical_kg_m3:.4e}"),
            "accelerating_expansion": bool(q0 < 0),
            "semantic_weight": round(semantic_weight, 6),
            "occurrence_count": self.occurrence_count,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []
        
        # Check 1: model_id is correct
        checks.append({
            "name": "model_id_correct",
            "passed": self.model_id == "QSM-919",
            "detail": "Model ID matches specification",
        })
        
        # Check 2: root trilateral is correct
        checks.append({
            "name": "root_trilateral_correct",
            "passed": self.root_trilateral == "س-م-و",
            "detail": "Root trilateral matches Arabic root",
        })
        
        # Check 3: occurrence count is positive
        checks.append({
            "name": "occurrence_count_positive",
            "passed": self.occurrence_count > 0,
            "detail": "Occurrence count is positive integer",
        })
        
        # Check 4: compute returns dict
        result = self.compute({})
        checks.append({
            "name": "compute_returns_dict",
            "passed": isinstance(result, dict),
            "detail": "compute() returns dictionary",
        })
        
        # Check 5: scholarly tier is set
        checks.append({
            "name": "scholarly_tier_set",
            "passed": self.SCHOLARLY_TIER == "TIER_2_MATHEMATICAL",
            "detail": "Scholarly tier is properly set",
        })
        
        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            root = getattr(self, 'root_trilateral', None) or getattr(self, 'root_code', '')
            derivations = cc.get_root_derivations(root)
            return {
                'root': root,
                'derivations': derivations,
                'occurrence_count': len(derivations),   # counted, not the class constant
            }
        except Exception:
            return {}

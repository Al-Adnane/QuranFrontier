#!/usr/bin/env python3
"""AlLaylDarkEnergy: Dark energy cosmology and accelerating expansion.

Al-Layl (الليل) is the night that covers all (Quran 92:1). Dark energy — the
mysterious component driving cosmic acceleration — is invisible like the night,
yet its influence covers the universe. This module computes the Hubble expansion
rate including dark energy contributions.
"""
from typing import Any, Dict, List, Optional
import math


class AlLaylDarkEnergy:
    """Dark energy cosmology model grounded in the ΛCDM expansion equations.

    Islamic source: Quran 92:1, "By the night when it covers".
    Dark energy (cosmological constant Λ) permeates the universe invisibly,
    driving accelerating expansion — mirroring how darkness covers all things.
    """

    model_id = "QSM-392"
    islamic_source = "Quran 92:1, 'By the night when it covers'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Layl Dark Energy"
        self.framework = "Dark energy cosmology, accelerating expansion"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Friedmann equation: H²(z) = H₀²[Ω_m(1+z)³ + Ω_Λ]",
            "Hubble parameter: H(z) in km/s/Mpc",
            "Dark energy density: Ω_Λ = 1 - Ω_m (flat universe)",
            "Redshift z: cosmological observable, z=0 is today",
            "Deceleration parameter: q = Ω_m/2 - Ω_Λ",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H²(z) = H₀²[Ω_m(1+z)³ + Ω_Λ]",
            "dark_energy_fraction = Ω_Λ·H₀²/H²(0)",
            "acceleration = d²a/dt² > 0 when Ω_Λ > Ω_m/2",
            "layl_score = tanh(Ω_Λ)",
            "E(z) = H(z)/H0 = sqrt(Ω_m(1+z)³ + Ω_Λ)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Hubble expansion rates including dark energy.

        Parameters
        ----------
        inputs:
            Omega_Lambda : float       — dark energy density parameter (default 0.7).
            Omega_matter : float       — matter density parameter (default 0.3).
            H0           : float       — Hubble constant in km/s/Mpc (default 70.0).
            z_values     : List[float] — redshift values (default [0,0.5,1,2]).

        Returns
        -------
        dict with keys: expansion_rates, dark_energy_fraction, acceleration, layl_score.
        """
        Omega_L = float(inputs.get("Omega_Lambda", 0.7))
        Omega_m = float(inputs.get("Omega_matter", 0.3))
        H0 = float(inputs.get("H0", 70.0))
        z_values = inputs.get("z_values", [0.0, 0.5, 1.0, 2.0])

        # Compute H(z) for each redshift
        expansion_rates = []
        for z in z_values:
            z_f = float(z)
            E2 = Omega_m * (1 + z_f) ** 3 + Omega_L
            E2 = max(E2, 0.0)
            H_z = H0 * math.sqrt(E2)
            expansion_rates.append(round(H_z, 4))

        # Dark energy fraction at z=0
        E2_0 = Omega_m + Omega_L
        dark_energy_fraction = Omega_L / E2_0 if E2_0 > 0 else 0.0

        # Acceleration: positive when Ω_Λ > Ω_m/2
        acceleration = Omega_L - Omega_m / 2.0

        layl_score = math.tanh(Omega_L)
        layl_score = max(0.0, min(1.0, layl_score))

        return {
            "expansion_rates": expansion_rates,
            "dark_energy_fraction": round(dark_energy_fraction, 6),
            "acceleration": round(acceleration, 6),
            "layl_score": round(layl_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"Omega_Lambda": 0.7, "Omega_matter": 0.3, "H0": 70.0,
                          "z_values": [0.0, 1.0]})
        checks.append({
            "name": "h0_at_z0",
            "passed": abs(r["expansion_rates"][0] - 70.0) < 0.01,
            "detail": "H(z=0) = H0 when Ω_m + Ω_Λ = 1",
        })
        checks.append({
            "name": "expansion_increases_with_z",
            "passed": r["expansion_rates"][1] > r["expansion_rates"][0],
            "detail": "Expansion rate increases at higher redshift (matter domination)",
        })
        checks.append({
            "name": "acceleration_positive",
            "passed": r["acceleration"] > 0,
            "detail": "Universe accelerates when Ω_Λ > Ω_m/2",
        })
        checks.append({
            "name": "layl_score_range",
            "passed": 0.0 <= r["layl_score"] <= 1.0,
            "detail": "Layl score in [0,1]",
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

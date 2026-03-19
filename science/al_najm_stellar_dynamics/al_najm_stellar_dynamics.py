#!/usr/bin/env python3
"""AlNajmStellarDynamics: Stellar evolution inspired by Surah Al-Najm.

Surah Al-Najm (53:1) opens: 'By the star (an-Najm) when it sets' — a divine
oath by the star. This module implements main-sequence stellar evolution scaling
laws: mass-luminosity (L ∝ M⁴), mass-radius (R ∝ M^0.8), mass-temperature
(T ∝ M^0.5), and main-sequence lifetime (τ ∝ M^{-2.5}), placing each star
on the Hertzsprung-Russell diagram.
"""
from typing import Any, Dict, List, Optional
import math


# Solar reference values
_L_SUN = 3.828e26   # W
_R_SUN = 6.957e8    # m
_T_SUN = 5778.0     # K
_TAU_SUN = 10.0     # Gyr (main sequence lifetime of the Sun)


class AlNajmStellarDynamics:
    """Main-sequence stellar dynamics via mass scaling laws.

    Islamic source: Quran 53:1, 'By the star when it sets'.
    """

    model_id = "QSM-353"
    islamic_source = "Quran 53:1 ('By the star when it sets')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al Najm Stellar Dynamics"
        self.framework = "Stellar dynamics, main sequence evolution, Hertzsprung-Russell diagram"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Mass-luminosity: L ∝ M^4  (L/L_sun = (M/M_sun)^4)",
            "Mass-radius: R ∝ M^0.8  (R/R_sun = (M/M_sun)^0.8)",
            "Mass-temperature: T ∝ M^0.5  (T/T_sun = (M/M_sun)^0.5)",
            "Main-sequence lifetime: τ ∝ M^{-2.5}  (τ = τ_sun * (M/M_sun)^{-2.5})",
            "Najm score: tanh(luminosity / (L_sun + 1))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "L/L_sun = (M/M_sun)^4",
            "R/R_sun = (M/M_sun)^0.8",
            "T/T_sun = (M/M_sun)^0.5",
            "τ/τ_sun = (M/M_sun)^{-2.5}",
            "najm_score = tanh(log10(L/L_sun + 1) / 10)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate stellar properties from mass via scaling laws.

        Parameters
        ----------
        inputs:
            stellar_mass : float — stellar mass in solar masses.

        Returns
        -------
        dict with keys: luminosity, radius, temperature, lifetime_gyr, najm_score.
        """
        M: float = float(inputs.get("stellar_mass", 1.0))
        M = max(0.08, M)  # Minimum mass for hydrogen fusion (brown dwarf limit)

        # Scaling laws (solar units then converted)
        luminosity_solar = M ** 4.0
        radius_solar = M ** 0.8
        temperature_solar = M ** 0.5
        lifetime_gyr = _TAU_SUN * (M ** (-2.5))

        # Absolute values
        luminosity = luminosity_solar * _L_SUN
        radius = radius_solar * _R_SUN
        temperature = temperature_solar * _T_SUN

        # Najm score (log-scale normalised)
        log_L_ratio = math.log10(luminosity_solar + 1.0)
        najm_score = math.tanh(log_L_ratio / 10.0)

        return {
            "luminosity": luminosity,
            "radius": radius,
            "temperature": temperature,
            "lifetime_gyr": lifetime_gyr,
            "najm_score": najm_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_sun = self.compute({"stellar_mass": 1.0})
        r_massive = self.compute({"stellar_mass": 10.0})

        checks.append({
            "name": "solar_luminosity_correct",
            "passed": abs(r_sun["luminosity"] - _L_SUN) < 1.0,
            "detail": "1 solar mass gives solar luminosity",
        })
        checks.append({
            "name": "massive_star_brighter",
            "passed": r_massive["luminosity"] > r_sun["luminosity"],
            "detail": "More massive star is more luminous",
        })
        checks.append({
            "name": "massive_star_shorter_lifetime",
            "passed": r_massive["lifetime_gyr"] < r_sun["lifetime_gyr"],
            "detail": "Massive stars have shorter main-sequence lifetimes",
        })
        checks.append({
            "name": "najm_score_range",
            "passed": 0.0 <= r_sun["najm_score"] <= 1.0,
            "detail": "Najm score in [0, 1]",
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

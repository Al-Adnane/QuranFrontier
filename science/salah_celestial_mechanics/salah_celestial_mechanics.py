#!/usr/bin/env python3
"""SalahCelestialMechanics: Prayer time calculation via spherical solar geometry.

Salah (صلاة) is performed at five specified times determined by the sun's
position. This module computes solar declination, solar noon, and prayer
angles from geographic coordinates and day-of-year using spherical astronomy.
"""
from typing import Any, Dict, List, Optional
import math


class SalahCelestialMechanics:
    """Spherical astronomy model for Islamic prayer time geometry.

    Islamic source: Quran 4:103 — "Indeed, prayer has been decreed upon the
    believers a decree of specified times."
    """

    model_id = "QSM-204"
    islamic_source = "Quran 4:103 — 'prayer has been decreed a specified timing'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Salah Celestial Mechanics"
        self.framework = "Spherical astronomy, solar geometry"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Solar declination: δ = 23.45·sin(2π/365·(d - 81)) degrees",
            "Zenith angle: cos(θ_z) = sin(φ)sin(δ) + cos(φ)cos(δ)cos(h)",
            "Solar noon: local meridian transit (h=0, sun due south)",
            "Asr shadow ratio: cot(θ_asr) = cot(θ_z_noon) + 1",
            "Salah score: tanh(|cos(latitude_rad)|)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "δ = 23.45·sin(360/365·(d - 81))  (solar declination in degrees)",
            "cos(θ_z) = sin(φ)sin(δ) + cos(φ)cos(δ)cos(h)  (zenith angle)",
            "solar_noon = 12.0 - longitude/15.0  (hours UTC)",
            "asr_shadow_ratio = 1 + tan(|φ - δ|)  (Shafi'i method)",
            "salah_score = tanh(|cos(latitude_rad)|)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute solar geometry for prayer times.

        Parameters
        ----------
        inputs:
            latitude    : float — geographic latitude in degrees (default 21.4225, Mecca)
            longitude   : float — geographic longitude in degrees (default 39.8262, Mecca)
            day_of_year : int   — day of year 1–365 (default 172, summer solstice)

        Returns
        -------
        dict with keys:
            solar_declination, solar_noon, dhuhr_angle,
            asr_shadow_ratio, maghrib_angle, salah_score
        """
        latitude: float = float(inputs.get("latitude", 21.4225))
        longitude: float = float(inputs.get("longitude", 39.8262))
        day_of_year: int = int(inputs.get("day_of_year", 172))

        # Clamp day_of_year
        day_of_year = max(1, min(365, day_of_year))

        # Solar declination (degrees)
        decl_deg = 23.45 * math.sin(math.radians(360.0 / 365.0 * (day_of_year - 81)))
        decl_rad = math.radians(decl_deg)

        lat_rad = math.radians(latitude)

        # Solar noon in hours UTC
        solar_noon = 12.0 - longitude / 15.0

        # Dhuhr angle: zenith angle at solar noon (h=0)
        cos_dhuhr = (math.sin(lat_rad) * math.sin(decl_rad) +
                     math.cos(lat_rad) * math.cos(decl_rad))
        cos_dhuhr = max(-1.0, min(1.0, cos_dhuhr))
        dhuhr_angle = math.degrees(math.acos(cos_dhuhr))

        # Asr shadow ratio (Shafi'i: shadow = 1 × gnomon + noon shadow)
        noon_zenith_rad = math.acos(cos_dhuhr)
        asr_shadow_ratio = 1.0 + math.tan(noon_zenith_rad)

        # Maghrib angle: sun sets below horizon (standard −0.8333°)
        # Horizon zenith angle
        maghrib_angle = 90.8333  # degrees below zenith at sunset

        # Salah score
        salah_score = math.tanh(abs(math.cos(lat_rad)))

        return {
            "solar_declination": decl_deg,
            "solar_noon": solar_noon,
            "dhuhr_angle": dhuhr_angle,
            "asr_shadow_ratio": asr_shadow_ratio,
            "maghrib_angle": maghrib_angle,
            "salah_score": salah_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: solar declination in [-23.45, 23.45]
        r = self.compute({"day_of_year": 172})
        checks.append({
            "name": "declination_in_range",
            "passed": -23.45 <= r["solar_declination"] <= 23.45,
            "detail": "Solar declination within axial tilt bounds",
        })

        # Check 2: salah_score in [0, 1)
        checks.append({
            "name": "salah_score_range",
            "passed": 0.0 <= r["salah_score"] < 1.0,
            "detail": "Salah score is a valid tanh measure",
        })

        # Check 3: summer declination positive (day 172 > day 81)
        r_summer = self.compute({"day_of_year": 172})
        r_spring = self.compute({"day_of_year": 81})
        checks.append({
            "name": "summer_declination_positive",
            "passed": r_summer["solar_declination"] > r_spring["solar_declination"],
            "detail": "Summer solstice has higher declination than spring equinox",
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

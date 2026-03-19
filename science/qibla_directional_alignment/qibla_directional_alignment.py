#!/usr/bin/env python3
"""Qibla Directional Alignment Module (QSM-083).

Models the Qibla (direction to the Kaaba in Mecca) as a geodesic alignment
problem on the sphere S². Quran 2:144 commands turning one's face towards
the Masjid al-Haram (fa-walli wajhaka shatral-masjid al-haram). This module
computes the great-circle bearing and distance using spherical geometry.
"""
from typing import Any, Dict, List, Optional
import math


# Coordinates of the Kaaba, Mecca (WGS-84)
MECCA_LAT_DEG = 21.4225
MECCA_LON_DEG = 39.8262

# Earth mean radius in km
EARTH_RADIUS_KM = 6371.0


class QiblaDirectionalAlignment:
    """Geodesic alignment model for the Qibla direction on S².

    Uses the Haversine formula for great-circle distance and the spherical
    bearing formula to compute the exact Qibla direction from any point
    on Earth's surface. Implements the geodesic on the 2-sphere.
    """

    model_id = "QSM-083"
    islamic_source = (
        "Quran 2:144 (fa-walli wajhaka shatral-masjid al-haram — turn your face "
        "toward the Sacred Mosque); "
        "Quran 2:149-150 (from wherever you go, turn your face toward it); "
        "Ibn Rushd, Bidayat al-Mujtahid (on determining qibla direction)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.mecca_lat = math.radians(self.config.get("mecca_lat_deg", MECCA_LAT_DEG))
        self.mecca_lon = math.radians(self.config.get("mecca_lon_deg", MECCA_LON_DEG))
        self.earth_radius_km = self.config.get("earth_radius_km", EARTH_RADIUS_KM)

    # ------------------------------------------------------------------
    # Introspective helpers
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "S² — 2-sphere as the model of Earth's surface",
            "Great circle (geodesic on S²)",
            "Haversine formula for spherical distance",
            "Spherical bearing formula (inverse geodesic problem)",
            "Riemannian metric on S² (round metric)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Haversine: a = sin²(Δφ/2) + cos φ₁ cos φ₂ sin²(Δλ/2)",
            "Distance: d = 2R arcsin(sqrt(a))",
            "Bearing: θ = atan2(sin(Δλ)cos(φ₂), cos(φ₁)sin(φ₂) - sin(φ₁)cos(φ₂)cos(Δλ))",
            "Alignment precision: P = 1 / (1 + d/d_max)",
            "Normalised bearing: θ_N = (θ + 2π) mod 2π",
        ]

    # ------------------------------------------------------------------
    # Spherical geometry
    # ------------------------------------------------------------------

    def _haversine_distance_km(self, lat1: float, lon1: float,
                                lat2: float, lon2: float) -> float:
        """Compute great-circle distance in km using the Haversine formula.

        Parameters are in radians.
        """
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        c = 2.0 * math.asin(math.sqrt(max(0.0, min(1.0, a))))
        return self.earth_radius_km * c

    def _bearing_rad(self, lat1: float, lon1: float,
                     lat2: float, lon2: float) -> float:
        """Compute initial bearing from point 1 to point 2 (in radians).

        Returns a value in [0, 2π) measured clockwise from North.
        """
        dlon = lon2 - lon1
        x = math.sin(dlon) * math.cos(lat2)
        y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
        bearing = math.atan2(x, y)
        return (bearing + 2.0 * math.pi) % (2.0 * math.pi)

    def compute(self, inputs: Dict) -> Dict:
        """Compute Qibla direction and distance from a given location.

        Parameters
        ----------
        inputs : dict
            'latitude'  : float — observer latitude in degrees (N positive)
            'longitude' : float — observer longitude in degrees (E positive)

        Returns
        -------
        dict
            'qibla_angle' : float
                Degrees from North (clockwise) to the Qibla direction.
            'great_circle_distance_km' : float
                Great-circle distance from observer to Mecca in km.
            'alignment_precision' : float in (0, 1]
                Precision measure (1 at Mecca, decreasing with distance).
        """
        lat_deg = float(inputs.get("latitude", 0.0))
        lon_deg = float(inputs.get("longitude", 0.0))

        lat1 = math.radians(lat_deg)
        lon1 = math.radians(lon_deg)

        distance_km = self._haversine_distance_km(lat1, lon1, self.mecca_lat, self.mecca_lon)
        bearing_rad = self._bearing_rad(lat1, lon1, self.mecca_lat, self.mecca_lon)
        bearing_deg = math.degrees(bearing_rad)

        # Alignment precision: 1 at origin (Mecca), decays with distance
        # Use half-circumference as normalising scale
        max_distance_km = math.pi * self.earth_radius_km
        alignment_precision = 1.0 / (1.0 + distance_km / max_distance_km)

        return {
            "qibla_angle": bearing_deg,
            "great_circle_distance_km": distance_km,
            "alignment_precision": alignment_precision,
        }

    def verify(self) -> Dict:
        """Verify internal consistency of the model."""
        checks = []

        # From Mecca itself: distance should be ~0
        result_mecca = self.compute({"latitude": MECCA_LAT_DEG, "longitude": MECCA_LON_DEG})
        checks.append(result_mecca["great_circle_distance_km"] < 1e-6)

        # From London (~51.5°N, 0°W): Qibla should be roughly SE (100-120°)
        result_london = self.compute({"latitude": 51.5074, "longitude": -0.1278})
        checks.append(90.0 <= result_london["qibla_angle"] <= 135.0)

        # Distance London-Mecca should be ~4500-5000 km
        checks.append(4000.0 <= result_london["great_circle_distance_km"] <= 5500.0)

        # Alignment precision between 0 and 1
        checks.append(0.0 < result_london["alignment_precision"] <= 1.0)

        # From New York (~40.7°N, -74°W): Qibla should point NE (30-70°)
        result_ny = self.compute({"latitude": 40.7128, "longitude": -74.0060})
        checks.append(30.0 <= result_ny["qibla_angle"] <= 80.0)

        # Bearing always in [0, 360)
        checks.append(0.0 <= result_london["qibla_angle"] < 360.0)
        checks.append(0.0 <= result_ny["qibla_angle"] < 360.0)

        return {
            "valid": all(checks),
            "checks": [
                "distance_zero_at_mecca",
                "london_qibla_roughly_southeast",
                "london_distance_4000_5500_km",
                "alignment_precision_in_0_1",
                "new_york_qibla_roughly_northeast",
                "london_bearing_in_0_360",
                "ny_bearing_in_0_360",
            ],
            "passed": sum(checks),
            "total": len(checks),
        }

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

#!/usr/bin/env python3
"""AlIsraGeodesicJourney: Great circle geodesic model of the Night Journey.

Quran 17:1 describes the Isra — the miraculous night journey of the Prophet
(peace be upon him) from Al-Masjid Al-Haram (Mecca) to Al-Masjid Al-Aqsa
(Jerusalem). This is modelled as a geodesic (great circle) on the spherical
Earth, computing the Haversine distance, bearing, and midpoint.
"""
from typing import Any, Dict, List, Optional
import math


class AlIsraGeodesicJourney:
    """Geodesic great circle model for the Night Journey.

    Islamic source: Quran 17:1, "Glory be to Him who took His servant by night
    from Al-Masjid Al-Haram to Al-Masjid Al-Aqsa".
    """

    model_id = "QSM-317"
    islamic_source = ("Quran 17:1, 'Glory be to Him who took His servant by night "
                      "from Al-Masjid Al-Haram to Al-Masjid Al-Aqsa'")
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    EARTH_RADIUS_KM = 6371.0

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Isra Geodesic Journey"
        self.framework = "Geodesic on sphere, Haversine great circle distance"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Sphere S^2: surface of radius R = 6371 km",
            "Haversine formula: d = 2R*arcsin(sqrt(hav(Δφ) + cos(φ1)*cos(φ2)*hav(Δλ)))",
            "Haversine: hav(θ) = sin^2(θ/2)",
            "Initial bearing: θ = atan2(sin(Δλ)cos(φ2), cos(φ1)sin(φ2)-sin(φ1)cos(φ2)cos(Δλ))",
            "Midpoint: spherical interpolation at t=0.5 along great circle",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "a = sin^2(Δφ/2) + cos(φ1)*cos(φ2)*sin^2(Δλ/2)",
            "d = 2*R*arcsin(sqrt(a))  (Haversine distance)",
            "bearing = atan2(sin(Δλ)*cos(φ2), cos(φ1)*sin(φ2) - sin(φ1)*cos(φ2)*cos(Δλ))",
            "isra_score = exp(-distance_km / 10000)",
        ]

    def _haversine(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Compute great circle distance in km using Haversine formula."""
        R = self.EARTH_RADIUS_KM
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)

        a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
        c = 2.0 * math.asin(math.sqrt(max(0.0, min(1.0, a))))
        return R * c

    def _bearing(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Compute initial bearing in degrees (0-360)."""
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dlambda = math.radians(lon2 - lon1)

        y = math.sin(dlambda) * math.cos(phi2)
        x = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(dlambda)
        bearing = math.degrees(math.atan2(y, x))
        return (bearing + 360.0) % 360.0

    def _midpoint(self, lat1: float, lon1: float, lat2: float, lon2: float) -> List[float]:
        """Compute spherical midpoint of great circle."""
        phi1 = math.radians(lat1)
        lam1 = math.radians(lon1)
        phi2 = math.radians(lat2)
        lam2 = math.radians(lon2)

        Bx = math.cos(phi2) * math.cos(lam2 - lam1)
        By = math.cos(phi2) * math.sin(lam2 - lam1)

        phi_mid = math.atan2(
            math.sin(phi1) + math.sin(phi2),
            math.sqrt((math.cos(phi1) + Bx) ** 2 + By ** 2)
        )
        lam_mid = lam1 + math.atan2(By, math.cos(phi1) + Bx)

        return [math.degrees(phi_mid), math.degrees(lam_mid)]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute great circle geodesic between two points.

        Parameters
        ----------
        inputs:
            lat1: float — latitude of start point (default 21.4225, Mecca).
            lon1: float — longitude of start point (default 39.8262).
            lat2: float — latitude of end point (default 31.7767, Jerusalem).
            lon2: float — longitude of end point (default 35.2345).

        Returns
        -------
        dict with keys:
            distance_km: float — great circle distance in km.
            bearing    : float — initial bearing in degrees (0-360).
            midpoint   : list  — [lat, lon] of great circle midpoint.
            isra_score : float — normalised journey measure [0,1].
        """
        # Default: Mecca → Jerusalem (Isra route)
        lat1: float = float(inputs.get("lat1", 21.4225))
        lon1: float = float(inputs.get("lon1", 39.8262))
        lat2: float = float(inputs.get("lat2", 31.7767))
        lon2: float = float(inputs.get("lon2", 35.2345))

        distance_km = self._haversine(lat1, lon1, lat2, lon2)
        bearing = self._bearing(lat1, lon1, lat2, lon2)
        midpoint = self._midpoint(lat1, lon1, lat2, lon2)

        # isra_score: closer distances score higher (miraculous brevity)
        isra_score = math.exp(-distance_km / 10000.0)

        return {
            "distance_km": distance_km,
            "bearing": bearing,
            "midpoint": midpoint,
            "isra_score": isra_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Mecca to Jerusalem
        r = self.compute({
            "lat1": 21.4225, "lon1": 39.8262,
            "lat2": 31.7767, "lon2": 35.2345,
        })

        checks.append({
            "name": "mecca_to_jerusalem_distance",
            "passed": 1000.0 < r["distance_km"] < 2000.0,
            "detail": "Mecca-Jerusalem distance ~1400km",
        })
        checks.append({
            "name": "bearing_valid",
            "passed": 0.0 <= r["bearing"] < 360.0,
            "detail": "Bearing is in [0,360)",
        })
        checks.append({
            "name": "midpoint_valid_coords",
            "passed": -90.0 <= r["midpoint"][0] <= 90.0 and -180.0 <= r["midpoint"][1] <= 180.0,
            "detail": "Midpoint has valid lat/lon",
        })
        checks.append({
            "name": "isra_score_range",
            "passed": 0.0 < r["isra_score"] <= 1.0,
            "detail": "Isra score is in (0,1]",
        })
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

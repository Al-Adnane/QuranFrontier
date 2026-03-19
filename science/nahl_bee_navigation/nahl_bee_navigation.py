#!/usr/bin/env python3
"""NahlBeeNavigation: Nahl (bee) waggle dance as vector communication.

Nahl (نحل) — bees mentioned in An-Nahl:68-69. The waggle dance encodes
distance (waggle duration) and direction (angle relative to sun) as a
precise vector communication system.
"""
from typing import Any, Dict, List, Optional
import math


class NahlBeeNavigation:
    """Waggle dance vector communication model for bee navigation.

    Islamic source: An-Nahl:68-69.
    Framework: Waggle dance encoding of distance and sun-referenced direction.
    """

    model_id = "QSM-632"
    islamic_source = "Quran An-Nahl:68-69"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Von Frisch calibration constants
    WAGGLE_SLOPE = 0.075    # ms per metre
    WAGGLE_INTERCEPT = -0.077  # ms offset

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Nahl Bee Navigation"
        self.framework = "Waggle dance encoding, sun-referenced direction, distance communication"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Waggle duration: t_w = 0.075 * d - 0.077  (ms/m)",
            "Direction angle: theta = sun_azimuth + 90 deg (from vertical)",
            "Decode distance: d = (t_w + 0.077) / 0.075",
            "Precision: sigma_d ~ 10% of distance",
            "Information: H = 0.5*log2(1 + (d/sigma_d)^2)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "t_waggle (ms) = 0.075 * d_metres - 0.077",
            "angle_from_vertical = food_direction - sun_azimuth",
            "d = (t_waggle + 0.077) / 0.075",
            "sigma_d / d ~ 0.10",
            "I = 0.5*log2(1 + SNR)",
        ]

    def waggle_duration_ms(self, distance_m: float) -> float:
        """Waggle run duration in ms for food source at distance_m."""
        return self.WAGGLE_SLOPE * distance_m + self.WAGGLE_INTERCEPT

    def decode_distance(self, waggle_ms: float) -> float:
        """Decode distance in metres from waggle duration in ms."""
        return (waggle_ms - self.WAGGLE_INTERCEPT) / self.WAGGLE_SLOPE

    def dance_angle_deg(self, food_azimuth_deg: float, sun_azimuth_deg: float) -> float:
        """Angle of waggle run from vertical (degrees)."""
        angle = food_azimuth_deg - sun_azimuth_deg
        # Normalise to [-180, 180]
        while angle > 180.0:
            angle -= 360.0
        while angle < -180.0:
            angle += 360.0
        return angle

    def navigation_precision(self, distance_m: float, sigma_fraction: float = 0.10) -> float:
        """Angular precision sigma_d (m) at given distance."""
        return sigma_fraction * distance_m

    def information_bits(self, distance_m: float, sigma_fraction: float = 0.10) -> float:
        """Shannon information in distance signal (bits)."""
        snr = (1.0 / max(sigma_fraction, 1e-9)) ** 2
        return 0.5 * math.log2(1.0 + snr)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute waggle dance encoding parameters.

        Parameters
        ----------
        inputs:
            distance_m        : float — distance to food source in m (default 500)
            food_azimuth_deg  : float — compass bearing to food (default 45)
            sun_azimuth_deg   : float — current sun azimuth (default 180)

        Returns
        -------
        dict with waggle_ms, decoded_distance_m, dance_angle_deg,
        precision_m, information_bits.
        """
        d = float(inputs.get("distance_m", 500.0))
        food_az = float(inputs.get("food_azimuth_deg", 45.0))
        sun_az = float(inputs.get("sun_azimuth_deg", 180.0))

        tw = self.waggle_duration_ms(d)
        d_decoded = self.decode_distance(tw)
        angle = self.dance_angle_deg(food_az, sun_az)
        precision = self.navigation_precision(d)
        info = self.information_bits(d)

        return {
            "waggle_ms": tw,
            "decoded_distance_m": d_decoded,
            "dance_angle_deg": angle,
            "precision_m": precision,
            "information_bits": info,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Encoding-decoding round trip
        d_orig = 800.0
        tw = self.waggle_duration_ms(d_orig)
        d_decoded = self.decode_distance(tw)
        checks.append({
            "name": "encode_decode_roundtrip",
            "passed": abs(d_decoded - d_orig) < 0.01,
            "detail": "Distance encodes and decodes accurately",
        })

        # Longer distance -> longer waggle
        tw1 = self.waggle_duration_ms(200.0)
        tw2 = self.waggle_duration_ms(1000.0)
        checks.append({
            "name": "longer_distance_longer_waggle",
            "passed": tw2 > tw1,
            "detail": "Waggle duration scales with distance",
        })

        # Dance angle in [-180, 180]
        angle = self.dance_angle_deg(30.0, 200.0)
        checks.append({
            "name": "angle_in_range",
            "passed": -180.0 <= angle <= 180.0,
            "detail": "Dance angle normalised to [-180, 180]",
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

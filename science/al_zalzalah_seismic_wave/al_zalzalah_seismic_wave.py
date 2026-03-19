#!/usr/bin/env python3
"""AlZalzalahSeismicWave: Seismic wave propagation and magnitude scaling.

Al-Zalzalah (الزلزلة) means the earthquake (Quran 99:1-2). This module models
seismic wave properties — peak ground acceleration, Modified Mercalli Intensity,
and seismic energy — as functions of magnitude, distance, and depth.
"""
from typing import Any, Dict, List, Optional
import math


class AlZalzalahSeismicWave:
    """Seismic wave model grounded in empirical attenuation relations.

    Islamic source: Quran 99:1-2, "When the earth is shaken with its final earthquake".
    Seismic attenuation: ground motion decays with distance from the hypocenter,
    scaled by magnitude — mirroring the overwhelming, all-shaking nature of
    Al-Zalzalah (the final earthquake).
    """

    model_id = "QSM-399"
    islamic_source = "Quran 99:1-2, 'When the earth is shaken with its final earthquake'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # PGA empirical constants (simplified Boore-Atkinson style)
    C1 = 0.01     # amplitude constant
    C2 = 1.5      # magnitude scaling
    C3 = 10.0     # near-source saturation distance (km)
    C4 = 1.5      # geometric spreading exponent

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Zalzalah Seismic Wave"
        self.framework = "Seismic wave propagation, Richter/moment magnitude"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Peak ground acceleration: PGA = c1·exp(c2·M)·(R+c3)^(-c4)",
            "Seismic energy: E = 10^(1.5M + 4.8) joules",
            "Modified Mercalli Intensity correlated with PGA",
            "Hypocentral distance: R_hypo = sqrt(dist² + depth²) km",
            "Richter magnitude M relates to seismic wave amplitude",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "E = 10^(1.5M + 4.8) joules",
            "PGA = c1·exp(c2·M)·(R+c3)^(-c4) in g",
            "R_hypo = sqrt(distance_km² + depth_km²)",
            "MMI ≈ 3.66·log10(PGA·981) - 1.66 (empirical)",
            "zalzalah_score = tanh(M / 5)",
        ]

    def _pga(self, M: float, R: float) -> float:
        """Peak ground acceleration in g."""
        return self.C1 * math.exp(self.C2 * M) * (R + self.C3) ** (-self.C4)

    def _mmi(self, pga_g: float) -> int:
        """Modified Mercalli Intensity from PGA (in g)."""
        pga_cm_s2 = pga_g * 981.0
        if pga_cm_s2 <= 0:
            return 1
        mmi = 3.66 * math.log10(pga_cm_s2) - 1.66
        return max(1, min(12, round(mmi)))

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute seismic wave parameters.

        Parameters
        ----------
        inputs:
            magnitude   : float — moment magnitude Mw (default 6.0).
            distance_km : float — epicentral distance in km (default 50.0).
            depth_km    : float — focal depth in km (default 10.0).

        Returns
        -------
        dict with keys: pga, intensity_mm, energy_joules, zalzalah_score.
        """
        M = float(inputs.get("magnitude", 6.0))
        dist = float(inputs.get("distance_km", 50.0))
        depth = float(inputs.get("depth_km", 10.0))

        if dist < 0:
            dist = 0.0
        if depth < 0:
            depth = 0.0

        # Hypocentral distance
        R_hypo = math.sqrt(dist ** 2 + depth ** 2)

        pga = self._pga(M, R_hypo)
        intensity_mm = self._mmi(pga)
        energy_joules = 10 ** (1.5 * M + 4.8)

        zalzalah_score = math.tanh(M / 5.0)
        zalzalah_score = max(0.0, min(1.0, zalzalah_score))

        return {
            "pga": round(pga, 8),
            "intensity_mm": intensity_mm,
            "energy_joules": round(energy_joules, 2),
            "zalzalah_score": round(zalzalah_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_close = self.compute({"magnitude": 6.0, "distance_km": 10.0, "depth_km": 10.0})
        r_far = self.compute({"magnitude": 6.0, "distance_km": 200.0, "depth_km": 10.0})
        checks.append({
            "name": "pga_attenuates_with_distance",
            "passed": r_far["pga"] < r_close["pga"],
            "detail": "PGA decreases with distance",
        })

        r_m7 = self.compute({"magnitude": 7.0, "distance_km": 50.0})
        r_m5 = self.compute({"magnitude": 5.0, "distance_km": 50.0})
        checks.append({
            "name": "larger_magnitude_higher_pga",
            "passed": r_m7["pga"] > r_m5["pga"],
            "detail": "Higher magnitude yields higher PGA",
        })

        checks.append({
            "name": "energy_grows_with_magnitude",
            "passed": r_m7["energy_joules"] > r_m5["energy_joules"],
            "detail": "Seismic energy grows exponentially with magnitude",
        })

        checks.append({
            "name": "zalzalah_score_range",
            "passed": 0.0 <= r_m7["zalzalah_score"] <= 1.0,
            "detail": "Zalzalah score in [0,1]",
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

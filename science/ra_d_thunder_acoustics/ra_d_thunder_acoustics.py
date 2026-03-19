#!/usr/bin/env python3
"""RaDThunderAcoustics: Ra'd (thunder) as acoustic shockwave physics.

Ra'd (رعد) — thunder mentioned in Ar-Ra'd:13. Modelled as a cylindrical blast
wave expanding from the lightning channel: pressure decay as r^{-0.5},
time delay from speed of sound, and low-frequency dominated spectrum (20-200 Hz).
"""
from typing import Any, Dict, List, Optional
import math


class RaDThunderAcoustics:
    """Acoustic shockwave model for thunder.

    Islamic source: Ar-Ra'd:13.
    Framework: Cylindrical blast wave, pressure decay, acoustic delay, spectral content.
    """

    model_id = "QSM-629"
    islamic_source = "Quran Ar-Ra'd:13"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    C_SOUND = 343.0  # m/s speed of sound in air at 20 C

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ra'd Thunder Acoustics"
        self.framework = "Cylindrical blast wave, acoustic shockwave, pressure decay, spectral analysis"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Cylindrical pressure decay: P(r) = P0 * (r0/r)^0.5",
            "Acoustic delay: t = r / c_sound",
            "Frequency spectrum: 20-200 Hz dominant",
            "Acoustic impedance: Z = rho * c",
            "Sound pressure level: SPL = 20*log10(P/P_ref)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(r) = P0 * sqrt(r0 / r)",
            "t_delay = r / c_sound  (c_sound = 343 m/s)",
            "f_dominant in [20, 200] Hz",
            "Z_air = rho_air * c_sound ~ 415 Pa*s/m",
            "SPL = 20 * log10(P / 20e-6)",
        ]

    def pressure_at_distance(self, P0: float, r0: float, r: float) -> float:
        """Cylindrical decay: P(r) = P0 * sqrt(r0/r) (Pa)."""
        r = max(r, 1e-6)
        return P0 * math.sqrt(r0 / r)

    def time_delay(self, distance_m: float) -> float:
        """Time for thunder to reach observer: t = r / c_sound (s)."""
        return distance_m / self.C_SOUND

    def distance_from_delay(self, delay_s: float) -> float:
        """Distance estimate from thunder delay: d = t * c_sound (m)."""
        return delay_s * self.C_SOUND

    def spl_dB(self, pressure_Pa: float) -> float:
        """Sound pressure level in dB re 20 uPa."""
        P_ref = 20e-6
        P = max(pressure_Pa, P_ref)
        return 20.0 * math.log10(P / P_ref)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute thunder acoustic parameters.

        Parameters
        ----------
        inputs:
            peak_pressure_Pa : float — pressure at reference distance (default 2000 Pa)
            ref_distance_m   : float — reference distance r0 (default 1.0 m)
            observer_dist_m  : float — observer distance (default 1000 m)

        Returns
        -------
        dict with pressure_Pa, spl_dB, time_delay_s, distance_km.
        """
        P0 = float(inputs.get("peak_pressure_Pa", 2000.0))
        r0 = float(inputs.get("ref_distance_m", 1.0))
        r = float(inputs.get("observer_dist_m", 1000.0))

        P_r = self.pressure_at_distance(P0, r0, r)
        t = self.time_delay(r)
        spl = self.spl_dB(P_r)

        return {
            "pressure_Pa": P_r,
            "spl_dB": spl,
            "time_delay_s": t,
            "distance_km": r / 1000.0,
            "dominant_freq_Hz_range": [20, 200],
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Pressure decreases with distance
        P1 = self.pressure_at_distance(1000.0, 1.0, 100.0)
        P2 = self.pressure_at_distance(1000.0, 1.0, 1000.0)
        checks.append({
            "name": "pressure_decreases_with_distance",
            "passed": P2 < P1,
            "detail": "Cylindrical spreading reduces pressure with distance",
        })

        # Time delay ~ 3 s/km
        t = self.time_delay(1000.0)
        checks.append({
            "name": "time_delay_approx_3s_per_km",
            "passed": abs(t - 1000.0 / 343.0) < 0.01,
            "detail": "Thunder delay is r/c_sound",
        })

        # SPL positive for audible pressure
        spl = self.spl_dB(1.0)
        checks.append({
            "name": "spl_positive",
            "passed": spl > 0,
            "detail": "Pressure above reference gives positive SPL",
        })

        # Islamic source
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

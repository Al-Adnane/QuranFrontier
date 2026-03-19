#!/usr/bin/env python3
"""AlAhqafSandDunes: Aeolian sand dune dynamics from Surah Al-Ahqaf.

Surah Al-Ahqaf (46:21) mentions 'Aad's brother when he warned his people at
Al-Ahqaf' — the sand dunes of the Arabian peninsula. This module models
wind-driven aeolian sand transport using Bagnold's saltation transport formula
and assesses avalanche risk based on slope angle versus the angle of repose.
"""
from typing import Any, Dict, List, Optional
import math


_RHO_AIR = 1.225   # kg/m³ — air density at sea level
_G = 9.81          # m/s²
_U_THRESHOLD = 5.0  # m/s — default threshold wind speed for saltation


class AlAhqafSandDunes:
    """Aeolian sand transport and dune dynamics model.

    Islamic source: Quran 46:21, 'mention Aad's brother when he warned his
    people at Al-Ahqaf (sand dunes)'.
    """

    model_id = "QSM-346"
    islamic_source = "Quran 46:21 ('mention Aad's brother who warned his people at Al-Ahqaf')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al Ahqaf Sand Dunes"
        self.framework = "Aeolian sand dune dynamics, Bagnold transport, avalanche model"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Bagnold transport: Q = C * (ρ_air/g) * d^(1/2) * (u - u_t)³",
            "Angle of repose: φ_r ≈ 30–34° for dry sand",
            "Avalanche criterion: slope_angle > angle_of_repose",
            "Dune height growth: h_{t+1} = h_t + Q * dt / (ρ_sand * w)",
            "Ahqaf score: tanh(Q / (1 + dune_height))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Q ∝ (u - u_threshold)³",
            "Q = 1.8 * (ρ_air/g) * sqrt(d) * max(0, u - u_t)³",
            "avalanche_risk = slope_angle > 33.0",
            "dune_height = Q * n_steps * 0.01",
            "ahqaf_score = tanh(transport_rate)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute aeolian sand transport and dune dynamics.

        Parameters
        ----------
        inputs:
            wind_speed   : float — wind speed in m/s.
            sand_density : float — sand particle density in kg/m³.
            slope_angle  : float — current dune slope angle in degrees.
            n_steps      : int   — number of time steps to simulate.

        Returns
        -------
        dict with keys: transport_rate, dune_height, avalanche_risk, ahqaf_score.
        """
        u: float = float(inputs.get("wind_speed", 8.0))
        rho_sand: float = float(inputs.get("sand_density", 1600.0))
        slope_deg: float = float(inputs.get("slope_angle", 25.0))
        n_steps: int = int(inputs.get("n_steps", 100))

        u = max(0.0, u)
        rho_sand = max(1.0, rho_sand)
        n_steps = max(1, n_steps)

        # Particle diameter (assume medium sand ~0.25 mm)
        d = 0.00025  # metres

        # Bagnold saltation transport rate (kg/m/s)
        u_t = _U_THRESHOLD
        excess = max(0.0, u - u_t)
        C_bagnold = 1.8
        transport_rate = C_bagnold * (_RHO_AIR / _G) * math.sqrt(d) * (excess ** 3)

        # Approximate dune height accumulation
        dt = 1.0  # seconds per step
        dune_width = 1.0  # normalised
        dune_height = transport_rate * n_steps * dt / (rho_sand * dune_width + 1e-9)

        # Avalanche risk: dry sand angle of repose ≈ 33°
        angle_of_repose = 33.0
        avalanche_risk = slope_deg > angle_of_repose

        ahqaf_score = math.tanh(transport_rate + dune_height * 0.1)

        return {
            "transport_rate": transport_rate,
            "dune_height": dune_height,
            "avalanche_risk": avalanche_risk,
            "ahqaf_score": ahqaf_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_high = self.compute({"wind_speed": 15.0, "sand_density": 1600.0, "slope_angle": 20.0, "n_steps": 50})
        r_low = self.compute({"wind_speed": 3.0, "sand_density": 1600.0, "slope_angle": 20.0, "n_steps": 50})

        checks.append({
            "name": "transport_non_negative",
            "passed": r_high["transport_rate"] >= 0.0,
            "detail": "Transport rate is non-negative",
        })
        checks.append({
            "name": "higher_wind_higher_transport",
            "passed": r_high["transport_rate"] > r_low["transport_rate"],
            "detail": "Higher wind speed gives higher transport rate",
        })
        r_steep = self.compute({"wind_speed": 8.0, "sand_density": 1600.0, "slope_angle": 40.0, "n_steps": 10})
        checks.append({
            "name": "avalanche_at_steep_slope",
            "passed": r_steep["avalanche_risk"] is True,
            "detail": "Slope > 33° triggers avalanche risk",
        })
        checks.append({
            "name": "ahqaf_score_range",
            "passed": 0.0 <= r_high["ahqaf_score"] <= 1.0,
            "detail": "Ahqaf score in [0, 1]",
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

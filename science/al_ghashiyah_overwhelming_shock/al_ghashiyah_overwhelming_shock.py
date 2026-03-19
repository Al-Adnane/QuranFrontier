#!/usr/bin/env python3
"""AlGhashiyahOverwhelmingShock: Shock wave dynamics via Rankine-Hugoniot conditions.

Al-Ghashiyah (الغاشية) means the Overwhelming Event, described in Quran 88:1.
This module models normal shock waves using the Rankine-Hugoniot jump conditions,
capturing the abrupt, overwhelming transition across a shock front.
"""
from typing import Any, Dict, List, Optional
import math


class AlGhashiyahOverwhelmingShock:
    """Normal shock wave model using Rankine-Hugoniot jump conditions.

    Islamic source: Quran 88:1, "Has the news of the Overwhelming Event reached you?"
    A normal shock is an abrupt, irreversible discontinuity in flow properties —
    an overwhelming transition mirroring Al-Ghashiyah's sudden, all-encompassing nature.
    """

    model_id = "QSM-388"
    islamic_source = "Quran 88:1, 'Has the news of the Overwhelming Event reached you?'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    GAMMA = 1.4  # ratio of specific heats for diatomic gas (air)

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Ghashiyah Overwhelming Shock"
        self.framework = "Shock wave dynamics, Rankine-Hugoniot jump conditions"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Normal shock: flow across a stationary planar discontinuity",
            "Rankine-Hugoniot density ratio: ρ₂/ρ₁ = (γ+1)M²/((γ-1)M²+2)",
            "Pressure ratio: p₂/p₁ = (2γM²-(γ-1))/(γ+1)",
            "Temperature ratio: T₂/T₁ = (p₂/p₁)(ρ₁/ρ₂)",
            "Mach number M > 1 required for shock formation",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "ρ₂/ρ₁ = (γ+1)M²/((γ-1)M²+2) with γ=1.4",
            "p₂/p₁ = (2γM²-(γ-1))/(γ+1)",
            "T₂/T₁ = (p₂/p₁)·(ρ₁/ρ₂)",
            "ghashiyah_score = tanh((M-1)/2) for M > 1",
            "M₂² = ((γ-1)M₁²+2)/(2γM₁²-(γ-1)) downstream Mach",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute normal shock wave jump conditions.

        Parameters
        ----------
        inputs:
            pre_shock_velocity  : float — upstream velocity (not used directly).
            pre_shock_density   : float — upstream density (not used directly).
            mach_number         : float — upstream Mach number M₁ (must be > 1).

        Returns
        -------
        dict with keys: density_ratio, pressure_ratio, temperature_ratio, ghashiyah_score.
        """
        mach = float(inputs.get("mach_number", 2.0))
        # Ensure supersonic (shock requires M >= 1)
        mach = max(mach, 1.0)

        gamma = self.GAMMA
        M2 = mach ** 2

        # Rankine-Hugoniot relations
        density_ratio = (gamma + 1) * M2 / ((gamma - 1) * M2 + 2)
        pressure_ratio = (2 * gamma * M2 - (gamma - 1)) / (gamma + 1)
        temperature_ratio = pressure_ratio / density_ratio

        # Score: strength of shock (0 at M=1, approaching 1 for strong shocks)
        ghashiyah_score = math.tanh((mach - 1.0) / 2.0)
        ghashiyah_score = max(0.0, min(1.0, ghashiyah_score))

        return {
            "density_ratio": round(density_ratio, 6),
            "pressure_ratio": round(pressure_ratio, 6),
            "temperature_ratio": round(temperature_ratio, 6),
            "ghashiyah_score": round(ghashiyah_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # M=1: no shock, ratios should all be 1
        r1 = self.compute({"mach_number": 1.0})
        checks.append({
            "name": "weak_shock_at_mach_1",
            "passed": abs(r1["density_ratio"] - 1.0) < 0.01,
            "detail": "At M=1, density ratio equals 1 (no shock)",
        })

        # M=2: standard result density_ratio ≈ 2.667
        r2 = self.compute({"mach_number": 2.0})
        checks.append({
            "name": "density_ratio_mach2",
            "passed": abs(r2["density_ratio"] - 2.6667) < 0.01,
            "detail": "At M=2, density ratio ≈ 2.667",
        })

        checks.append({
            "name": "pressure_increases_across_shock",
            "passed": r2["pressure_ratio"] > 1.0,
            "detail": "Pressure ratio > 1 for supersonic shock",
        })

        checks.append({
            "name": "ghashiyah_score_range",
            "passed": 0.0 <= r2["ghashiyah_score"] <= 1.0,
            "detail": "Ghashiyah score in [0,1]",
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

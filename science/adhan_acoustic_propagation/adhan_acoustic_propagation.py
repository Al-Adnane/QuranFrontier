#!/usr/bin/env python3
"""AdhanAcousticPropagation: Call to prayer modelled as spherical wave attenuation.

The Adhan (أذان) is the Islamic call to prayer broadcast from minarets.
This module models sound intensity as a function of distance using the
Helmholtz spherical wave equation with atmospheric absorption, determines
the effective coverage radius, and quantifies the communal reach of the call.
"""
from typing import Any, Dict, List, Optional
import math


class AdhanAcousticPropagation:
    """Spherical wave acoustic propagation model for the Adhan.

    Islamic source: Quran 62:9 — "O you who have believed, when the call
    to prayer (adhan) is made on the day of Jumu'ah, then proceed to the
    remembrance of Allah."
    """

    model_id = "QSM-206"
    islamic_source = "Quran 62:9 — 'when the call to prayer is made'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    SPEED_OF_SOUND = 343.0  # m/s at 20°C
    INTENSITY_THRESHOLD = 1e-6  # W/m² — minimum audible intensity

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Adhan Acoustic Propagation"
        self.framework = "Helmholtz wave equation, spherical wave attenuation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Helmholtz wave equation: (∇² + k²)p = 0, k = 2πf/c",
            "Spherical spreading: intensity I ∝ 1/r²",
            "Atmospheric absorption: I(r) = I₀·exp(-α·r)/r²  (intensity attenuation)",
            "Coverage radius: largest r where intensity I(r) > threshold",
            "Adhan score: tanh(coverage_radius / 1000)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I(r) = P₀·exp(-α·r) / (4π·r²)  (intensity at distance r)",
            "λ = c / f  (wavelength)",
            "k = 2π / λ  (wave number)",
            "coverage_radius: solve I(r) = threshold",
            "adhan_score = tanh(coverage_radius / 1000)",
        ]

    def _intensity_at(self, source_power: float, r: float, absorption_coeff: float) -> float:
        """Compute intensity at distance r (W/m²)."""
        if r <= 0:
            return float("inf")
        return source_power * math.exp(-absorption_coeff * r) / (4.0 * math.pi * r ** 2)

    def _coverage_radius(self, source_power: float, absorption_coeff: float,
                         threshold: float) -> float:
        """Binary search for the distance where I(r) drops to threshold."""
        if self._intensity_at(source_power, 1.0, absorption_coeff) < threshold:
            return 0.0

        lo, hi = 1.0, 1e6
        for _ in range(60):
            mid = (lo + hi) / 2.0
            if self._intensity_at(source_power, mid, absorption_coeff) > threshold:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2.0

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Adhan acoustic propagation.

        Parameters
        ----------
        inputs:
            source_power     : float      — acoustic power in Watts (default 100.0)
            frequency        : float      — fundamental frequency in Hz (default 440.0)
            distances        : list[float]— sample distances in metres (default [10, 100, 500, 1000])
            absorption_coeff : float      — atmospheric absorption in 1/m (default 0.001)

        Returns
        -------
        dict with keys:
            intensities, coverage_radius, wavelength, adhan_score
        """
        source_power: float = float(inputs.get("source_power", 100.0))
        frequency: float = float(inputs.get("frequency", 440.0))
        distances: List[float] = inputs.get("distances", [10.0, 100.0, 500.0, 1000.0])
        absorption_coeff: float = float(inputs.get("absorption_coeff", 0.001))

        if source_power <= 0:
            source_power = 1.0
        if frequency <= 0:
            frequency = 1.0
        if absorption_coeff < 0:
            absorption_coeff = 0.0

        wavelength = self.SPEED_OF_SOUND / frequency
        intensities = [
            self._intensity_at(source_power, float(r), absorption_coeff)
            for r in distances
        ]

        coverage_radius = self._coverage_radius(source_power, absorption_coeff,
                                                 self.INTENSITY_THRESHOLD)
        adhan_score = math.tanh(coverage_radius / 1000.0)

        return {
            "intensities": intensities,
            "coverage_radius": coverage_radius,
            "wavelength": wavelength,
            "adhan_score": adhan_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        # Check 1: intensities decrease with distance
        intens = result["intensities"]
        checks.append({
            "name": "intensities_decrease_with_distance",
            "passed": all(intens[i] > intens[i + 1] for i in range(len(intens) - 1)),
            "detail": "Intensity decreases monotonically with distance",
        })

        # Check 2: adhan_score in [0, 1)
        checks.append({
            "name": "adhan_score_range",
            "passed": 0.0 <= result["adhan_score"] < 1.0,
            "detail": "Adhan score is a valid tanh measure",
        })

        # Check 3: higher power → larger coverage
        r1 = self.compute({"source_power": 10.0})
        r2 = self.compute({"source_power": 1000.0})
        checks.append({
            "name": "higher_power_more_coverage",
            "passed": r2["coverage_radius"] > r1["coverage_radius"],
            "detail": "More power extends acoustic coverage",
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

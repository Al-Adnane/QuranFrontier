#!/usr/bin/env python3
"""AlTurMountainBoundary: Mountain wave (orographic flow) from Surah Al-Tur.

Surah Al-Tur (52:1) opens: 'By the Mount Sinai (At-Tur)' — a divine oath by
the sacred mountain. Mountains profoundly shape atmospheric flow: orographic
lifting triggers standing waves, precipitation enhancement, and boundary-layer
separation. This module models mountain lee-wave dynamics using the linearised
orographic wave equation.
"""
from typing import Any, Dict, List, Optional
import math


# Standard atmosphere parameters
_N_BV = 0.01    # Brunt-Väisälä frequency (s⁻¹) — typical troposphere
_RHO_0 = 1.225  # kg/m³ air density


class AlTurMountainBoundary:
    """Orographic mountain wave model grounded in Surah Al-Tur.

    Islamic source: Quran 52:1, 'By the Mount Sinai' — divine oath by mountain.
    """

    model_id = "QSM-352"
    islamic_source = "Quran 52:1 ('By the Mount Sinai — divine oath by mountain')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al Tur Mountain Boundary"
        self.framework = "Boundary layer theory, mountain wave (orographic flow)"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Mountain wave: u'(x) = A * exp(-k*|x|) * cos(k*x)",
            "Scorer parameter: k = N/U (vertical wavenumber)",
            "Brunt-Väisälä frequency: N = sqrt(g/θ * dθ/dz)",
            "Froude number: Fr = U / (N * H)",
            "Tur score: tanh(wave_amplitude / mountain_height)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "k = N / U  (Scorer parameter)",
            "wave_amplitude = mountain_height / (1 + Fr²)",
            "wavelength = 2π / k = 2π * U / N",
            "standing_wave_ratio = wave_amplitude / mountain_height",
            "tur_score = tanh(wave_amplitude / (mountain_height + 1e-9))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute mountain wave characteristics.

        Parameters
        ----------
        inputs:
            mountain_height : float — mountain height H (m).
            wind_speed      : float — upstream wind speed U (m/s).
            n_x             : int   — number of x-points to evaluate.

        Returns
        -------
        dict with keys: wave_amplitude, wavelength, standing_wave_ratio, tur_score.
        """
        H: float = float(inputs.get("mountain_height", 1000.0))
        U: float = float(inputs.get("wind_speed", 10.0))
        n_x: int = int(inputs.get("n_x", 20))

        H = max(1.0, H)
        U = max(0.1, U)
        n_x = max(2, n_x)

        N = _N_BV  # fixed Brunt-Väisälä frequency

        # Scorer (vertical) wavenumber
        k = N / U  # rad/m

        # Froude number for mountain flow
        Fr = U / (N * H)

        # Wave amplitude (linearised mountain wave theory)
        wave_amplitude = H / (1.0 + Fr ** 2)

        # Horizontal wavelength
        wavelength = 2.0 * math.pi / k  # metres

        # Standing wave ratio
        standing_wave_ratio = wave_amplitude / H

        tur_score = math.tanh(wave_amplitude / (H + 1e-9))

        return {
            "wave_amplitude": wave_amplitude,
            "wavelength": wavelength,
            "standing_wave_ratio": standing_wave_ratio,
            "tur_score": tur_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"mountain_height": 1000.0, "wind_speed": 10.0, "n_x": 20})
        checks.append({
            "name": "wave_amplitude_positive",
            "passed": r["wave_amplitude"] > 0,
            "detail": "Wave amplitude is positive",
        })
        checks.append({
            "name": "wavelength_positive",
            "passed": r["wavelength"] > 0,
            "detail": "Wavelength is positive",
        })
        checks.append({
            "name": "standing_wave_ratio_in_range",
            "passed": 0.0 <= r["standing_wave_ratio"] <= 1.0,
            "detail": "Standing wave ratio in [0, 1]",
        })
        checks.append({
            "name": "tur_score_range",
            "passed": 0.0 <= r["tur_score"] <= 1.0,
            "detail": "Tur score in [0, 1]",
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

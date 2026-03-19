#!/usr/bin/env python3
"""TinClayMaterials: Tin (clay) as kaolinite crystalline aluminosilicate.

Tin (طين) — clay — is modelled as kaolinite Al2Si2O5(OH)4, a 1:1 layered
aluminosilicate. The Bragg condition n*lambda = 2*d*sin(theta) governs X-ray
diffraction from its basal plane (d = 7.14 Å), and the ion exchange capacity
characterises its surface chemistry.
"""
from typing import Any, Dict, List, Optional
import math


class TinClayMaterials:
    """Kaolinite crystallography model grounded in Tin.

    Islamic source: Al-An'am 6:2; As-Sajdah 32:7
    ('He who created everything in the best way and began the creation
    of man from clay.')
    """

    model_id = "QSM-621"
    islamic_source = "Quran 6:2 (Al-An'am); 32:7 (As-Sajdah)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Kaolinite constants
    D_SPACING = 7.14e-10       # metres (7.14 Å)
    DENSITY_KAOLINITE = 2600.0  # kg/m^3
    MOLAR_MASS = 258.16         # g/mol  Al2Si2O5(OH)4

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Tin Clay Materials"
        self.framework = (
            "Kaolinite Al2Si2O5(OH)4; Bragg: n*lambda=2*d*sin(theta); "
            "d=7.14 Angstrom; ion exchange capacity"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Chemical formula: Al2Si2O5(OH)4 (kaolinite)",
            "Bragg's law: n * lambda = 2 * d * sin(theta)",
            "d-spacing: d_001 = 7.14 Angstrom",
            "Scherrer equation: L = K*lambda / (beta*cos(theta))",
            "Ion exchange capacity: CEC = charge_density * surface_area",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "n * lambda = 2 * d * sin(theta)  [Bragg condition]",
            "theta_B = arcsin(n * lambda / (2 * d))",
            "d_001 = 7.14 * 10^{-10} m",
            "crystallite_size L = K * lambda / (beta * cos(theta))",
            "density_kaolinite = 2600 kg/m^3",
        ]

    def bragg_angle(self, n: int, wavelength: float, d: float) -> float:
        """Return Bragg angle theta in radians; NaN if impossible."""
        arg = n * wavelength / (2.0 * d)
        if abs(arg) > 1.0:
            return float("nan")
        return math.asin(arg)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Bragg diffraction angles and crystal properties.

        Parameters
        ----------
        inputs:
            wavelength_m : float — X-ray wavelength in metres (default 1.54e-10, Cu-Ka).
            order_n      : int   — diffraction order (default 1).
            d_spacing_m  : float — layer spacing in metres (default 7.14e-10).

        Returns
        -------
        dict with keys:
            bragg_angle_rad   : theta_B in radians.
            bragg_angle_deg   : theta_B in degrees.
            two_theta_deg     : 2*theta_B in degrees (powder diffraction peak).
            d_spacing_angstrom: d in Angstroms.
            valid_reflection  : bool, Bragg condition satisfiable.
            formula           : kaolinite formula string.
            density           : kg/m^3.
        """
        wavelength = float(inputs.get("wavelength_m", 1.54e-10))
        n = int(inputs.get("order_n", 1))
        d = float(inputs.get("d_spacing_m", self.D_SPACING))

        if wavelength <= 0:
            wavelength = 1.54e-10
        if n < 1:
            n = 1
        if d <= 0:
            d = self.D_SPACING

        theta = self.bragg_angle(n, wavelength, d)
        valid = not math.isnan(theta)

        return {
            "bragg_angle_rad": theta if valid else 0.0,
            "bragg_angle_deg": math.degrees(theta) if valid else 0.0,
            "two_theta_deg": 2.0 * math.degrees(theta) if valid else 0.0,
            "d_spacing_angstrom": d * 1e10,
            "valid_reflection": valid,
            "formula": "Al2Si2O5(OH)4",
            "density": self.DENSITY_KAOLINITE,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"wavelength_m": 1.54e-10, "order_n": 1})
        checks.append({
            "name": "valid_bragg_reflection",
            "passed": r1["valid_reflection"],
            "detail": "Cu-Ka radiation gives valid first-order Bragg reflection",
        })

        checks.append({
            "name": "d_spacing_correct",
            "passed": abs(r1["d_spacing_angstrom"] - 7.14) < 0.01,
            "detail": "d-spacing of kaolinite is 7.14 Angstrom",
        })

        # two_theta > 0 for valid reflection
        checks.append({
            "name": "two_theta_positive",
            "passed": r1["two_theta_deg"] > 0.0,
            "detail": "2-theta is positive for valid reflection",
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

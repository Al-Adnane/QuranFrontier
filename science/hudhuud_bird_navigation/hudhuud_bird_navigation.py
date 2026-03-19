#!/usr/bin/env python3
"""HudhuudBirdNavigation: Hoopoe magnetic field navigation model.

Hudhud (هدهد) — hoopoe bird in An-Naml:20-22. Modelled via magnetoreception:
radical pair mechanism giving inclination compass from the Earth's magnetic field.
"""
from typing import Any, Dict, List, Optional
import math


class HudhuudBirdNavigation:
    """Magnetoreception navigation model for the hoopoe bird.

    Islamic source: An-Naml:20-22.
    Framework: Radical pair mechanism, inclination compass, Earth's magnetic field.
    """

    model_id = "QSM-634"
    islamic_source = "Quran An-Naml:20-22"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    B_EARTH_MIN = 25e-6   # T
    B_EARTH_MAX = 65e-6   # T

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hudhuud Bird Navigation"
        self.framework = "Magnetoreception, radical pair mechanism, inclination compass"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Earth field: B = 25-65 microT",
            "Inclination angle: phi = arctan(B_vertical / B_horizontal)",
            "Radical pair singlet/triplet ratio depends on B",
            "Navigation: inclination compass (not polarity)",
            "Sensitivity: delta_B ~ 1 nT threshold",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "phi = arctan(B_z / B_h)",
            "B_total = sqrt(B_h^2 + B_z^2)",
            "Inclination increases toward poles",
            "Bearing error ~ sigma_B / (dB/dphi)",
            "B_earth in [25e-6, 65e-6] T",
        ]

    def inclination_angle(self, B_horizontal: float, B_vertical: float) -> float:
        """Magnetic inclination angle phi (radians)."""
        return math.atan2(abs(B_vertical), max(abs(B_horizontal), 1e-15))

    def total_field(self, B_h: float, B_v: float) -> float:
        """Total magnetic field strength (T)."""
        return math.sqrt(B_h ** 2 + B_v ** 2)

    def is_navigable(self, B_total: float) -> bool:
        """Check if field strength is within Earth's navigable range."""
        return self.B_EARTH_MIN <= B_total <= self.B_EARTH_MAX

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute magnetoreception navigation parameters.

        Parameters
        ----------
        inputs:
            B_horizontal_T : float — horizontal field component (default 20e-6 T)
            B_vertical_T   : float — vertical field component (default 43e-6 T)

        Returns
        -------
        dict with inclination_deg, total_field_T, is_navigable, hemisphere_guess.
        """
        B_h = float(inputs.get("B_horizontal_T", 20e-6))
        B_v = float(inputs.get("B_vertical_T", 43e-6))

        phi = self.inclination_angle(B_h, B_v)
        B_tot = self.total_field(B_h, B_v)
        navigable = self.is_navigable(B_tot)
        # Vertical component positive in northern hemisphere (field dips down)
        hemisphere = "northern" if B_v > 0 else "southern"

        return {
            "inclination_deg": math.degrees(phi),
            "inclination_rad": phi,
            "total_field_T": B_tot,
            "is_navigable": navigable,
            "hemisphere_guess": hemisphere,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Inclination angle in [0, 90]
        phi = self.inclination_angle(20e-6, 43e-6)
        checks.append({
            "name": "inclination_in_range",
            "passed": 0 <= phi <= math.pi / 2,
            "detail": "Inclination angle between 0 and 90 degrees",
        })

        # Earth field is navigable
        B = self.total_field(20e-6, 43e-6)
        checks.append({
            "name": "earth_field_navigable",
            "passed": self.is_navigable(B),
            "detail": "Typical Earth field is within navigable range",
        })

        # Vertical dominant -> high inclination
        phi_high = self.inclination_angle(5e-6, 60e-6)
        phi_low = self.inclination_angle(60e-6, 5e-6)
        checks.append({
            "name": "vertical_dominance_gives_high_inclination",
            "passed": phi_high > phi_low,
            "detail": "High B_vertical -> high inclination (polar region)",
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

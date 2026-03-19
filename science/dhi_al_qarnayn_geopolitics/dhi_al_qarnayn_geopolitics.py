#!/usr/bin/env python3
"""DhiAlQarnaynGeopolitics: Dhu al-Qarnayn barrier as optimal defensive structure.

Dhu al-Qarnayn (ذو القرنين) — mentioned in Al-Kahf:83-98. His barrier against
Yajuj and Majuj is modelled as a minimum perimeter convex-hull wall and
structural stress analysis.
"""
from typing import Any, Dict, List, Optional
import math


class DhiAlQarnaynGeopolitics:
    """Optimal barrier and structural mechanics model.

    Islamic source: Al-Kahf:83-98.
    Framework: Convex hull minimum perimeter, structural stress, barrier strength.
    """

    model_id = "QSM-644"
    islamic_source = "Quran Al-Kahf:83-98"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Dhi Al-Qarnayn Geopolitics"
        self.framework = "Minimum perimeter barrier, convex hull, structural stress analysis"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Minimum barrier length: L = width of gap (straight wall)",
            "Structural stress: sigma = F / A",
            "Barrier strength: S = sigma_yield * A * thickness",
            "Optimal wall: minimum material for given strength",
            "Pressure: p = F / A (N/m^2)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "L_min = gap_width  (straight wall is minimum)",
            "sigma = F / (width * thickness)",
            "S = sigma_yield * cross_section_area",
            "Material volume = L * width * thickness",
            "Safety factor = S / F_applied",
        ]

    def wall_stress(self, force_N: float, width_m: float, thickness_m: float) -> float:
        """Compressive stress sigma = F / A (Pa)."""
        A = max(width_m * thickness_m, 1e-9)
        return force_N / A

    def barrier_strength(self, sigma_yield: float, width_m: float,
                         thickness_m: float) -> float:
        """Maximum force barrier can sustain S = sigma_y * A (N)."""
        return sigma_yield * width_m * thickness_m

    def safety_factor(self, strength_N: float, applied_force_N: float) -> float:
        """Safety factor = strength / applied force."""
        return strength_N / max(applied_force_N, 1.0)

    def material_volume(self, length_m: float, width_m: float,
                        thickness_m: float) -> float:
        """Volume of wall material (m^3)."""
        return length_m * width_m * thickness_m

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute barrier structural parameters.

        Parameters
        ----------
        inputs:
            gap_width_m       : float — width of pass to block (default 100 m)
            wall_height_m     : float — height of wall (default 10 m)
            wall_thickness_m  : float — wall thickness (default 5 m)
            applied_force_MN  : float — force of attack (default 10 MN)
            sigma_yield_MPa   : float — yield strength of material (default 200 MPa iron)

        Returns
        -------
        dict with wall_stress_MPa, barrier_strength_MN, safety_factor, volume_m3.
        """
        W = float(inputs.get("gap_width_m", 100.0))
        H = float(inputs.get("wall_height_m", 10.0))
        T = float(inputs.get("wall_thickness_m", 5.0))
        F = float(inputs.get("applied_force_MN", 10.0)) * 1e6
        sy = float(inputs.get("sigma_yield_MPa", 200.0)) * 1e6

        sigma = self.wall_stress(F, W, H)
        S = self.barrier_strength(sy, W, H)
        sf = self.safety_factor(S, F)
        V = self.material_volume(W, H, T)

        return {
            "wall_stress_MPa": sigma / 1e6,
            "barrier_strength_MN": S / 1e6,
            "safety_factor": sf,
            "volume_m3": V,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Thicker wall has higher strength
        S1 = self.barrier_strength(200e6, 100.0, 2.0)
        S2 = self.barrier_strength(200e6, 100.0, 4.0)
        checks.append({
            "name": "thickness_increases_strength",
            "passed": S2 > S1,
            "detail": "Thicker wall has greater barrier strength",
        })

        # Safety factor > 1 means wall holds
        sf = self.safety_factor(1e9, 0.5e9)
        checks.append({
            "name": "safety_factor_gt_1",
            "passed": sf > 1.0,
            "detail": "Safety factor > 1 means barrier holds",
        })

        # Stress positive
        sigma = self.wall_stress(1e6, 100.0, 5.0)
        checks.append({
            "name": "stress_positive",
            "passed": sigma > 0,
            "detail": "Wall stress is positive under load",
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

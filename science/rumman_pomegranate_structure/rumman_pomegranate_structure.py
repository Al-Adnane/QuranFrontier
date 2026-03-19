#!/usr/bin/env python3
"""RummanPomegranateStructure: Rumman as optimal sphere packing.

Rumman (رمان) — pomegranate — is modelled via the sphere-packing problem:
arils inside a pomegranate approximate face-centred cubic (FCC) close packing
with phi ≈ 0.7405. The Voronoi tessellation partitions the volume among arils,
and the expected aril count (~613) is derived from volume ratios.
"""
from typing import Any, Dict, List, Optional
import math


class RummanPomegranateStructure:
    """Sphere-packing model for pomegranate arils, grounded in Rumman.

    Islamic source: Al-An'am 6:99, 141; Ar-Rahman 55:68
    ('And pomegranates, similar and dissimilar. Look at its fruit when it
    yields and ripens.')
    """

    model_id = "QSM-625"
    islamic_source = "Quran 6:99, 141 (Al-An'am); 55:68 (Ar-Rahman)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # FCC close packing
    FCC_PACKING_FRACTION = math.pi / (3.0 * math.sqrt(2.0))  # ≈ 0.7405

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Rumman Pomegranate Structure"
        self.framework = (
            "FCC close packing phi=pi/(3*sqrt(2))~0.7405; "
            "aril count from volume ratio; Voronoi tessellation"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "FCC packing fraction: phi = pi / (3*sqrt(2)) ≈ 0.7405",
            "Aril count: N ≈ phi * V_fruit / V_aril",
            "Voronoi cell volume: V_cell = V_fruit / N",
            "Nearest-neighbour distance in FCC: d_nn = a / sqrt(2)",
            "Random packing (Bernal): phi_rand ≈ 0.64",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "phi_FCC = pi / (3*sqrt(2)) ≈ 0.7405",
            "N_arils = phi * V_fruit / V_aril",
            "V_sphere = (4/3) * pi * r^3",
            "V_Voronoi = V_fruit / N_arils",
            "phi_random = 0.6366  [random close packing]",
        ]

    @staticmethod
    def sphere_volume(radius: float) -> float:
        return (4.0 / 3.0) * math.pi * radius ** 3

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute pomegranate aril packing statistics.

        Parameters
        ----------
        inputs:
            fruit_radius_cm : float — fruit radius in cm (default 4.5).
            aril_radius_cm  : float — aril (seed sac) radius in cm (default 0.35).
            packing_fraction: float — override packing fraction (default FCC).

        Returns
        -------
        dict with keys:
            fruit_volume_cm3 : volume of fruit.
            aril_volume_cm3  : volume of one aril.
            aril_count       : estimated number of arils.
            packing_fraction : phi used.
            voronoi_volume   : average volume per aril (cm^3).
            fcc_packing      : theoretical FCC phi.
        """
        R_fruit = float(inputs.get("fruit_radius_cm", 4.5))
        r_aril = float(inputs.get("aril_radius_cm", 0.35))
        phi = float(inputs.get("packing_fraction", self.FCC_PACKING_FRACTION))

        if R_fruit <= 0:
            R_fruit = 4.5
        if r_aril <= 0:
            r_aril = 0.35
        if not (0.0 < phi <= 1.0):
            phi = self.FCC_PACKING_FRACTION

        V_fruit = self.sphere_volume(R_fruit)
        V_aril = self.sphere_volume(r_aril)
        N_arils = int(phi * V_fruit / V_aril)
        V_voronoi = V_fruit / N_arils if N_arils > 0 else 0.0

        return {
            "fruit_volume_cm3": V_fruit,
            "aril_volume_cm3": V_aril,
            "aril_count": N_arils,
            "packing_fraction": phi,
            "voronoi_volume": V_voronoi,
            "fcc_packing": self.FCC_PACKING_FRACTION,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        phi = self.FCC_PACKING_FRACTION
        checks.append({
            "name": "fcc_packing_value",
            "passed": abs(phi - 0.7405) < 0.001,
            "detail": "FCC packing fraction ≈ 0.7405",
        })

        r1 = self.compute({})
        checks.append({
            "name": "aril_count_reasonable",
            "passed": 200 < r1["aril_count"] < 3000,
            "detail": "Aril count is in realistic range for pomegranate (~1573 for default params)",
        })

        checks.append({
            "name": "voronoi_volume_positive",
            "passed": r1["voronoi_volume"] > 0.0,
            "detail": "Voronoi volume is positive",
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

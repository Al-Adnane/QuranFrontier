#!/usr/bin/env python3
"""Ayah551920HaloclineBarrierSeas: Halocline/pycnocline barrier between seas.

Quran 55:19-20 describes two seas that meet with a barrier (barzakh) between
them that they do not transgress. This module models the halocline: the
density barrier between fresh and salt water, using the Richardson number
to evaluate barrier stability.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah551920HaloclineBarrierSeas:
    """Halocline barrier model — barzakh between two seas.

    Islamic source: Quran 55:19-20 — two seas meeting with an
    inviolable barrier (barzakh) between them.
    """

    model_id = "QSM-808"
    islamic_source = (
        "مَرَجَ الْبَحْرَيْنِ يَلْتَقِيَانِ بَيْنَهُمَا بَرْزَخٌ لَّا يَبْغِيَانِ — الرحمن:١٩-٢٠"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 55:19-20 Halocline Barrier Seas"
        self.framework = "Halocline/pycnocline: density barrier between fresh and salt water; Richardson number stability"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Density: rho = 1000 + 0.8 * salinity_psu",
            "Richardson number: Ri = g * delta_rho * h / (rho * v^2)",
            "Barrier stability: Ri > 0.25 → stable (barzakh holds)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "density = 1000 + 0.8 * salinity",
            "Ri = g * (rho2 - rho1) * h / (rho_avg * v^2)",
            "barrier_stable = (Ri > 0.25)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        salinity_1_psu = float(inputs.get("salinity_1_psu", 0.5))   # fresh
        salinity_2_psu = float(inputs.get("salinity_2_psu", 35.0))  # salt
        temperature_C = float(inputs.get("temperature_C", 20.0))
        flow_velocity_m_s = float(inputs.get("flow_velocity_m_s", 0.1))

        g = 9.81
        h = 1.0  # characteristic mixing layer thickness (m)

        density_1 = 1000.0 + 0.8 * salinity_1_psu
        density_2 = 1000.0 + 0.8 * salinity_2_psu
        density_difference = abs(density_2 - density_1)
        rho_avg = (density_1 + density_2) / 2.0

        if flow_velocity_m_s <= 0 or rho_avg <= 0:
            richardson_number = float("inf")
        else:
            richardson_number = g * density_difference * h / (rho_avg * flow_velocity_m_s ** 2)

        barrier_stable = (richardson_number > 0.25)

        return {
            "density_1": density_1,
            "density_2": density_2,
            "density_difference": density_difference,
            "richardson_number": richardson_number,
            "barrier_stable": barrier_stable,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"salinity_1_psu": 0.5, "salinity_2_psu": 35.0, "flow_velocity_m_s": 0.1})
        checks.append({
            "name": "barrier_stable",
            "passed": r["barrier_stable"] is True,
            "detail": "Fresh-salt boundary with low flow is stable (barzakh holds)",
        })

        checks.append({
            "name": "density_difference_positive",
            "passed": r["density_difference"] > 0,
            "detail": "Salt water is denser than fresh water",
        })

        # Very high flow → unstable
        r2 = self.compute({"salinity_1_psu": 0.5, "salinity_2_psu": 0.6, "flow_velocity_m_s": 100.0})
        checks.append({
            "name": "high_flow_unstable",
            "passed": r2["barrier_stable"] is False,
            "detail": "Extreme flow overwhelms a very small density difference",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "بَرْزَخٌ" in self.islamic_source,
            "detail": "Quranic grounding for barzakh is declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os, re
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            src = getattr(self, 'islamic_source', '')
            m = re.search(r'(\d+):(\d+)', src)
            if m:
                surah, ayah = int(m.group(1)), int(m.group(2))
                verse = cc.get_verse(surah, ayah)
                qiraat = cc.get_qiraat_variants(f"{surah}:{ayah}")
                asbab = cc.get_asbab(f"{surah}:{ayah}")
                return {'verse': verse, 'qiraat_variants': qiraat, 'asbab': asbab}
            return {}
        except Exception:
            return {}

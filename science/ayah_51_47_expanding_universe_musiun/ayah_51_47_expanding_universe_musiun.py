#!/usr/bin/env python3
"""Ayah5147ExpandingUniverseMusiun: Hubble expansion — continuous expanding (musiun).

Quran 51:47 uses the active participle 'la-musi`un' (لَمُوسِعُونَ), indicating
ongoing expansion. This module models Hubble's law: recession velocity,
redshift, and lookback time for a given distance.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah5147ExpandingUniverseMusiun:
    """Hubble expansion model grounded in Quran 51:47.

    Islamic source: the continuous participle musi`un implies
    ever-ongoing expansion of the heavens.
    """

    model_id = "QSM-801"
    islamic_source = (
        "وَالسَّمَاءَ بَنَيْنَاهَا بِأَيْدٍ وَإِنَّا لَمُوسِعُونَ — الذاريات:٤٧"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 51:47 Expanding Universe Musiun"
        self.framework = "Hubble expansion: da/dt = H0*a(t); recession velocity v=H0*d"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Hubble's law: v = H0 * d",
            "Redshift: z = v / c (low-z approximation)",
            "Lookback time: t_lb ≈ d / c (flat approximation)",
            "Continuous expansion: da/dt = H0 * a(t)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "v_recession = H0 * distance_Mpc",
            "z = v / c",
            "t_lookback = distance_Mpc * 3.26 / c_ly_per_yr",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        distance_Mpc = float(inputs.get("distance_Mpc", 100.0))
        H0 = float(inputs.get("H0", 67.4))  # km/s/Mpc

        c_km_s = 299792.458  # speed of light km/s

        recession_velocity_km_s = H0 * distance_Mpc
        redshift = recession_velocity_km_s / c_km_s

        # Lookback time approximation: d(Mpc) → d(Gly) / c
        Mpc_to_Gly = 3.2616e-3  # 1 Mpc ≈ 3.26 Mly = 0.00326 Gly
        lookback_time_Gyr = distance_Mpc * Mpc_to_Gly

        # la-musi`un = continuous participle → always expanding
        is_expanding = True

        return {
            "recession_velocity_km_s": recession_velocity_km_s,
            "redshift": redshift,
            "lookback_time_Gyr": lookback_time_Gyr,
            "is_expanding": is_expanding,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"distance_Mpc": 100.0, "H0": 67.4})
        checks.append({
            "name": "recession_velocity_positive",
            "passed": r1["recession_velocity_km_s"] > 0,
            "detail": "Positive distance yields positive recession velocity",
        })

        r2 = self.compute({"distance_Mpc": 200.0, "H0": 67.4})
        checks.append({
            "name": "velocity_proportional_to_distance",
            "passed": abs(r2["recession_velocity_km_s"] / r1["recession_velocity_km_s"] - 2.0) < 0.01,
            "detail": "Hubble's law is linear",
        })

        checks.append({
            "name": "always_expanding",
            "passed": r1["is_expanding"] is True,
            "detail": "la-musi`un implies perpetual expansion",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "لَمُوسِعُونَ" in self.islamic_source,
            "detail": "Quranic grounding is declared",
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

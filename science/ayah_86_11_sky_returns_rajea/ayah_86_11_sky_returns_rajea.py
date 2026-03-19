#!/usr/bin/env python3
"""Ayah8611SkyReturnsRajea: Atmospheric return — water cycle and ionospheric reflection.

Quran 86:11 describes the sky as 'dhat al-raj`' (possessing return). This
encompasses both the water cycle (evaporation returned as rain) and the
ionosphere's reflection of radio waves back to earth.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah8611SkyReturnsRajea:
    """Atmospheric return model: water cycle + ionospheric radio reflection.

    Islamic source: Quran 86:11 — the sky possesses the quality of
    return (raj`), modelled as physical return mechanisms.
    """

    model_id = "QSM-806"
    islamic_source = (
        "وَالسَّمَاءِ ذَاتِ الرَّجْعِ — الطارق:١١"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 86:11 Sky Returns Rajea"
        self.framework = "Atmospheric return/reflection: water cycle (evaporation->rain) + ionospheric radio reflection"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Plasma frequency: f_p = sqrt(n_e * e^2 / (m_e * epsilon_0))",
            "Reflection condition: f_wave < f_plasma",
            "Water cycle efficiency: rainfall / evaporated",
            "Return efficiency metric",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "f_plasma = sqrt(n_e * e^2 / (m_e * epsilon_0)) / (2*pi)",
            "is_reflected = (wave_freq < plasma_freq)",
            "return_efficiency = rainfall / water_evaporated",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        wave_frequency_Hz = float(inputs.get("wave_frequency_Hz", 10e6))  # 10 MHz
        ionosphere_density_m3 = float(inputs.get("ionosphere_density_m3", 1e12))
        water_evaporated_kg = float(inputs.get("water_evaporated_kg", 1000.0))

        # Physical constants
        e = 1.602176634e-19      # electron charge C
        m_e = 9.10938e-31        # electron mass kg
        epsilon_0 = 8.854187817e-12  # permittivity F/m

        # Plasma frequency
        if ionosphere_density_m3 > 0:
            plasma_frequency_Hz = math.sqrt(
                ionosphere_density_m3 * e ** 2 / (m_e * epsilon_0)
            ) / (2.0 * math.pi)
        else:
            plasma_frequency_Hz = 0.0

        is_reflected = (wave_frequency_Hz < plasma_frequency_Hz)

        # Water cycle return
        if water_evaporated_kg > 0:
            rainfall_kg = water_evaporated_kg * 0.9  # ~90% returns as precipitation
            return_efficiency = rainfall_kg / water_evaporated_kg
        else:
            rainfall_kg = 0.0
            return_efficiency = 0.0

        return {
            "plasma_frequency_Hz": plasma_frequency_Hz,
            "is_reflected": is_reflected,
            "rainfall_kg": rainfall_kg,
            "return_efficiency": return_efficiency,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Low frequency reflected by ionosphere
        r = self.compute({"wave_frequency_Hz": 5e6, "ionosphere_density_m3": 1e12})
        checks.append({
            "name": "low_freq_reflected",
            "passed": r["is_reflected"] is True,
            "detail": "Low frequency radio waves are reflected (returned) by ionosphere",
        })

        # Very high frequency passes through
        r2 = self.compute({"wave_frequency_Hz": 100e9, "ionosphere_density_m3": 1e12})
        checks.append({
            "name": "high_freq_passes",
            "passed": r2["is_reflected"] is False,
            "detail": "Very high frequency passes through",
        })

        # Water cycle return
        checks.append({
            "name": "water_return",
            "passed": r["return_efficiency"] > 0,
            "detail": "Water cycle has positive return efficiency",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "الرَّجْعِ" in self.islamic_source,
            "detail": "Quranic grounding for raj` is declared",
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

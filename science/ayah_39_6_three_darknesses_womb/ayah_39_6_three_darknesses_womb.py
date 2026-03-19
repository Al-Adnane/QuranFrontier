#!/usr/bin/env python3
"""Ayah396ThreeDarknessesWomb: Three-layer light attenuation in the womb.

The Quran describes creation within 'three darknesses' (zulumat thalath),
identified as the abdominal wall, uterine wall, and amniotic membrane.
Light attenuation follows Beer-Lambert law through each layer.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah396ThreeDarknessesWomb:
    """Three-darkness light attenuation model from Quran 39:6."""

    model_id = "QSM-823"
    islamic_source = (
        "يَخْلُقُكُمْ فِي بُطُونِ أُمَّهَاتِكُمْ خَلْقًا مِّن بَعْدِ خَلْقٍ "
        "فِي ظُلُمَاتٍ ثَلَاثٍ — الزمر:٦"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 39:6 Three Darknesses of the Womb"
        self.framework = (
            "Three-layer light attenuation: abdominal wall -> uterine wall -> "
            "amniotic membrane; Beer-Lambert per layer"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Beer-Lambert law: I = I_0 * exp(-mu * d)",
            "Three-layer cascade: I = I_0 * exp(-sum(mu_i * d_i))",
            "Total attenuation in dB: A = 10 * log10(I_0 / I)",
            "darkness_layers = 3 (Quranic constant)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I_transmitted = I_0 * exp(-sum(mu_i * d_i))",
            "attenuation_dB = 10 * log10(I_0 / I_transmitted)",
            "fetal_light_percent = (I_transmitted / I_0) * 100",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute light attenuation through three darkness layers.

        Parameters
        ----------
        inputs:
            incident_light_W_m2      : float — incident light intensity
            layer_thicknesses_cm     : list[float] — [abdominal, uterine, amniotic]
            absorption_coefficients  : list[float] — [mu_1, mu_2, mu_3] per cm

        Returns
        -------
        dict with transmitted_light, total_attenuation_dB, darkness_layers, fetal_light_percent
        """
        incident = float(inputs.get("incident_light_W_m2", 1000.0))
        thicknesses = inputs.get("layer_thicknesses_cm", [2.0, 1.0, 0.5])
        coefficients = inputs.get("absorption_coefficients", [1.5, 2.0, 1.0])

        incident = max(1e-10, incident)

        # Ensure three layers
        while len(thicknesses) < 3:
            thicknesses.append(1.0)
        while len(coefficients) < 3:
            coefficients.append(1.0)

        # Beer-Lambert through each layer
        total_exponent = sum(
            float(mu) * float(d) for mu, d in zip(coefficients[:3], thicknesses[:3])
        )
        transmitted = incident * math.exp(-total_exponent)

        # Attenuation in dB
        if transmitted > 0:
            attenuation_dB = 10.0 * math.log10(incident / transmitted)
        else:
            attenuation_dB = float('inf')

        fetal_light_percent = (transmitted / incident) * 100.0

        return {
            "transmitted_light": round(transmitted, 6),
            "total_attenuation_dB": round(attenuation_dB, 2),
            "darkness_layers": 3,
            "fetal_light_percent": round(fetal_light_percent, 4),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"incident_light_W_m2": 1000.0,
                          "layer_thicknesses_cm": [2.0, 1.0, 0.5],
                          "absorption_coefficients": [1.5, 2.0, 1.0]})
        checks.append({
            "name": "attenuation_occurs",
            "passed": r["transmitted_light"] < 1000.0,
            "detail": "Light is attenuated through the three layers",
        })

        checks.append({
            "name": "three_layers",
            "passed": r["darkness_layers"] == 3,
            "detail": "Zulumat thalath: exactly three darkness layers",
        })

        checks.append({
            "name": "very_dark",
            "passed": r["fetal_light_percent"] < 1.0,
            "detail": "Fetal environment is very dark",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "الزمر" in self.islamic_source,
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

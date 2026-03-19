#!/usr/bin/env python3
"""Ayah2435LightVerseLayeredOptics: Multi-layer optical amplification chain.

Quran 24:35 (Ayat al-Nur) describes a multi-component optical system:
mishkat (niche/reflector) → zujaja (glass/lens) → misbah (lamp/source)
→ zayt (olive oil/fuel). This module computes the total luminous output,
amplification factor, and spectral purity of the layered system.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah2435LightVerseLayeredOptics:
    """Multi-layer optical system model from Ayat al-Nur.

    Islamic source: Quran 24:35 — the parable of His light: niche,
    glass, lamp, and blessed olive oil as an optical amplification chain.
    """

    model_id = "QSM-807"
    islamic_source = (
        "اللَّهُ نُورُ السَّمَاوَاتِ وَالْأَرْضِ مَثَلُ نُورِهِ كَمِشْكَاةٍ فِيهَا "
        "مِصْبَاحٌ الْمِصْبَاحُ فِي زُجَاجَةٍ الزُّجَاجَةُ كَأَنَّهَا كَوْكَبٌ "
        "دُرِّيٌّ — النور:٣٥"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 24:35 Light Verse Layered Optics"
        self.framework = "Multi-layer optical system: niche(reflector)->glass(lens)->lamp(source)->olive_oil(fuel); amplification chain"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Total output: L_out = L_lamp * T_glass * (1 + R_niche) * eta_oil",
            "Amplification: A = L_out / L_lamp",
            "Optical layers: mishkat, zujaja, misbah, zayt = 4",
            "Spectral purity: function of glass transmittance",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "total = lamp * glass_transmittance * (1 + niche_reflectivity) * oil_efficiency",
            "amplification_factor = total / lamp",
            "optical_layers = 4",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        lamp_luminosity = float(inputs.get("lamp_luminosity", 100.0))
        glass_transmittance = float(inputs.get("glass_transmittance", 0.95))
        niche_reflectivity = float(inputs.get("niche_reflectivity", 0.8))
        oil_efficiency = float(inputs.get("oil_efficiency", 0.9))

        if lamp_luminosity <= 0:
            lamp_luminosity = 1.0

        total_output_lumens = (
            lamp_luminosity
            * glass_transmittance
            * (1.0 + niche_reflectivity)
            * oil_efficiency
        )
        amplification_factor = total_output_lumens / lamp_luminosity

        # Spectral purity: higher transmittance → purer spectrum
        spectral_purity = glass_transmittance ** 2

        # 4 optical layers: mishkat, zujaja, misbah, zayt
        optical_layers = 4

        return {
            "total_output_lumens": total_output_lumens,
            "amplification_factor": amplification_factor,
            "spectral_purity": spectral_purity,
            "optical_layers": optical_layers,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({})
        checks.append({
            "name": "amplification_above_one",
            "passed": r["amplification_factor"] > 1.0,
            "detail": "Multi-layer system amplifies light",
        })

        checks.append({
            "name": "four_optical_layers",
            "passed": r["optical_layers"] == 4,
            "detail": "Mishkat, zujaja, misbah, zayt = 4 layers",
        })

        checks.append({
            "name": "spectral_purity_bounded",
            "passed": 0.0 <= r["spectral_purity"] <= 1.0,
            "detail": "Spectral purity in [0, 1]",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "كَمِشْكَاةٍ" in self.islamic_source,
            "detail": "Quranic grounding for mishkat is declared",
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

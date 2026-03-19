#!/usr/bin/env python3
"""Ayah1666MilkProductionPathway: Biochemical pathway from feed to pure milk.

The Quran describes milk as emerging pure (khalisan) between farth (intestinal
content/digestion) and dam (blood) — a remarkably accurate description of the
biological pathway: digestion -> blood absorption -> mammary filtration -> milk.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah1666MilkProductionPathway:
    """Biochemical milk production pathway model from Quran 16:66."""

    model_id = "QSM-821"
    islamic_source = (
        "وَإِنَّ لَكُمْ فِي الْأَنْعَامِ لَعِبْرَةً نُّسْقِيكُم مِّمَّا فِي بُطُونِهِ "
        "مِن بَيْنِ فَرْثٍ وَدَمٍ لَبَنًا خَالِصًا سَائِغًا لِّلشَّارِبِينَ — النحل:٦٦"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 16:66 Milk Production Pathway"
        self.framework = (
            "Biochemical pathway: digestion(farth)->blood absorption->mammary gland "
            "filtration->pure milk"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Sequential filtration: milk = feed * E_d * E_b * E_m * yield_factor",
            "Fat synthesis in mammary gland from blood precursors",
            "Protein filtration: casein synthesis from amino acids in blood",
            "Purity index: 1 - contamination_rate",
            "Between farth and dam: intermediate extraction pathway",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "milk_volume = feed_kg * digestion_eff * blood_absorption * mammary_filt * 0.04",
            "fat_percent = base_fat * (1 + mammary_filtration)",
            "protein_percent = base_protein * blood_absorption",
            "purity_index = 1 - (1 - digestion_eff) * (1 - mammary_filt)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute milk production from feed inputs.

        Parameters
        ----------
        inputs:
            feed_kg              : float — feed intake in kg
            digestion_efficiency : float — fraction digested [0,1]
            blood_absorption_rate: float — fraction absorbed into blood [0,1]
            mammary_filtration   : float — mammary gland filtration efficiency [0,1]

        Returns
        -------
        dict with milk_volume_liters, fat_percent, protein_percent, purity_index
        """
        feed_kg = float(inputs.get("feed_kg", 10.0))
        digestion_eff = float(inputs.get("digestion_efficiency", 0.65))
        blood_absorption = float(inputs.get("blood_absorption_rate", 0.80))
        mammary_filt = float(inputs.get("mammary_filtration", 0.90))

        # Clamp to valid ranges
        for val_name in ['digestion_eff', 'blood_absorption', 'mammary_filt']:
            val = locals()[val_name]
            if val < 0:
                locals()[val_name]  # just use 0
            if val > 1:
                locals()[val_name]  # cap at 1
        digestion_eff = max(0.0, min(1.0, digestion_eff))
        blood_absorption = max(0.0, min(1.0, blood_absorption))
        mammary_filt = max(0.0, min(1.0, mammary_filt))
        feed_kg = max(0.0, feed_kg)

        # Milk production
        milk_volume = feed_kg * digestion_eff * blood_absorption * mammary_filt * 0.04

        # Composition
        fat_percent = 3.5 * (1 + mammary_filt) / 2.0
        protein_percent = 3.2 * blood_absorption

        # Purity: how well contaminants are removed through the pathway
        contamination = (1 - digestion_eff) * (1 - mammary_filt)
        purity_index = 1.0 - contamination

        return {
            "milk_volume_liters": round(milk_volume, 4),
            "fat_percent": round(fat_percent, 2),
            "protein_percent": round(protein_percent, 2),
            "purity_index": round(purity_index, 4),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"feed_kg": 10.0, "digestion_efficiency": 0.65,
                           "blood_absorption_rate": 0.80, "mammary_filtration": 0.90})
        checks.append({
            "name": "positive_milk",
            "passed": r1["milk_volume_liters"] > 0,
            "detail": "Milk volume is positive for valid inputs",
        })

        checks.append({
            "name": "purity_high",
            "passed": r1["purity_index"] > 0.9,
            "detail": "Khalisan: purity is high with good filtration",
        })

        r2 = self.compute({"feed_kg": 20.0, "digestion_efficiency": 0.65,
                           "blood_absorption_rate": 0.80, "mammary_filtration": 0.90})
        checks.append({
            "name": "more_feed_more_milk",
            "passed": r2["milk_volume_liters"] > r1["milk_volume_liters"],
            "detail": "More feed produces more milk",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "النحل" in self.islamic_source,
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

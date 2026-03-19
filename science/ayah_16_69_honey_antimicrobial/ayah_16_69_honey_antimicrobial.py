#!/usr/bin/env python3
"""Ayah1669HoneyAntimicrobial: Honey as antimicrobial healing agent.

The Quran declares honey contains shifa (healing) for people. This model
quantifies antimicrobial activity through osmotic pressure, pH, and hydrogen
peroxide generation — the three primary mechanisms of honey's bactericidal action.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah1669HoneyAntimicrobial:
    """Antimicrobial activity model for honey from Quran 16:69."""

    model_id = "QSM-822"
    islamic_source = (
        "يَخْرُجُ مِن بُطُونِهَا شَرَابٌ مُّخْتَلِفٌ أَلْوَانُهُ فِيهِ شِفَاءٌ لِّلنَّاسِ — النحل:٦٩"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 16:69 Honey Antimicrobial"
        self.framework = (
            "Antimicrobial activity: hydrogen peroxide generation, osmotic pressure, "
            "low pH; MIC (minimum inhibitory concentration)"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Osmotic pressure: pi = (sugar/100) * (27.7 * 1000/180) atm",
            "Bactericidal condition: pH < 4.0 AND osmotic > 100 atm",
            "Shifa index: min(1.0, (1/pH + h2o2/100 + osmotic/500) / 3)",
            "MIC: minimum honey concentration for bacterial inhibition",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "osmotic_pressure = sugar_content/100 * 27.7 * 1000/180",
            "bactericidal = (pH < 4.0) and (osmotic > 100)",
            "shifa_index = min(1.0, (1/pH + h2o2_ppm/100 + osmotic/500) / 3)",
            "MIC_percent = 20 / (1 + h2o2_ppm/50)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute honey antimicrobial properties.

        Parameters
        ----------
        inputs:
            honey_concentration_percent: float — honey concentration
            pH                         : float — pH value
            h2o2_ppm                   : float — hydrogen peroxide in ppm
            sugar_content_percent      : float — sugar content percentage

        Returns
        -------
        dict with osmotic_pressure_atm, bactericidal, MIC_percent, shifa_index
        """
        concentration = float(inputs.get("honey_concentration_percent", 80.0))
        pH = float(inputs.get("pH", 3.5))
        h2o2 = float(inputs.get("h2o2_ppm", 50.0))
        sugar = float(inputs.get("sugar_content_percent", 80.0))

        pH = max(0.1, pH)
        sugar = max(0.0, min(100.0, sugar))
        h2o2 = max(0.0, h2o2)

        # Osmotic pressure (van't Hoff-like for sugar solution)
        osmotic_pressure = (sugar / 100.0) * 27.7 * 1000.0 / 180.0

        # Bactericidal assessment
        bactericidal = (pH < 4.0) and (osmotic_pressure > 100.0)

        # Minimum inhibitory concentration
        mic = 20.0 / (1.0 + h2o2 / 50.0)

        # Shifa index — composite healing measure
        shifa_index = min(1.0, (1.0 / pH + h2o2 / 100.0 + osmotic_pressure / 500.0) / 3.0)

        return {
            "osmotic_pressure_atm": round(osmotic_pressure, 2),
            "bactericidal": bactericidal,
            "MIC_percent": round(mic, 2),
            "shifa_index": round(shifa_index, 4),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"pH": 3.5, "h2o2_ppm": 50.0, "sugar_content_percent": 80.0})
        checks.append({
            "name": "osmotic_positive",
            "passed": r["osmotic_pressure_atm"] > 0,
            "detail": "Osmotic pressure is positive for sugary honey",
        })

        checks.append({
            "name": "bactericidal_true",
            "passed": r["bactericidal"] is True,
            "detail": "High-quality honey is bactericidal",
        })

        checks.append({
            "name": "shifa_range",
            "passed": 0.0 <= r["shifa_index"] <= 1.0,
            "detail": "Shifa index is normalized",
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

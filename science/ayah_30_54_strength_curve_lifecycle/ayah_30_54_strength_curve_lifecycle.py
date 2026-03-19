#!/usr/bin/env python3
"""Ayah3054StrengthCurveLifecycle: Life strength curve — weakness to strength to weakness.

The Quran describes three phases: initial weakness (daaf), then strength (quwwa),
then weakness and grey hair (shayba). Modelled as an inverted-U curve.
"""
from typing import Any, Dict, List, Optional
import math


class Ayah3054StrengthCurveLifecycle:
    """Life strength curve model from Quran 30:54."""

    model_id = "QSM-825"
    islamic_source = (
        "اللَّهُ الَّذِي خَلَقَكُم مِّن ضَعْفٍ ثُمَّ جَعَلَ مِن بَعْدِ ضَعْفٍ قُوَّةً "
        "ثُمَّ جَعَلَ مِن بَعْدِ قُوَّةٍ ضَعْفًا وَشَيْبَةً — الروم:٥٤"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ayah 30:54 Strength Curve Lifecycle"
        self.framework = (
            "Life strength curve: weakness->strength->weakness+old_age; "
            "inverted-U (beta distribution) model"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Inverted-U strength curve: S(a) = S_max * (a/p)^2 * exp(2*(1-a/p))",
            "Three phases: daaf_1 (0-15), quwwa (15-50), daaf_2 (50+)",
            "Shayba index: max(0, (age-60)/40) — grey hair onset",
            "Decline rate: dS/da for age > peak_age",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "strength = max_strength * (age/peak)^2 * exp(2*(1 - age/peak))",
            "phase = 'daaf_1' if age < 15, 'quwwa' if 15-50, 'daaf_2' if 50+",
            "shayba_index = max(0, (age - 60) / 40)",
            "decline_rate = |dS/da| for age > peak",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute strength at a given age.

        Parameters
        ----------
        inputs:
            age_years    : float — current age
            peak_age     : float — age of peak strength (default 30)
            max_strength : float — maximum strength value (default 100)

        Returns
        -------
        dict with strength, phase, decline_rate, shayba_index
        """
        age = float(inputs.get("age_years", 40.0))
        peak = float(inputs.get("peak_age", 30.0))
        max_s = float(inputs.get("max_strength", 100.0))

        age = max(0.0, age)
        peak = max(1.0, peak)
        max_s = max(0.0, max_s)

        # Strength curve: (age/peak)^2 * exp(2*(1 - age/peak))
        ratio = age / peak
        if ratio > 0:
            strength = max_s * (ratio ** 2) * math.exp(2.0 * (1.0 - ratio))
        else:
            strength = 0.0

        strength = max(0.0, strength)

        # Phase classification
        if age < 15:
            phase = "daaf_1"
        elif age <= 50:
            phase = "quwwa"
        else:
            phase = "daaf_2"

        # Decline rate (derivative magnitude for age > peak)
        if age > peak:
            dr = ratio
            decline_rate = max_s * 2.0 * (dr ** 2) * math.exp(2.0 * (1.0 - dr)) * abs(1.0 / peak - 1.0 / peak * dr) if dr > 0 else 0.0
            # Simplified: use numerical approximation
            eps = 0.1
            r2 = (age + eps) / peak
            s2 = max_s * (r2 ** 2) * math.exp(2.0 * (1.0 - r2))
            decline_rate = abs(strength - s2) / eps
        else:
            decline_rate = 0.0

        # Shayba index
        shayba_index = max(0.0, (age - 60.0) / 40.0)

        return {
            "strength": round(strength, 4),
            "phase": phase,
            "decline_rate": round(decline_rate, 4),
            "shayba_index": round(shayba_index, 4),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r_young = self.compute({"age_years": 5.0})
        r_peak = self.compute({"age_years": 30.0})
        r_old = self.compute({"age_years": 80.0})

        checks.append({
            "name": "peak_strongest",
            "passed": r_peak["strength"] > r_young["strength"] and r_peak["strength"] > r_old["strength"],
            "detail": "Strength peaks at quwwa phase",
        })

        checks.append({
            "name": "three_phases",
            "passed": r_young["phase"] == "daaf_1" and r_peak["phase"] == "quwwa" and r_old["phase"] == "daaf_2",
            "detail": "Three Quranic life phases are represented",
        })

        checks.append({
            "name": "shayba_old_age",
            "passed": r_old["shayba_index"] > 0,
            "detail": "Shayba index is positive in old age",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "الروم" in self.islamic_source,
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

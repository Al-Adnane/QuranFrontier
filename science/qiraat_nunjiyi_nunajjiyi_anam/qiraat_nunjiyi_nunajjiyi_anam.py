#!/usr/bin/env python3
"""QiraatNunjiyiNunajjiyiAnam: Form II intensive vs Form IV simple causative.

Surah Al-An'am 6:86 has two readings:
  - nunajji (نُنَجِّي): Form II — intensive/pluractional saving (repeated, thorough)
  - nunji (نُنجِي): Form IV — simple causative saving (single act)

Form II (fa''ala) conveys intensity, repetition, or thoroughness.
Form IV (af'ala) conveys a single causative event.
"""
from typing import Any, Dict, List, Optional


class QiraatNunjiyiNunajjiyiAnam:
    """Form II vs Form IV semantic algebra for nunjiyi/nunajjiyi in Al-An'am 6:86.

    Islamic source: سورة الأنعام:٨٦ — نُنجِي (حمزة: Form IV) vs نُنَجِّي (الجمهور: Form II)
    — النشر في القراءات العشر
    """

    model_id = "QSM-706"
    islamic_source = (
        "سورة الأنعام:٨٦ — نُنجِي (حمزة: Form IV إنجاء مرة) vs نُنَجِّي (الجمهور: Form II تنجية مكررة مؤكدة) "
        "— النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Nunjiyi Nunajjiyi Anam"
        self.framework = "Form II (intensive/pluractional) vs Form IV (simple causative) semantic algebra"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Form II: fa''ala = intensify(V) + pluractional(V)",
            "Form IV: af'ala = causativize(V)",
            "Intensity ratio: II_score / IV_score = 1.5",
            "Theological weight: proportional to intensity_score",
            "Aspect: Form II = iterative/extensive; Form IV = punctual/singular",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Form_II(V) = Plural_act(V) + Intensive(V)",
            "Form_IV(V) = Causativize(V)",
            "Intensity_ratio = II_score / IV_score",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute semantic intensity for nunjiyi/nunajjiyi.

        Parameters
        ----------
        inputs:
            form      : str — "ii_intensive" or "iv_simple"
            iterations: int — number of saving actions (default 1)

        Returns
        -------
        dict with keys:
            intensity_score  : float — semantic intensity measure
            semantic_type    : str   — "intensive_plural" or "simple_causative"
            aspect           : str   — "iterative" or "punctual"
            theological_weight: float — proportional theological significance
        """
        form: str = inputs.get("form", "ii_intensive")
        iterations: int = int(inputs.get("iterations", 1))

        if iterations < 1:
            iterations = 1

        if form == "ii_intensive":
            intensity_score = iterations * 1.5
            semantic_type = "intensive_plural"
            aspect = "iterative"
        else:  # iv_simple
            intensity_score = iterations * 1.0
            semantic_type = "simple_causative"
            aspect = "punctual"

        theological_weight = intensity_score / (iterations * 2.0)  # normalize

        return {
            "intensity_score": round(intensity_score, 6),
            "semantic_type": semantic_type,
            "aspect": aspect,
            "theological_weight": round(theological_weight, 6),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_ii = self.compute({"form": "ii_intensive", "iterations": 3})
        r_iv = self.compute({"form": "iv_simple", "iterations": 3})

        # Check 1: Form II more intense than Form IV
        checks.append({
            "name": "form_ii_higher_intensity",
            "passed": r_ii["intensity_score"] > r_iv["intensity_score"],
            "detail": "Form II produces higher intensity score than Form IV",
        })

        # Check 2: intensity ratio = 1.5
        checks.append({
            "name": "intensity_ratio",
            "passed": abs(r_ii["intensity_score"] / r_iv["intensity_score"] - 1.5) < 1e-6,
            "detail": "Intensity ratio of Form II to Form IV is 1.5",
        })

        # Check 3: Form II → iterative aspect
        checks.append({
            "name": "form_ii_iterative",
            "passed": r_ii["aspect"] == "iterative",
            "detail": "Form II has iterative aspect",
        })

        # Check 4: Form IV → punctual aspect
        checks.append({
            "name": "form_iv_punctual",
            "passed": r_iv["aspect"] == "punctual",
            "detail": "Form IV has punctual aspect",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الأنعام" in self.islamic_source,
            "detail": "Islamic source references Al-An'am",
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
                verse_key = f"{m.group(1)}:{m.group(2)}"
                return {'qiraat_variants': cc.get_qiraat_variants(verse_key)}
            return {'qiraat_variants': cc.get_qiraat_variants('1:1')}
        except Exception:
            return {}

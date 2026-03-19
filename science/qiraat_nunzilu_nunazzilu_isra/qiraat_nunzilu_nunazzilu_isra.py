#!/usr/bin/env python3
"""QiraatNunziluNunazzilulIsra: Gradual vs instantaneous revelation temporal aspect algebra.

Surah Al-Isra 17:106 (and related verses) presents two readings modeling revelation temporality:
  - nazzalna (نَزَّلْنَاهُ): Form II — gradual, continuous revelation over 23 years
  - anzalna (أَنزَلْنَاهُ): Form IV — instantaneous/complete descent (Laylat al-Qadr)

Form II (taf'il) denotes gradual, repeated, distributed action.
Form IV (if'al) denotes a single, complete causative event.
"""
from typing import Any, Dict, List, Optional


class QiraatNunziluNunazzilulIsra:
    """Temporal aspect algebra for gradual/instantaneous revelation in Al-Isra 17:106.

    Islamic source: سورة الإسراء:١٠٦ — نَزَّلْنَاهُ (Form II: نزول تدريجي) vs أَنزَلْنَاهُ (Form IV: نزول دفعي)
    — النشر في القراءات العشر
    """

    model_id = "QSM-707"
    islamic_source = (
        "سورة الإسراء:١٠٦ — نَزَّلْنَاهُ (Form II: نزول تدريجي) vs أَنزَلْنَاهُ (Form IV: نزول دفعي) "
        "— النشر في القراءات العشر"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _ONE_NIGHT_YEARS = 0.003  # ~1 night ≈ 1/365 year

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qiraat Nunzilu Nunazzilu Isra"
        self.framework = "Gradual vs instantaneous revelation: temporal aspect algebra"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Form II (nazzala): d(Quran)/dt = constant rate over 23 years",
            "Form IV (anzala): Delta(Quran) = total at t=0 (Laylat al-Qadr)",
            "Gradual model: verses_per_year = total / 23",
            "Instant model: verses_per_year = total / (1/365)",
            "Completeness: 1.0 for both models at t=final",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Form_II => d(Quran)/dt = constant_rate",
            "Form_IV => Delta(Quran) = total at t=0",
            "Gradual: Box^n(phi) where n=23*365 steps",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute revelation rate and model properties.

        Parameters
        ----------
        inputs:
            form         : str   — "ii_gradual" or "iv_instant"
            duration_years: float — years of gradual revelation (default 23)
            total_verses  : int   — total Quranic verses (default 6236)

        Returns
        -------
        dict with keys:
            verses_per_year  : float — rate of revelation
            aspect           : str   — "gradual" or "instantaneous"
            revelation_model : str   — description of the revelation model
            completeness     : float — completeness at end of period [0, 1]
        """
        form: str = inputs.get("form", "ii_gradual")
        duration_years: float = float(inputs.get("duration_years", 23.0))
        total_verses: int = int(inputs.get("total_verses", 6236))

        if duration_years <= 0:
            duration_years = 23.0

        if form == "ii_gradual":
            verses_per_year = total_verses / duration_years
            aspect = "gradual"
            revelation_model = "continuous_piecemeal_over_23_years"
        else:  # iv_instant
            verses_per_year = total_verses / self._ONE_NIGHT_YEARS
            aspect = "instantaneous"
            revelation_model = "complete_descent_on_laylat_al_qadr"

        completeness = 1.0  # both models deliver full Quran

        return {
            "verses_per_year": round(verses_per_year, 2),
            "aspect": aspect,
            "revelation_model": revelation_model,
            "completeness": completeness,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_grad = self.compute({"form": "ii_gradual", "duration_years": 23.0, "total_verses": 6236})
        r_inst = self.compute({"form": "iv_instant", "duration_years": 23.0, "total_verses": 6236})

        # Check 1: instant model has far higher rate
        checks.append({
            "name": "instant_higher_rate",
            "passed": r_inst["verses_per_year"] > r_grad["verses_per_year"],
            "detail": "Instantaneous model has much higher verses-per-year rate",
        })

        # Check 2: gradual → gradual aspect
        checks.append({
            "name": "gradual_aspect",
            "passed": r_grad["aspect"] == "gradual",
            "detail": "Form II reading yields gradual aspect",
        })

        # Check 3: instant → instantaneous aspect
        checks.append({
            "name": "instant_aspect",
            "passed": r_inst["aspect"] == "instantaneous",
            "detail": "Form IV reading yields instantaneous aspect",
        })

        # Check 4: completeness = 1.0 for both
        checks.append({
            "name": "completeness_full",
            "passed": r_grad["completeness"] == 1.0 and r_inst["completeness"] == 1.0,
            "detail": "Both models deliver complete revelation",
        })

        # Check 5: Islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "الإسراء" in self.islamic_source,
            "detail": "Islamic source references Al-Isra",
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

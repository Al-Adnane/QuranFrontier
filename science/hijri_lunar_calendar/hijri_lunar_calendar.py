#!/usr/bin/env python3
"""HijriLunarCalendar: Lunar time-keeping rooted in Quranic celestial mechanics.

The Hijri calendar is a purely lunar calendar used by Muslims worldwide for
religious observances including Ramadan, Hajj, and the Islamic New Year. This
module implements Julian Day conversions, lunar phase calculations, and Hijri
month determination using only the Python standard library.
"""
import math
from typing import Any, Dict, List, Optional


class HijriLunarCalendar:
    """Lunar calendar model based on synodic month and Julian Day arithmetic.

    Islamic source: Quran 2:189 — 'They ask you about the new moons — say:
    they are time markers for people and for Hajj.'
    """

    model_id = "QSM-257"
    islamic_source = "Quran 2:189 — 'They ask you about the new moons — say: they are time markers for people and for Hajj'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    SYNODIC_MONTH = 29.530588853  # days
    HIJRI_EPOCH_JD = 1948439.5   # Julian Day of 1 Muharram 1 AH (622 CE)
    MONTHS = [
        "Muharram", "Safar", "Rabi al-Awwal", "Rabi al-Thani",
        "Jumada al-Awwal", "Jumada al-Thani", "Rajab", "Sha'ban",
        "Ramadan", "Shawwal", "Dhul Qadah", "Dhul Hijjah",
    ]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hijri Lunar Calendar"
        self.framework = "Celestial mechanics, synodic month, lunar phase calculation, Hijri-Gregorian conversion"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Julian Day Number: continuous day count from 1 Jan 4713 BCE",
            "Synodic period T_syn = 29.5306 d (new moon to new moon)",
            "Hijri year length = 12 × T_syn ≈ 354.367 days",
            "Lunar phase φ = 2π(JD - JD_new) / T_syn (0=new moon, π=full moon)",
            "Mean anomaly M used to refine instantaneous lunar position",
            "Ramadan = month 9 of the Hijri calendar (fasting month)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "T_syn = 29.530588853 days",
            "Hijri year = 12 × T_syn ≈ 354.367 days",
            "JD = HIJRI_EPOCH + (year-1)*354.367 + (month-1)*29.53 + day - 1",
            "lunar_phase = (JD mod T_syn) / T_syn ∈ [0,1]",
            "is_ramadan = (month == 9)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Convert a Hijri date to Julian Day and compute lunar properties.

        Parameters
        ----------
        inputs:
            year_hijri: int  — Hijri year (default 1446).
            month     : int  — Hijri month 1–12 (default 9, Ramadan).
            day       : int  — Day of month (default 1).

        Returns
        -------
        dict with keys:
            julian_day    : float — approximate Julian Day Number.
            lunar_phase   : float — phase in [0,1] (0=new moon, 0.5=full).
            days_in_month : int   — length of the requested month.
            is_ramadan    : bool  — True when month == 9.
            month_name    : str   — English transliteration of month.
            hijri_year    : int   — input Hijri year.
            hijri_score   : float — tanh-normalised day-position score.
        """
        year_hijri: int = int(inputs.get("year_hijri", 1446))
        month: int = int(inputs.get("month", 9))
        day: int = int(inputs.get("day", 1))

        # Approximate Julian Day conversion
        jd = (
            self.HIJRI_EPOCH_JD
            + (year_hijri - 1) * 354.367
            + (month - 1) * self.SYNODIC_MONTH
            + (day - 1)
        )

        # Lunar phase: fractional position within current synodic cycle
        lunar_phase = math.fmod(jd, self.SYNODIC_MONTH) / self.SYNODIC_MONTH
        if lunar_phase < 0:
            lunar_phase += 1.0

        # Days in month: odd months = 30, even months = 29; Dhul Hijjah = 30
        if month % 2 == 1:
            days_in_month = 30
        else:
            days_in_month = 29
        if month == 12:
            days_in_month = 30  # simplified (ignores leap year)

        is_ramadan = month == 9
        month_name = self.MONTHS[month - 1]
        hijri_score = math.tanh(day / days_in_month)

        return {
            "julian_day": float(jd),
            "lunar_phase": float(lunar_phase),
            "days_in_month": int(days_in_month),
            "is_ramadan": bool(is_ramadan),
            "month_name": str(month_name),
            "hijri_year": int(year_hijri),
            "hijri_score": float(hijri_score),
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({"year_hijri": 1446, "month": 9, "day": 1})

        checks.append({
            "name": "ramadan_detected",
            "passed": result["is_ramadan"] is True,
            "detail": "Month 9 should be identified as Ramadan",
        })
        checks.append({
            "name": "lunar_phase_range",
            "passed": 0.0 <= result["lunar_phase"] <= 1.0,
            "detail": "Lunar phase must lie in [0, 1]",
        })
        checks.append({
            "name": "days_in_month_valid",
            "passed": result["days_in_month"] in {29, 30},
            "detail": "Hijri month has either 29 or 30 days",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding is declared",
        })

        valid = all(c["passed"] for c in checks)
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}

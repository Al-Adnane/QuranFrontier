#!/usr/bin/env python3
"""AsbabFastingNightPermission: Temporal constraint relaxation model (QSM-741).

Occasion of Revelation: Al-Baqarah 2:187. Early Muslims refrained from
intimacy after sleeping during Ramadan nights, believing such contact was
prohibited once they had slept. The verse was revealed granting permission
during the night hours, lifting the earlier restrictive understanding.
Modelled as a temporal conditional probability P(action|time_window).
"""
from typing import Any, Dict, List, Optional, Tuple


class AsbabFastingNightPermission:
    """Temporal permission model for fasting-related rulings.

    Islamic source: أسباب نزول البقرة:١٨٧ — كان الصحابة يمتنعون عن الرفث
    بعد النوم — أسباب النزول للواحدي.
    """

    model_id = "QSM-741"
    islamic_source = (
        "أسباب نزول البقرة:١٨٧ — كان الصحابة يمتنعون عن الرفث بعد النوم "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    # Approximate time boundaries (24-hour clock)
    SUNSET_TIME = 18.0   # Maghrib (~6 PM)
    FAJR_TIME = 4.5      # Fajr (~4:30 AM)

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Fasting Night Permission"
        self.framework = (
            "Temporal constraint relaxation: conditional probability update P(action|time_window)"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Time domain: T = [0, 24) hours",
            "Night window: N = [sunset, 24) ∪ [0, fajr]",
            "P(permitted | t) = 1 if t ∈ N else 0 (for intimacy during Ramadan)",
            "Fasting window: F = (fajr, sunset)",
            "Temporal constraint relaxation: ΔP = P_after_revelation - P_before",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "in_night = (time >= sunset) or (time <= fajr)",
            "p_permission = 1.0 if in_night and fasting_day else (0.0 if fasting_day else 1.0)",
            "time_window = (18.0, 4.5)  # approximate sunset to fajr",
            "constraint_type = 'temporal' if fasting_day else 'none'",
        ]

    def _is_night_time(self, time_of_day: float) -> bool:
        """Return True if time is within the permitted night window."""
        return time_of_day >= self.SUNSET_TIME or time_of_day <= self.FAJR_TIME

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute permission status for an action during fasting.

        Parameters
        ----------
        inputs:
            time_of_day : float — hour of day [0, 24).
            fasting_day : bool  — whether today is a fasting day.
            action      : str   — description of the action being evaluated.

        Returns
        -------
        dict with keys:
            permitted       : bool  — whether action is permitted at this time.
            time_window     : tuple — (sunset, fajr) approximate window.
            p_permission    : float — probability/certainty of permission [0, 1].
            constraint_type : str   — type of constraint in effect.
        """
        time_of_day: float = float(inputs.get("time_of_day", 20.0))
        fasting_day: bool = bool(inputs.get("fasting_day", True))
        _action: str = str(inputs.get("action", "intimacy"))

        # Clamp time
        time_of_day = time_of_day % 24.0

        in_night = self._is_night_time(time_of_day)

        if fasting_day:
            permitted = in_night
            p_permission = 1.0 if in_night else 0.0
            constraint_type = "temporal_fasting"
        else:
            permitted = True
            p_permission = 1.0
            constraint_type = "none"

        time_window: Tuple[float, float] = (self.SUNSET_TIME, self.FAJR_TIME)

        return {
            "permitted": permitted,
            "time_window": time_window,
            "p_permission": p_permission,
            "constraint_type": constraint_type,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: midday during fasting → not permitted
        r_day = self.compute({"time_of_day": 12.0, "fasting_day": True, "action": "intimacy"})
        checks.append({
            "name": "fasting_daytime_forbidden",
            "passed": r_day["permitted"] is False and r_day["p_permission"] == 0.0,
            "detail": "Intimacy during fasting hours is not permitted",
        })

        # Check 2: night during fasting → permitted
        r_night = self.compute({"time_of_day": 22.0, "fasting_day": True, "action": "intimacy"})
        checks.append({
            "name": "fasting_nighttime_permitted",
            "passed": r_night["permitted"] is True and r_night["p_permission"] == 1.0,
            "detail": "Intimacy at night during Ramadan is permitted",
        })

        # Check 3: non-fasting day → always permitted
        r_nonfasting = self.compute({"time_of_day": 12.0, "fasting_day": False})
        checks.append({
            "name": "non_fasting_always_permitted",
            "passed": r_nonfasting["permitted"] is True,
            "detail": "No constraint on non-fasting days",
        })

        # Check 4: time_window tuple returned
        checks.append({
            "name": "time_window_present",
            "passed": isinstance(r_day["time_window"], tuple) and len(r_day["time_window"]) == 2,
            "detail": "Time window is a 2-tuple",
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
                return {'asbab': cc.get_asbab(verse_key)}
            return {'asbab': {}}
        except Exception:
            return {}

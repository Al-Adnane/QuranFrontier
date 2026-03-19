#!/usr/bin/env python3
"""MorphoIsmZamanTimeModality: Arabic ism al-zaman (time noun) as temporal reference frame.

The Arabic time noun (اسم الزمان) uses the same pattern (مَفْعَل / مَفْعِل) as place nouns
but designates temporal reference frames. Modelled using interval temporal logic:
- Cyclical times (mawsim/season): periodicity = 365 days
- Linear/appointed times (mawid): non-recurring, periodicity = 0
- Sacred times (mawsim al-hajj): high sacredness score
"""
from typing import Any, Dict, List, Optional


class MorphoIsmZamanTimeModality:
    """Ism al-zaman modelled as temporal reference frame with interval logic.

    Islamic source: اسم الزمان (مَفْعَل/مَفْعِل) — وقت الفعل —
    الكتاب لسيبويه
    """

    model_id = "QSM-773"
    islamic_source = (
        "اسم الزمان (مَفْعَل/مَفْعِل) — وقت الفعل — الكتاب لسيبويه"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _TIME_TYPE_MAP = {
        "cyclical": ("cyclic_interval",  365.0, 0.5),
        "linear":   ("point_interval",   0.0,   0.3),
        "sacred":   ("sacred_interval",  365.0, 1.0),
    }

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Morpho Ism Zaman Time Modality"
        self.framework = (
            "Temporal modality: time nouns as reference frames in interval temporal logic"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Interval temporal logic: [t_start, t_end]",
            "Cyclical interval: repeats with period P",
            "Point interval: unique occurrence (P = 0)",
            "Sacred interval: high sacredness score",
            "periodicity = 0 for non-recurring events",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "cyclical → periodicity = 365",
            "linear → periodicity = 0",
            "sacred → sacredness = 1.0",
            "interval_type ∈ {cyclic_interval, point_interval, sacred_interval}",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Classify time noun by interval type and periodicity.

        Parameters
        ----------
        inputs:
            root      : str   — triconsonantal root.
            time_type : str   — 'cyclical' | 'linear' | 'sacred'.
            duration  : float — duration of the time interval.

        Returns
        -------
        dict with keys:
            time_name    : str   — constructed time noun name.
            interval_type: str   — type of temporal interval.
            periodicity  : float — recurrence period (0 = non-recurring).
            sacredness   : float — [0, 1] sacredness of time.
        """
        root: str = inputs.get("root", "w-s-m")
        time_type: str = inputs.get("time_type", "cyclical")
        duration: float = float(inputs.get("duration", 30.0))

        if time_type not in self._TIME_TYPE_MAP:
            time_type = "linear"

        interval_type, periodicity, sacredness = self._TIME_TYPE_MAP[time_type]
        time_name = f"m-{root}-{time_type}"

        return {
            "time_name": time_name,
            "interval_type": interval_type,
            "periodicity": periodicity,
            "sacredness": sacredness,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"root": "w-s-m", "time_type": "cyclical", "duration": 365.0})
        checks.append({
            "name": "cyclical_periodicity",
            "passed": r1["periodicity"] == 365.0,
            "detail": "Cyclical time has 365-day periodicity",
        })

        r2 = self.compute({"root": "w-d-a", "time_type": "linear", "duration": 1.0})
        checks.append({
            "name": "linear_zero_periodicity",
            "passed": r2["periodicity"] == 0.0,
            "detail": "Linear time has zero periodicity (non-recurring)",
        })

        r3 = self.compute({"root": "h-j-j", "time_type": "sacred", "duration": 30.0})
        checks.append({
            "name": "sacred_max_sacredness",
            "passed": r3["sacredness"] == 1.0,
            "detail": "Sacred time has maximum sacredness",
        })

        checks.append({
            "name": "islamic_source_present",
            "passed": "سيبويه" in self.islamic_source,
            "detail": "Sibawayhi grounding declared",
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

#!/usr/bin/env python3
"""AsbabMuzamilSleepOptimization: Circadian optimization model (QSM-755).

Occasion of Revelation: Al-Muzzammil 73:1. The early verses commanded the
Prophet (peace be upon him) and his companions to stand in night prayer (qiyam
al-layl) for extended hours. Later the verse was relaxed to accommodate human
biological needs. Modelled as a circadian optimization problem balancing sleep
debt constraint against night prayer utility.
"""
from typing import Any, Dict, List, Optional


class AsbabMuzamilSleepOptimization:
    """Circadian optimization model for balancing sleep and night prayer.

    Islamic source: أسباب نزول المزمل:١ — النبي ﷺ والقيام بالليل
    — أسباب النزول للواحدي.
    """

    model_id = "QSM-755"
    islamic_source = (
        "أسباب نزول المزمل:١ — النبي ﷺ والقيام بالليل "
        "— أسباب النزول للواحدي"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    OPTIMAL_SLEEP_HOURS = 8.0
    SLEEP_DEBT_THRESHOLD = 2.0

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asbab Muzamil Sleep Optimization"
        self.framework = (
            "Circadian optimization: sleep debt constraint vs night prayer utility"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Sleep debt: D = max(0, 8 - sleep_hours)",
            "Prayer quality: Q = prayer_hours × (1 - D/8)",
            "Sustainability: sustainable = D < 2",
            "Optimal split: sleep ≥ 6, prayer ∈ [2, 3] hours",
            "Total hours constraint: sleep + prayer ≤ 24",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "sleep_debt = max(0, 8 - sleep_hours)",
            "prayer_quality = prayer_hours * (1 - sleep_debt / 8)",
            "sustainable = sleep_debt < 2",
            "optimal_split = {'sleep': '6+', 'prayer': '2-3'}",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute sleep-prayer balance metrics.

        Parameters
        ----------
        inputs:
            sleep_hours    : float — hours of sleep obtained.
            prayer_hours   : float — hours devoted to night prayer.
            work_intensity : float — daytime work/mission intensity [0, 1].

        Returns
        -------
        dict with keys:
            sleep_debt   : float — hours of sleep deficit.
            prayer_quality: float — effective quality of night prayer.
            optimal_split : dict  — recommended sleep/prayer allocation.
            sustainable   : bool  — whether current schedule is sustainable.
        """
        sleep_hours: float = max(0.0, float(inputs.get("sleep_hours", 6.0)))
        prayer_hours: float = max(0.0, float(inputs.get("prayer_hours", 2.0)))
        _work_intensity: float = float(inputs.get("work_intensity", 0.7))

        sleep_debt = max(0.0, self.OPTIMAL_SLEEP_HOURS - sleep_hours)
        prayer_quality = prayer_hours * (1.0 - sleep_debt / self.OPTIMAL_SLEEP_HOURS)
        prayer_quality = max(0.0, prayer_quality)

        sustainable = sleep_debt < self.SLEEP_DEBT_THRESHOLD

        optimal_split = {"sleep": "6+", "prayer": "2-3"}

        return {
            "sleep_debt": sleep_debt,
            "prayer_quality": prayer_quality,
            "optimal_split": optimal_split,
            "sustainable": sustainable,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r_good = self.compute({"sleep_hours": 7.0, "prayer_hours": 2.0})
        r_bad = self.compute({"sleep_hours": 3.0, "prayer_hours": 2.0})

        # Check 1: adequate sleep → no/low debt
        checks.append({
            "name": "adequate_sleep_low_debt",
            "passed": r_good["sleep_debt"] < r_bad["sleep_debt"],
            "detail": "More sleep yields lower sleep debt",
        })

        # Check 2: high debt reduces prayer quality (same prayer hours)
        checks.append({
            "name": "debt_reduces_prayer_quality",
            "passed": r_bad["prayer_quality"] < r_good["prayer_quality"],
            "detail": "Sleep debt degrades prayer quality (same prayer hours)",
        })

        # Check 3: sustainable when sleep >= 6 hours
        checks.append({
            "name": "sustainable_adequate_sleep",
            "passed": r_good["sustainable"] is True,
            "detail": "Schedule is sustainable when sleep debt is below threshold",
        })

        # Check 4: optimal_split is a dict
        checks.append({
            "name": "optimal_split_dict",
            "passed": isinstance(r_good["optimal_split"], dict),
            "detail": "Optimal split is returned as a dict",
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

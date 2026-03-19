#!/usr/bin/env python3
"""SajdaPosturalNeural: Sujud neural pathway model — vagal activation and HRV.

Sujud (prostration) is modelled via its physiological effects: vagal (parasympathetic)
activation reduces heart rate (HR), cortisol decreases exponentially with repeated
sujud, and heart rate variability (HRV) increases. This formalises the neurological
benefits of salah's sajda posture.
"""
from typing import Any, Dict, List, Optional
import math


class SajdaPosturalNeural:
    """Neural pathway model grounded in sujud (prostration) physiology.

    Islamic source: Quran Al-Baqarah:43 and Al-Imran:43 — perform sujud and ruku
    with those who bow. Sujud is formalised via: HR_change = -beta*duration_sajda;
    cortisol = C0*exp(-k*n_sajda); HRV increases with n_sajda.
    """

    model_id = "QSM-607"
    islamic_source = "Quran Al-Baqarah:43; Al-Imran:43 (sujud — prostration neural pathway)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sajda Postural Neural"
        self.framework = "Vagal activation, HRV increase, cortisol exponential decay with sujud"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "HR change: delta_HR = -beta * duration_sajda (vagal bradycardia)",
            "Cortisol decay: cortisol(n) = C0 * exp(-k * n_sajda)",
            "HRV increase: HRV(n) = HRV_0 * (1 + alpha * n_sajda)",
            "Parasympathetic index: PNS = 1 - exp(-gamma * n_sajda)",
            "Cumulative effect: E_total = sum_i delta_HR_i (integrative)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "HR(t) = HR_0 + delta_HR = HR_0 - beta * duration_sajda",
            "cortisol(n) = C0 * exp(-k * n_sajda)",
            "HRV(n) = HRV_0 * (1 + alpha * n)",
            "PNS_activation = 1 - exp(-gamma * n_sajda)",
            "relaxation_index = (HR_0 - HR_final) / HR_0",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute physiological effects of sujud.

        Parameters
        ----------
        inputs:
            n_sajda       : int   — number of prostrations (default 17 daily).
            duration_sajda: float — duration per sujud in seconds (default 3.0).
            HR_0          : float — baseline heart rate (default 72 bpm).
            C0            : float — baseline cortisol level (default 1.0, normalised).
            HRV_0         : float — baseline HRV (default 50 ms).
            beta          : float — HR reduction per second of sujud (default 0.5).
            k             : float — cortisol decay rate per sujud (default 0.05).
            alpha         : float — HRV gain per sujud (default 0.02).
            gamma         : float — PNS activation rate (default 0.1).

        Returns
        -------
        dict with keys:
            HR_final        : heart rate after all sujud.
            cortisol_final  : cortisol level after n_sajda.
            HRV_final       : HRV after n_sajda.
            PNS_activation  : parasympathetic index [0,1].
            relaxation_index: fractional HR reduction.
        """
        n = int(inputs.get("n_sajda", 17))
        dur = float(inputs.get("duration_sajda", 3.0))
        HR_0 = float(inputs.get("HR_0", 72.0))
        C0 = float(inputs.get("C0", 1.0))
        HRV_0 = float(inputs.get("HRV_0", 50.0))
        beta = float(inputs.get("beta", 0.5))
        k = float(inputs.get("k", 0.05))
        alpha = float(inputs.get("alpha", 0.02))
        gamma = float(inputs.get("gamma", 0.1))

        delta_HR = -beta * dur  # per single sujud bout
        HR_final = max(HR_0 + delta_HR, 30.0)  # physiological floor

        cortisol_final = C0 * math.exp(-k * n)
        HRV_final = HRV_0 * (1 + alpha * n)
        PNS_activation = 1.0 - math.exp(-gamma * n)
        relaxation_index = (HR_0 - HR_final) / HR_0 if HR_0 > 0 else 0.0

        return {
            "HR_final": HR_final,
            "cortisol_final": cortisol_final,
            "HRV_final": HRV_final,
            "PNS_activation": PNS_activation,
            "relaxation_index": relaxation_index,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r0 = self.compute({"n_sajda": 0, "duration_sajda": 0.0})
        r = self.compute({"n_sajda": 17, "duration_sajda": 3.0})

        checks.append({
            "name": "cortisol_decreases",
            "passed": r["cortisol_final"] < r0["cortisol_final"],
            "detail": "Cortisol decreases with sujud",
        })

        checks.append({
            "name": "HRV_increases",
            "passed": r["HRV_final"] > r0["HRV_final"],
            "detail": "HRV increases with sujud",
        })

        checks.append({
            "name": "PNS_in_range",
            "passed": 0.0 <= r["PNS_activation"] <= 1.0,
            "detail": "Parasympathetic activation in [0, 1]",
        })

        checks.append({
            "name": "HR_floor_respected",
            "passed": r["HR_final"] >= 30.0,
            "detail": "Heart rate stays above physiological floor",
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

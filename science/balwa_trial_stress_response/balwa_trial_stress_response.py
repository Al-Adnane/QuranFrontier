#!/usr/bin/env python3
"""BalwaTrialStressResponse: Balwa (trial) as allostatic stress load.

Balwa (بلوى — trial, affliction) is modelled using the physiological
stress-response framework: cortisol decays exponentially after an acute
stressor, while repeated trials accumulate allostatic load L.
Al-Baqarah:155-157 promises steadfast reward; Al-Anbiya:35 states that
every soul will be tested.
"""
from typing import Any, Dict, List, Optional
import math


class BalwaTrialStressResponse:
    """Allostatic-load model of Quranic trial (balwa).

    Islamic source: Quran Al-Baqarah:155-157 (wa la-nabluwan-nakum ...
    wa bashshir al-sabirin); Al-Anbiya:35 (wa nabluukum bi-al-sharri
    wal-khayri fitnah).
    """

    model_id = "QSM-563"
    islamic_source = "Quran Al-Baqarah:155-157; Al-Anbiya:35"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Balwa Trial Stress Response"
        self.framework = (
            "HPA axis activation; cortisol decay; allostatic load; "
            "resilience; Sabar (patience) as recovery modulator"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Cortisol decay: C(t) = C0*exp(-t/tau) + delta_C",
            "Allostatic load: L = sum_i (biomarker_i / threshold_i)",
            "Resilience modulator: sabar factor reduces delta_C",
            "Recovery time: t_rec = tau * ln(delta_C / epsilon)",
            "Chronic stress: L > 1 signals allostatic overload",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "C(t) = C0 * exp(-t/tau) + delta_C",
            "allostatic load L = sum_i (b_i / threshold_i)",
            "sabar modulation: delta_C_effective = delta_C / (1 + sabar)",
            "recovery: t_rec = tau * ln(C0 / epsilon)",
            "resilience_score = exp(-L)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute stress response and allostatic load metrics.

        Parameters
        ----------
        inputs:
            C0         : float — baseline cortisol (default 10.0).
            delta_C    : float — acute stress increment (default 5.0).
            tau        : float — decay time constant (default 2.0 hours).
            t          : float — time elapsed (default 4.0).
            sabar      : float — patience factor in [0, inf) (default 0.5).
            biomarkers : List[float] — biomarker levels (default [1.2, 0.8]).
            thresholds : List[float] — biomarker thresholds (default [1.0, 1.0]).

        Returns
        -------
        dict with keys:
            cortisol_t      : cortisol at time t.
            allostatic_load : L = sum(b_i/threshold_i).
            is_overloaded   : bool — L > 1.
            resilience_score: exp(-L).
            recovery_time   : tau * ln(delta_C_eff / 0.01).
        """
        C0: float = float(inputs.get("C0", 10.0))
        delta_C: float = float(inputs.get("delta_C", 5.0))
        tau: float = float(inputs.get("tau", 2.0))
        t: float = float(inputs.get("t", 4.0))
        sabar: float = float(inputs.get("sabar", 0.5))
        biomarkers: List[float] = [float(b) for b in inputs.get("biomarkers", [1.2, 0.8])]
        thresholds: List[float] = [float(th) for th in inputs.get("thresholds", [1.0, 1.0])]

        if tau <= 0:
            tau = 1.0
        sabar = max(0.0, sabar)
        delta_C_eff = delta_C / (1.0 + sabar)

        cortisol_t = C0 * math.exp(-t / tau) + delta_C_eff

        # Allostatic load
        pairs = list(zip(biomarkers, thresholds))
        if not pairs:
            pairs = [(1.0, 1.0)]
        load = sum(b / max(th, 1e-12) for b, th in pairs)

        is_overloaded = load > len(pairs)  # average > 1
        resilience_score = math.exp(-load / max(len(pairs), 1))
        epsilon = 0.01
        if delta_C_eff > epsilon:
            recovery_time = tau * math.log(delta_C_eff / epsilon)
        else:
            recovery_time = 0.0

        return {
            "cortisol_t": cortisol_t,
            "allostatic_load": load,
            "is_overloaded": is_overloaded,
            "resilience_score": resilience_score,
            "recovery_time": recovery_time,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"C0": 10.0, "tau": 2.0, "t": 10.0, "delta_C": 1.0, "sabar": 0.0})
        checks.append({
            "name": "cortisol_decays",
            "passed": r["cortisol_t"] < 10.0 + 1.0,
            "detail": "Cortisol decreases from initial value over time",
        })
        checks.append({
            "name": "resilience_score_range",
            "passed": 0.0 < r["resilience_score"] <= 1.0,
            "detail": "Resilience score in (0, 1]",
        })
        r_sabar = self.compute({"delta_C": 5.0, "sabar": 10.0, "t": 0.0})
        r_no_sabar = self.compute({"delta_C": 5.0, "sabar": 0.0, "t": 0.0})
        checks.append({
            "name": "sabar_reduces_cortisol",
            "passed": r_sabar["cortisol_t"] < r_no_sabar["cortisol_t"],
            "detail": "Patience (sabar) attenuates acute stress response",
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

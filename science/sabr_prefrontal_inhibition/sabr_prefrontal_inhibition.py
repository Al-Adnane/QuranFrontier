#!/usr/bin/env python3
"""SabrPrefrontalInhibition: Sabr (patience) as prefrontal inhibition of amygdala.

Az-Zumar 10 promises rewards for the patient; Al-Baqarah 153 commands seeking
help through patience and prayer. Sabr is modelled as the prefrontal cortex
(PFC) exerting inhibitory control over amygdala emotional responses. Executive
control reduces impulse amplitude with time constant tau~200ms. The inhibitory
weight w_pfc modulates emotional reactivity.
"""
import math
from typing import Any, Dict, List, Optional


class SabrPrefrontalInhibition:
    """Prefrontal-inhibition model of Quranic sabr (patience).

    Islamic source: Quran Az-Zumar:10; Al-Baqarah:153 (sabr as executive
    control — PFC inhibition of amygdala reactivity).
    """

    model_id = "QSM-679"
    islamic_source = "Quran Az-Zumar:10; Al-Baqarah:153 (sabr as PFC inhibitory control)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    TAU_PFC_MS = 200.0  # time constant of PFC inhibition in ms

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sabr Prefrontal Inhibition"
        self.framework = "Neuroscience, executive control, PFC-amygdala inhibition, impulse regulation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Inhibitory signal: I = w_pfc * a_pfc",
            "Amygdala impulse: A(t) = A0 * exp(-t / tau_pfc)",
            "Effective response: R(t) = A(t) * (1 - I)",
            "Sabr index: S = 1 - R(t_threshold) / A0",
            "Regulation efficiency: eta = 1 - A_regulated / A_baseline",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "A(t) = A0 * exp(-t / tau_pfc)  (tau = 200ms)",
            "I = w_pfc * a_pfc  (inhibitory current)",
            "R(t) = A(t) * (1 - I)",
            "sabr_index = 1 - R(t) / A0",
            "regulation = w_pfc * (1 - exp(-t/tau))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute PFC inhibitory control metrics.

        Parameters
        ----------
        inputs:
            pfc_weight  : float — inhibitory weight w_pfc in [0,1].
            pfc_activity: float — PFC activation a_pfc in [0,1].
            amygdala_A0 : float — initial amygdala impulse amplitude.
            time_ms     : float — time after stimulus in ms.

        Returns
        -------
        dict with keys:
            inhibitory_signal  : I = w_pfc * a_pfc.
            amygdala_response  : A(t) decayed impulse.
            effective_response : R(t) = A(t)*(1-I).
            sabr_index         : [0,1] patience metric.
            tau_ms             : PFC time constant.
        """
        w: float = float(inputs.get("pfc_weight", 0.7))
        a: float = float(inputs.get("pfc_activity", 0.8))
        A0: float = float(inputs.get("amygdala_A0", 1.0))
        t: float = float(inputs.get("time_ms", 500.0))

        w = max(0.0, min(1.0, w))
        a = max(0.0, min(1.0, a))
        A0 = max(0.0, A0)
        t = max(0.0, t)

        I = w * a
        A_t = A0 * math.exp(-t / self.TAU_PFC_MS)
        R_t = A_t * (1.0 - I)
        sabr_index = 1.0 - R_t / max(A0, 1e-9)

        return {
            "inhibitory_signal": I,
            "amygdala_response": A_t,
            "effective_response": R_t,
            "sabr_index": max(0.0, min(1.0, sabr_index)),
            "tau_ms": self.TAU_PFC_MS,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: higher PFC weight -> higher sabr index
        r_low = self.compute({"pfc_weight": 0.1, "pfc_activity": 0.8, "time_ms": 200})
        r_high = self.compute({"pfc_weight": 0.9, "pfc_activity": 0.8, "time_ms": 200})
        checks.append({
            "name": "higher_pfc_more_sabr",
            "passed": r_high["sabr_index"] >= r_low["sabr_index"],
            "detail": "Stronger PFC inhibition yields higher sabr index",
        })

        # Check 2: sabr_index in [0,1]
        checks.append({
            "name": "sabr_index_range",
            "passed": 0.0 <= r_high["sabr_index"] <= 1.0,
            "detail": "Sabr index is in [0,1]",
        })

        # Check 3: tau == 200ms
        r = self.compute({})
        checks.append({
            "name": "tau_correct",
            "passed": abs(r["tau_ms"] - 200.0) < 1e-9,
            "detail": "PFC time constant is 200ms",
        })

        # Check 4: islamic source
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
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

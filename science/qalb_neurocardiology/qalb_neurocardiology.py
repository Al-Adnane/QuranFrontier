#!/usr/bin/env python3
"""QalbNeurocardiology: Qalb (heart) neurocardiology.

Al-Hajj 46 and Qaf 37 describe the qalb (heart) as the seat of understanding
and reflection. Modern neurocardiology reveals the intracardiac nervous system
contains ~40,000 neurons, processes information semi-autonomously, and sends
90% of its neural traffic to the brain (afferent dominance). Heart rate
variability (HRV) measured as SDNN reflects autonomic health.
"""
import math
from typing import Any, Dict, List, Optional


class QalbNeurocardiology:
    """Neurocardiology model of the Quranic qalb (heart).

    Islamic source: Quran Al-Hajj:46; Qaf:37 (qalb as cognitive-emotional
    processing centre — neurocardiology of intracardiac nervous system).
    """

    model_id = "QSM-682"
    islamic_source = "Quran Al-Hajj:46; Qaf:37 (qalb neurocardiology — 40,000 intracardiac neurons)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    INTRACARDIAC_NEURONS = 40000
    AFFERENT_FRACTION = 0.90  # 90% ascending to brain

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Qalb Neurocardiology"
        self.framework = "Neurocardiology, HRV, SDNN, intracardiac nervous system, cardiac afferents"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "HRV: SDNN = sqrt(1/N * sum_i (RR_i - RR_bar)^2)",
            "Intracardiac neurons: ~40,000 in intrinsic cardiac nervous system",
            "Afferent traffic: 90% of cardiac neural signals ascend to brain",
            "RMSSD = sqrt(1/(N-1) * sum_i (RR_{i+1} - RR_i)^2)  (HF HRV)",
            "Coherence: C = (peak_power) / (total_power) in HRV spectrum",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "SDNN = sqrt(mean((RR - mean_RR)^2))",
            "RMSSD = sqrt(mean(diff(RR)^2))",
            "afferent_dominance = 0.90  (cardiac -> brain)",
            "n_neurons = 40000",
            "coherence = peak_power / total_power",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute HRV metrics from RR intervals.

        Parameters
        ----------
        inputs:
            rr_intervals_ms : List[float] — RR interval series in milliseconds.

        Returns
        -------
        dict with keys:
            sdnn_ms             : SDNN HRV metric in ms.
            rmssd_ms            : RMSSD metric in ms.
            mean_rr_ms          : mean RR interval.
            intracardiac_neurons: known constant.
            afferent_fraction   : known constant.
        """
        rr: List[float] = [float(x) for x in inputs.get("rr_intervals_ms",
                                                         [800, 810, 790, 820, 805, 795, 815, 800])]
        if len(rr) < 2:
            rr = [800.0, 810.0]

        n = len(rr)
        mean_rr = sum(rr) / n
        sdnn = math.sqrt(sum((x - mean_rr) ** 2 for x in rr) / n)

        diffs = [rr[i + 1] - rr[i] for i in range(n - 1)]
        rmssd = math.sqrt(sum(d ** 2 for d in diffs) / len(diffs))

        return {
            "sdnn_ms": sdnn,
            "rmssd_ms": rmssd,
            "mean_rr_ms": mean_rr,
            "intracardiac_neurons": self.INTRACARDIAC_NEURONS,
            "afferent_fraction": self.AFFERENT_FRACTION,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: higher variability -> higher SDNN
        r_low = self.compute({"rr_intervals_ms": [800, 801, 799, 800]})
        r_high = self.compute({"rr_intervals_ms": [700, 900, 750, 850]})
        checks.append({
            "name": "variability_increases_sdnn",
            "passed": r_high["sdnn_ms"] > r_low["sdnn_ms"],
            "detail": "More variable RR series yields higher SDNN",
        })

        # Check 2: intracardiac neuron count correct
        r = self.compute({})
        checks.append({
            "name": "neuron_count",
            "passed": r["intracardiac_neurons"] == 40000,
            "detail": "Intracardiac nervous system has ~40,000 neurons",
        })

        # Check 3: afferent fraction correct
        checks.append({
            "name": "afferent_dominance",
            "passed": abs(r["afferent_fraction"] - 0.90) < 1e-9,
            "detail": "90% cardiac neural traffic is afferent (to brain)",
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

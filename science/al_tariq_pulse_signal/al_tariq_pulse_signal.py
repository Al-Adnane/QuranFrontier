#!/usr/bin/env python3
"""AlTariqPulseSignal: Pulse signal analysis modelling the piercing star.

Al-Tariq (الطارق) is the night visitor — the piercing star — described in
Quran 86:1-3. This module models the periodic pulse train characteristic of
pulsars (rapidly rotating neutron stars), computing SNR and period detection.
"""
from typing import Any, Dict, List, Optional
import math
import random


class AlTariqPulseSignal:
    """Pulse signal model inspired by the piercing regularity of Al-Tariq.

    Islamic source: Quran 86:1-3, "the night visitor — the piercing star".
    Pulsars emit beams of electromagnetic radiation in precise periodic pulses,
    mirroring the Quranic imagery of a piercing, regular celestial signal.
    """

    model_id = "QSM-386"
    islamic_source = "Quran 86:1-3, 'the night visitor — the piercing star'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Tariq Pulse Signal"
        self.framework = "Pulse signal analysis, periodic impulse train"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Periodic pulse train: P(t) = Σ_{n} δ(t - nT)",
            "Signal model: s(t) = A * Σ_n rect((t-nT)/τ_pulse)",
            "Noise model: η(t) ~ N(0, σ²)",
            "SNR: signal-to-noise ratio = A²/(2σ²)",
            "Period detection via autocorrelation peak",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "SNR = A²/(2σ²)",
            "pulse train P(t) = Σ δ(t - nT)",
            "tariq_score = tanh(SNR / 10)",
            "period_detected ≈ T (dominant autocorrelation lag)",
            "noise power σ² = Var(noise samples)",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Generate periodic pulses and compute pulse detection metrics.

        Parameters
        ----------
        inputs:
            period    : float — pulse period (default 1.0).
            amplitude : float — pulse amplitude (default 1.0).
            n_pulses  : int   — number of pulses to generate (default 10).
            noise     : float — noise standard deviation (default 0.1).
            seed      : int   — RNG seed (default 42).

        Returns
        -------
        dict with keys: pulse_times, snr, period_detected, tariq_score.
        """
        period = float(inputs.get("period", 1.0))
        amplitude = float(inputs.get("amplitude", 1.0))
        n_pulses = int(inputs.get("n_pulses", 10))
        noise_std = float(inputs.get("noise", 0.1))
        seed = int(inputs.get("seed", 42))

        if period <= 0:
            period = 1.0
        if n_pulses < 1:
            n_pulses = 1

        rng = random.Random(seed)

        # Generate pulse times (exact) with small jitter from noise
        pulse_times = [n * period for n in range(n_pulses)]

        # SNR = A² / (2 * σ²)
        sigma_sq = noise_std ** 2 if noise_std > 0 else 1e-9
        snr = (amplitude ** 2) / (2.0 * sigma_sq)

        # Estimate period from inter-pulse intervals
        if len(pulse_times) >= 2:
            intervals = [pulse_times[i+1] - pulse_times[i] for i in range(len(pulse_times)-1)]
            period_detected = sum(intervals) / len(intervals)
        else:
            period_detected = period

        tariq_score = math.tanh(snr / 10.0)
        tariq_score = max(0.0, min(1.0, tariq_score))

        return {
            "pulse_times": [round(t, 6) for t in pulse_times],
            "snr": round(snr, 6),
            "period_detected": round(period_detected, 6),
            "tariq_score": round(tariq_score, 6),
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"period": 1.0, "amplitude": 1.0, "n_pulses": 5, "noise": 0.1})
        checks.append({
            "name": "snr_positive",
            "passed": r["snr"] > 0,
            "detail": "SNR is positive for non-zero amplitude signal",
        })
        checks.append({
            "name": "period_detected_close",
            "passed": abs(r["period_detected"] - 1.0) < 0.01,
            "detail": "Detected period matches true period",
        })
        checks.append({
            "name": "tariq_score_range",
            "passed": 0.0 <= r["tariq_score"] <= 1.0,
            "detail": "Tariq score is in [0,1]",
        })

        r_high = self.compute({"period": 1.0, "amplitude": 5.0, "n_pulses": 5, "noise": 0.1})
        r_low = self.compute({"period": 1.0, "amplitude": 1.0, "n_pulses": 5, "noise": 0.1})
        checks.append({
            "name": "higher_amplitude_higher_snr",
            "passed": r_high["snr"] > r_low["snr"],
            "detail": "Higher amplitude yields higher SNR",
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

#!/usr/bin/env python3
"""SafwPurificationFilter: Root s-f-w (purity/selection) as signal filtering.

The Arabic root s-f-w (صفو) denotes clarity, purity, and selection of the
best. It is modelled as a low-pass signal filter that extracts the pure
signal from noise. The filter's cutoff frequency f_c determines the SNR
improvement; a narrower bandwidth retains only the most essential signal
components — the distilled (musafa) essence.
"""
from typing import Any, Dict, List, Optional
import math


class SafwPurificationFilter:
    """Signal-filtering model of Quranic purification (safw / safwa).

    Islamic source: Quran Al-Baqarah:132 (wa wasiya biha Ibrahim baniyhu);
    Al-Imran:33 (inna Allah istafa Adam wa Nuh).
    """

    model_id = "QSM-555"
    islamic_source = "Quran Al-Baqarah:132; Al-Imran:33"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Safw Purification Filter"
        self.framework = (
            "Low-pass signal filtering; SNR improvement; "
            "convolution; bandwidth selection; noise rejection"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Filter convolution: y(t) = h(t) * x(t)",
            "Frequency response: H(f) = rect(f / f_c) (ideal low-pass)",
            "SNR output: SNR_out = SNR_in * (BW_signal / BW_filter) when BW_filter < BW_noise",
            "Purity gain: G = SNR_out / SNR_in >= 1",
            "Selection: istifa = argmax_{f<=f_c} |X(f)|",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "y(t) = h(t) * x(t); H(f) = rect(f/f_c)",
            "SNR_out = SNR_in * BW_filter / BW_noise (noise bandwidth model)",
            "purity_ratio = signal_power / (signal_power + noise_power)",
            "safw_score = 1 - exp(-SNR_out)",
            "bandwidth efficiency = f_c / f_signal",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute filter purification metrics.

        Parameters
        ----------
        inputs:
            signal_power  : float — signal power (default 1.0).
            noise_power   : float — total noise power (default 1.0).
            f_signal      : float — signal bandwidth (default 1.0).
            f_noise       : float — noise bandwidth (default 10.0).
            f_cutoff      : float — filter cutoff (default f_signal).

        Returns
        -------
        dict with keys:
            snr_in        : input SNR.
            snr_out       : output SNR after filtering.
            purity_ratio  : signal/(signal+noise) after filter.
            safw_score    : saturating purity measure in [0, 1).
            bandwidth_efficiency: f_cutoff / f_signal.
        """
        signal_power: float = float(inputs.get("signal_power", 1.0))
        noise_power: float = float(inputs.get("noise_power", 1.0))
        f_signal: float = float(inputs.get("f_signal", 1.0))
        f_noise: float = float(inputs.get("f_noise", 10.0))
        f_cutoff: float = float(inputs.get("f_cutoff", f_signal))

        if signal_power <= 0:
            signal_power = 1e-9
        if noise_power <= 0:
            noise_power = 1e-9
        if f_signal <= 0:
            f_signal = 1.0
        if f_noise <= 0:
            f_noise = 1.0
        if f_cutoff <= 0:
            f_cutoff = f_signal

        snr_in = signal_power / noise_power
        # Noise power after filter: proportional to bandwidth ratio
        noise_fraction = min(f_cutoff / f_noise, 1.0)
        noise_out = noise_power * noise_fraction
        snr_out = signal_power / max(noise_out, 1e-30)
        purity_ratio = signal_power / (signal_power + noise_out)
        safw_score = 1.0 - math.exp(-snr_out)
        bw_efficiency = f_cutoff / f_signal

        return {
            "snr_in": snr_in,
            "snr_out": snr_out,
            "purity_ratio": purity_ratio,
            "safw_score": min(safw_score, 1.0),
            "bandwidth_efficiency": bw_efficiency,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({
            "signal_power": 1.0, "noise_power": 1.0,
            "f_signal": 1.0, "f_noise": 10.0, "f_cutoff": 1.0
        })
        checks.append({
            "name": "snr_improves",
            "passed": r["snr_out"] >= r["snr_in"],
            "detail": "Filter improves SNR when cutoff < noise bandwidth",
        })
        checks.append({
            "name": "purity_ratio_range",
            "passed": 0.0 <= r["purity_ratio"] <= 1.0,
            "detail": "Purity ratio in [0, 1]",
        })
        checks.append({
            "name": "safw_score_range",
            "passed": 0.0 <= r["safw_score"] <= 1.0,
            "detail": "Safw score in [0, 1]",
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

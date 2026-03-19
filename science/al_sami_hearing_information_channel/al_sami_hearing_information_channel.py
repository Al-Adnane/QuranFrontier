#!/usr/bin/env python3
"""AlSamiHearingInformationChannel: Divine hearing as noiseless infinite-bandwidth Shannon channel.

Al-Sami (All-Hearing) is modelled through information theory. Shannon's capacity formula
C = B * log2(1 + SNR) shows that as bandwidth B -> infinity (or SNR -> infinity),
capacity becomes unbounded, representing Divine hearing that receives all information
without loss, noise, or bandwidth constraint.
"""
from typing import Any, Dict, List, Optional
import math


class AlSamiHearingInformationChannel:
    """Shannon channel model of Divine all-hearing (Al-Sami).

    Islamic source: Quran 2:127 (Al-Baqarah:127) — 'inn-aka anta al-Sami al-Alim'.
    """

    model_id = "QSM-533"
    islamic_source = "Quran 2:127 (Al-Baqarah:127) — 'inn-aka anta al-Sami al-Alim'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Sami Hearing Information Channel"
        self.framework = (
            "Divine hearing as noiseless infinite-bandwidth channel; "
            "Shannon capacity C = B*log2(1+SNR)"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Shannon channel capacity: C = B * log2(1 + S/N) bits/s",
            "Infinite bandwidth limit: C = lim_{B->inf} B * log2(1 + S/(N0*B))",
            "Infinite-bandwidth asymptote: C_inf = (S/N0) * log2(e)",
            "Noise power spectral density: N = N0 * B",
            "Signal-to-noise ratio: SNR = S / (N0 * B)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "C = B * log2(1 + SNR)",
            "C_inf = lim_{B->inf} B*log2(1 + S/(N0*B)) = (S/N0)*log2(e)",
            "Capacity ratio: C(B2)/C(B1) grows with bandwidth",
            "Perfect channel: SNR -> inf => C -> inf",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Shannon channel capacity and infinite-bandwidth limit.

        Parameters
        ----------
        inputs:
            bandwidth_hz : float — channel bandwidth in Hz (default 1e6).
            signal_power : float — signal power S (default 1.0).
            noise_density: float — noise power spectral density N0 (default 1e-6).

        Returns
        -------
        dict with keys:
            capacity_bits_per_s : C = B * log2(1 + SNR).
            capacity_infinite_bw: asymptotic capacity as B -> inf.
            snr                 : signal-to-noise ratio.
            capacity_ratio      : C / C_infinite (approaches 1 as B grows).
        """
        bandwidth = float(inputs.get("bandwidth_hz", 1e6))
        signal = float(inputs.get("signal_power", 1.0))
        noise_density = float(inputs.get("noise_density", 1e-6))

        if bandwidth <= 0:
            bandwidth = 1.0
        if signal <= 0:
            signal = 1.0
        if noise_density <= 0:
            noise_density = 1e-9

        noise_power = noise_density * bandwidth
        snr = signal / noise_power if noise_power > 0 else float("inf")

        if snr == float("inf"):
            capacity = float("inf")
        else:
            capacity = bandwidth * math.log2(1.0 + snr)

        # Infinite bandwidth limit: C_inf = (S/N0) * log2(e)
        capacity_inf = (signal / noise_density) * math.log2(math.e)

        ratio = capacity / capacity_inf if capacity_inf > 0 and capacity != float("inf") else 1.0

        return {
            "capacity_bits_per_s": capacity,
            "capacity_infinite_bw": capacity_inf,
            "snr": snr,
            "capacity_ratio": ratio,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r1 = self.compute({"bandwidth_hz": 1e3, "signal_power": 1.0, "noise_density": 1e-6})
        r2 = self.compute({"bandwidth_hz": 1e6, "signal_power": 1.0, "noise_density": 1e-6})
        checks.append({
            "name": "capacity_increases_with_bandwidth",
            "passed": r2["capacity_bits_per_s"] > r1["capacity_bits_per_s"],
            "detail": "Wider bandwidth yields higher capacity",
        })
        checks.append({
            "name": "infinite_bw_limit_positive",
            "passed": r1["capacity_infinite_bw"] > 0,
            "detail": "Infinite-bandwidth asymptote is positive",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Quran" in self.islamic_source,
            "detail": "Quranic grounding declared",
        })
        checks.append({
            "name": "capacity_positive",
            "passed": r1["capacity_bits_per_s"] > 0,
            "detail": "Channel capacity is positive",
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

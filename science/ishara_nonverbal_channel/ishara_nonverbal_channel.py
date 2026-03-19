#!/usr/bin/env python3
"""IsharaNonverbalChannel: Ishara (gesture/sign) as nonverbal communication channel.

Maryam 11 records that Zakariyya communicated with his community through ishara
(signs/gestures) after being prohibited from speech. Al-Imran 41 provides the
same context. Modelled as a bandwidth-limited channel: visual gesture bandwidth
B, signal-to-noise ratio SNR_visual, capacity C = B*log2(1+SNR), and finite
gesture vocabulary V = 2^(B*T) over time horizon T.
"""
import math
from typing import Any, Dict, List, Optional


class IsharaNonverbalChannel:
    """Bandwidth-limited nonverbal channel model of Quranic gesture.

    Islamic source: Quran Maryam:11; Al-Imran:41 (ishara as gesture channel).
    """

    model_id = "QSM-665"
    islamic_source = "Quran Maryam:11; Al-Imran:41 (ishara as nonverbal communication channel)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ishara Nonverbal Channel"
        self.framework = "Shannon channel capacity, bandwidth limits, gesture vocabulary, visual SNR"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Channel capacity: C = B*log2(1 + SNR_visual)",
            "Gesture vocabulary: V = 2^(B*T) possible distinct signs",
            "Information per gesture: I_g = log2(V) bits",
            "Transmission rate: R = n_gestures / T  (gestures/second)",
            "Error probability: P_e approx exp(-C/R) for R < C",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "C = B * log2(1 + SNR)",
            "V = 2^(B*T)",
            "I_g = log2(V) = B*T bits",
            "P_e = exp(-C/R) for R < C",
            "efficiency = R / C",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute gesture channel capacity and vocabulary size.

        Parameters
        ----------
        inputs:
            bandwidth_hz : float — visual channel bandwidth in Hz (default 10).
            snr_visual   : float — visual signal-to-noise ratio (default 15).
            duration_s   : float — observation time window in seconds (default 5).
            gesture_rate : float — gestures per second transmitted (default 2).

        Returns
        -------
        dict with keys:
            channel_capacity  : C in bits/s.
            vocabulary_size   : V = 2^(B*T).
            bits_per_gesture  : B*T.
            transmission_rate : R.
            efficiency        : R/C in [0,1].
        """
        B: float = float(inputs.get("bandwidth_hz", 10.0))
        SNR: float = float(inputs.get("snr_visual", 15.0))
        T: float = float(inputs.get("duration_s", 5.0))
        R: float = float(inputs.get("gesture_rate", 2.0))

        B = max(B, 0.1)
        SNR = max(SNR, 0.0)
        T = max(T, 0.1)
        R = max(R, 0.0)

        C = B * math.log2(1.0 + SNR)
        bits_per_gesture = B * T
        V_exp = min(bits_per_gesture, 1000)  # cap exponent to avoid overflow
        vocabulary_size = 2 ** V_exp
        efficiency = min(R / C, 1.0) if C > 0 else 0.0

        return {
            "channel_capacity": C,
            "vocabulary_size": vocabulary_size,
            "bits_per_gesture": bits_per_gesture,
            "transmission_rate": R,
            "efficiency": efficiency,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: higher SNR -> higher capacity
        r_low = self.compute({"bandwidth_hz": 10, "snr_visual": 1})
        r_high = self.compute({"bandwidth_hz": 10, "snr_visual": 100})
        checks.append({
            "name": "snr_increases_capacity",
            "passed": r_high["channel_capacity"] > r_low["channel_capacity"],
            "detail": "Higher SNR yields higher channel capacity",
        })

        # Check 2: C > 0 for positive bandwidth and SNR
        checks.append({
            "name": "capacity_positive",
            "passed": r_high["channel_capacity"] > 0,
            "detail": "Channel capacity is positive",
        })

        # Check 3: efficiency in [0,1]
        r = self.compute({"bandwidth_hz": 10, "snr_visual": 15, "gesture_rate": 2})
        checks.append({
            "name": "efficiency_range",
            "passed": 0.0 <= r["efficiency"] <= 1.0,
            "detail": "Efficiency in [0,1]",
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

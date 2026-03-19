#!/usr/bin/env python3
"""Nubuwwah Prophetic Channel Capacity (QSM-104)

Islamic Source: Quran 4:163-165 (messengers as bearers of good news and warners); 33:40 (seal of prophets — Khatam al-Nabiyyin)
Math Framework: Shannon information theory, noisy channel coding theorem, relay channel networks"""
from typing import Any, Dict, List, Optional
import math


class NubuwwahPropheticChannelCapacity:
    """Models prophethood as a maximum-capacity divine information channel to humanity.

    Each prophet constitutes a relay in a cascade channel. The Shannon capacity
    C = B·log₂(1 + SNR) gives the maximum lossless information rate for each relay.
    The seal of prophethood (Quran 33:40) is modelled as a finality coefficient
    that approaches 1 as prophet_count → ∞, but is reached exactly at the final
    prophet (Muhammad ﷺ) in the Islamic understanding.
    """

    model_id = "QSM-104"
    islamic_source = (
        "Quran 4:163-165 (prophets as bearers of good news and warners, so mankind has no excuse); "
        "Quran 33:40 (Khatam al-Nabiyyin — Seal of Prophets)"
    )
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    # Classical Islamic scholarship: 25 named prophets in the Quran
    DEFAULT_PROPHET_COUNT = 25
    BANDWIDTH = 1.0  # normalised channel bandwidth (Hz)

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Nubuwwah Prophetic Channel Capacity"
        self.framework = "Shannon information theory; noisy channel coding; relay networks"

    # ------------------------------------------------------------------
    # Interface methods
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Shannon capacity: C = B * log2(1 + SNR)",
            "SNR = signal_power / noise_power = (1 - noise_level) / max(noise_level, 1e-9)",
            "Relay channel capacity: C_relay = min(C_1, C_2) (bottleneck theorem)",
            "Message fidelity: F = exp(-noise_level * message_complexity)",
            "Coverage: coverage = 1 - (1 - per_prophet_reach)^prophet_count",
            "Finality coefficient: khatam = 1 - 1 / prophet_count^2",
            "Total capacity: C_total = C_single * prophet_count * (1 - correlation)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "C = B * log2(1 + SNR)  where SNR = (1 - noise) / noise",
            "F_fidelity = exp(-noise * complexity)",
            "coverage = 1 - (1 - 1/prophet_count)^prophet_count",
            "khatam_finality = 1 - 1 / prophet_count^2",
            "C_relay = min(C_1, C_2)",
            "C_network = sum_i C_i / (1 + redundancy_factor)",
        ]

    def compute(self, inputs: Dict) -> Dict:
        """Compute prophetic channel capacity metrics.

        Parameters
        ----------
        inputs : dict
            message_complexity : float — complexity of divine message (default 1.0)
            human_capacity     : float — receiver capacity in [0,1] (default 0.7)
            noise_level        : float — environmental noise in [0,1) (default 0.2)
            prophet_count      : int   — number of prophets in relay chain (default 25)

        Returns
        -------
        dict with keys:
            channel_capacity, message_fidelity, coverage_completeness, finality_coefficient
        """
        message_complexity = float(inputs.get("message_complexity", 1.0))
        human_capacity = float(inputs.get("human_capacity", 0.7))
        noise_level = float(inputs.get("noise_level", 0.2))
        prophet_count = int(inputs.get("prophet_count", self.DEFAULT_PROPHET_COUNT))

        # Clamp inputs
        noise_level = max(1e-6, min(0.9999, noise_level))
        human_capacity = max(1e-6, min(1.0, human_capacity))
        prophet_count = max(1, prophet_count)
        message_complexity = max(1e-6, message_complexity)

        # --- Shannon channel capacity of a single prophet-relay ---
        snr = (1.0 - noise_level) / noise_level
        channel_capacity_single = self.BANDWIDTH * math.log2(1.0 + snr)

        # --- Relay network: bottleneck with human receiver ---
        # Human receiver capacity as second leg of relay
        human_snr = human_capacity / (1.0 - human_capacity + 1e-9)
        human_channel_capacity = self.BANDWIDTH * math.log2(1.0 + human_snr)
        channel_capacity = min(channel_capacity_single, human_channel_capacity)

        # --- Message fidelity: exponential decay with noise and complexity ---
        message_fidelity = math.exp(-noise_level * message_complexity / channel_capacity_single)
        message_fidelity = min(1.0, max(0.0, message_fidelity))

        # --- Coverage completeness ---
        # Probability that at least one prophet's message reaches an arbitrary human
        # Using complementary probability of total coverage
        per_prophet_reach = 1.0 - noise_level
        coverage_completeness = 1.0 - (1.0 - per_prophet_reach) ** prophet_count
        coverage_completeness = min(1.0, coverage_completeness)

        # --- Finality coefficient (Khatam al-Nabiyyin) ---
        # Approaches 1 as prophet_count grows; equals exact value at 25 named prophets
        finality_coefficient = 1.0 - 1.0 / (prophet_count ** 2)

        return {
            "channel_capacity": round(channel_capacity, 6),
            "message_fidelity": round(message_fidelity, 6),
            "coverage_completeness": round(coverage_completeness, 6),
            "finality_coefficient": round(finality_coefficient, 6),
            "snr_db": round(10.0 * math.log10(snr), 4),
            "prophet_count": prophet_count,
        }

    def verify(self) -> Dict:
        """Run internal consistency checks."""
        checks = []
        passed = True

        # Check 1: Default compute returns dict
        r = self.compute({})
        c1 = isinstance(r, dict) and "channel_capacity" in r
        checks.append({"name": "Default compute returns dict", "passed": c1})
        if not c1:
            passed = False

        # Check 2: Channel capacity > 0
        c2 = r["channel_capacity"] > 0.0
        checks.append({"name": "Channel capacity > 0", "passed": c2, "value": r["channel_capacity"]})
        if not c2:
            passed = False

        # Check 3: More prophets → higher coverage
        r1 = self.compute({"prophet_count": 5})
        r2 = self.compute({"prophet_count": 25})
        c3 = r2["coverage_completeness"] >= r1["coverage_completeness"]
        checks.append({"name": "More prophets → higher coverage", "passed": c3})
        if not c3:
            passed = False

        # Check 4: Finality coefficient < 1 for finite count
        c4 = r["finality_coefficient"] < 1.0
        checks.append({"name": "Finality coefficient < 1 (finite prophets)", "passed": c4, "value": r["finality_coefficient"]})
        if not c4:
            passed = False

        # Check 5: Higher noise → lower fidelity
        r_lo = self.compute({"noise_level": 0.1})
        r_hi = self.compute({"noise_level": 0.5})
        c5 = r_lo["message_fidelity"] >= r_hi["message_fidelity"]
        checks.append({"name": "Higher noise → lower fidelity", "passed": c5})
        if not c5:
            passed = False

        return {"valid": passed, "checks": checks, "model_id": self.model_id}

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

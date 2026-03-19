#!/usr/bin/env python3
"""JibreeelRevelationChannel: Jibreel as a zero-error capacity channel.

Jibreel (جبريل) — Angel Gabriel mentioned in Al-Baqarah:97 and An-Najm:5-6.
Modelled as a perfect communication channel with zero-error capacity: Shannon
capacity and channel reliability function.
"""
from typing import Any, Dict, List, Optional
import math


class JibreeelRevelationChannel:
    """Zero-error communication channel model for divine revelation.

    Islamic source: Al-Baqarah:97; An-Najm:5-6.
    Framework: Shannon channel capacity, zero-error capacity, perfect transmission.
    """

    model_id = "QSM-649"
    islamic_source = "Quran Al-Baqarah:97; An-Najm:5-6"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Jibreel Revelation Channel"
        self.framework = "Shannon zero-error capacity, channel reliability, perfect transmission"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Shannon capacity: C = max_{p(x)} I(X;Y)",
            "Zero-error capacity: C_0 = max I(X;Y) with P_e = 0",
            "BSC capacity: C = 1 - H_b(p) bits",
            "Reliability: E(R) = max_{rho} [E0(rho) - rho*R]",
            "Perfect channel: p_error = 0 => C_0 = log2(|X|)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "C = 1 - H_b(p)  (BSC with crossover p)",
            "H_b(p) = -p*log2(p) - (1-p)*log2(1-p)",
            "C_0 = log2(alpha(G))  (Shannon zero-error)",
            "Mutual info: I = H(Y) - H(Y|X)",
            "Perfect: P_e = 0 => all codewords distinguishable",
        ]

    def binary_entropy(self, p: float) -> float:
        """H_b(p) = -p*log2(p) - (1-p)*log2(1-p) bits."""
        p = max(min(p, 1 - 1e-15), 1e-15)
        return -p * math.log2(p) - (1 - p) * math.log2(1 - p)

    def bsc_capacity(self, crossover_prob: float) -> float:
        """Binary symmetric channel capacity C = 1 - H_b(p) bits/channel use."""
        return 1.0 - self.binary_entropy(crossover_prob)

    def channel_mutual_info(self, p_x: List[float], channel_matrix: List[List[float]]) -> float:
        """Mutual information I(X;Y) for discrete channel."""
        n_x = len(p_x)
        n_y = len(channel_matrix[0]) if channel_matrix else 0
        if n_y == 0:
            return 0.0
        # p(y) = sum_x p(x)*p(y|x)
        p_y = [sum(p_x[i] * channel_matrix[i][j] for i in range(n_x))
               for j in range(n_y)]
        # H(Y)
        H_Y = -sum(py * math.log2(py) for py in p_y if py > 0)
        # H(Y|X)
        H_YX = sum(
            p_x[i] * (-sum(
                channel_matrix[i][j] * math.log2(channel_matrix[i][j])
                for j in range(n_y) if channel_matrix[i][j] > 0
            ))
            for i in range(n_x)
        )
        return H_Y - H_YX

    def zero_error_rate(self, crossover_prob: float) -> bool:
        """True if channel achieves zero-error (perfect channel)."""
        return crossover_prob == 0.0

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute revelation channel capacity.

        Parameters
        ----------
        inputs:
            crossover_prob : float — BSC crossover probability (default 0.0 = perfect)
            bandwidth_Hz   : float — channel bandwidth (default 1e6 Hz)

        Returns
        -------
        dict with capacity_bits, shannon_limit, is_perfect_channel.
        """
        p = float(inputs.get("crossover_prob", 0.0))
        B = float(inputs.get("bandwidth_Hz", 1e6))

        C = self.bsc_capacity(max(p, 0.0))
        is_perfect = (p == 0.0)
        # Perfect channel: C_0 = 1 bit/use
        C0 = 1.0 if is_perfect else 0.0

        return {
            "capacity_bits_per_use": C,
            "zero_error_capacity": C0,
            "is_perfect_channel": is_perfect,
            "crossover_prob": p,
            "bandwidth_Hz": B,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Perfect channel has capacity 1 bit
        C_perfect = self.bsc_capacity(0.0)
        checks.append({
            "name": "perfect_channel_capacity_1",
            "passed": abs(C_perfect - 1.0) < 1e-10,
            "detail": "Perfect BSC (p=0) has capacity 1 bit",
        })

        # Capacity decreases with crossover probability
        C1 = self.bsc_capacity(0.01)
        C2 = self.bsc_capacity(0.1)
        checks.append({
            "name": "capacity_decreases_with_noise",
            "passed": C1 > C2,
            "detail": "More noise reduces channel capacity",
        })

        # Binary entropy in [0, 1]
        H = self.binary_entropy(0.3)
        checks.append({
            "name": "binary_entropy_range",
            "passed": 0 <= H <= 1.0,
            "detail": "Binary entropy is in [0, 1]",
        })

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

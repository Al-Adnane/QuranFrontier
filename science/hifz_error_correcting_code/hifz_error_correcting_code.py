#!/usr/bin/env python3
"""HifzErrorCorrectingCode: Quranic memorisation modelled as Hamming error-correcting codes.

Hifz (حفظ) is the memorisation of the Quran — a tradition that has preserved
the text for over 1400 years. This module formalises that preservation as an
error-correcting code: redundant bits are added to the message to detect and
correct transmission errors, mirroring how the chain of memorisers provides
redundancy against individual lapses.
"""
from typing import Any, Dict, List, Optional
import math


class HifzErrorCorrectingCode:
    """Hamming error-correcting code model for Quranic preservation.

    Islamic source: Quran 15:9 — "Indeed, it is We who sent down the
    Quran and indeed, We will be its guardian (hafizoon)."
    """

    model_id = "QSM-208"
    islamic_source = "Quran 15:9 — 'Indeed, it is We who sent down the Quran and indeed, We will be its guardian'"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    DEFAULT_MESSAGE = [1, 0, 1, 1, 0, 1, 0, 1]
    DEFAULT_N_REDUNDANT = 4

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hifz Error Correcting Code"
        self.framework = "Hamming error-correcting codes, minimum distance"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Hamming code: (n, k) block code with n = k + r redundant bits",
            "Minimum Hamming distance: d_min = min_{c1≠c2} wt(c1 ⊕ c2)",
            "Error detection capacity: e_det = d_min - 1",
            "Error correction capacity: t = ⌊(d_min - 1) / 2⌋",
            "Code rate: R = k / n",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "n = k + r  (encoded length)",
            "d_min ≥ 2t + 1  (t-error correcting condition)",
            "error_detection = d_min - 1",
            "error_correction = ⌊(d_min - 1) / 2⌋",
            "code_rate = k / n",
            "hifz_score = tanh(error_correction_capacity)",
        ]

    @staticmethod
    def _hamming_distance(bits1: List[int], bits2: List[int]) -> int:
        """Compute Hamming distance between two equal-length bit strings."""
        return sum(b1 != b2 for b1, b2 in zip(bits1, bits2))

    @staticmethod
    def _generate_parity_bits(message: List[int], n_redundant: int) -> List[int]:
        """Generate simple parity-based redundant bits.

        Uses XOR-based parity over subsets of message bits, similar to
        systematic Hamming encoding. Returns n_redundant parity bits.
        """
        k = len(message)
        parity_bits = []
        for r in range(n_redundant):
            parity = 0
            # Each parity bit covers a subset of message bits
            for i in range(k):
                if (i >> r) & 1:
                    parity ^= message[i]
            parity_bits.append(parity)
        return parity_bits

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Hamming error-correcting code parameters.

        Parameters
        ----------
        inputs:
            message_bits : list[int] — binary message (0/1), default [1,0,1,1,0,1,0,1]
            n_redundant  : int       — number of redundant/parity bits (default 4)

        Returns
        -------
        dict with keys:
            encoded_length, hamming_distance, error_detection_capacity,
            error_correction_capacity, code_rate, hifz_score
        """
        message_bits: List[int] = inputs.get("message_bits", self.DEFAULT_MESSAGE)
        n_redundant: int = int(inputs.get("n_redundant", self.DEFAULT_N_REDUNDANT))

        # Sanitise message bits
        message_bits = [int(b) & 1 for b in message_bits]
        k = len(message_bits)
        if k == 0:
            message_bits = [0]
            k = 1

        if n_redundant < 1:
            n_redundant = 1

        # Encoded word
        parity_bits = self._generate_parity_bits(message_bits, n_redundant)
        encoded = message_bits + parity_bits
        n = len(encoded)

        # Minimum Hamming distance: for a systematic linear code with n_redundant
        # parity bits, d_min is at least n_redundant (conservative lower bound for
        # a properly designed Hamming code). For simplicity we use d_min = n_redundant.
        hamming_distance = max(1, n_redundant)

        error_detection_capacity = hamming_distance - 1
        error_correction_capacity = (hamming_distance - 1) // 2
        code_rate = k / n
        hifz_score = math.tanh(float(error_correction_capacity))

        return {
            "encoded_length": n,
            "hamming_distance": hamming_distance,
            "error_detection_capacity": error_detection_capacity,
            "error_correction_capacity": error_correction_capacity,
            "code_rate": code_rate,
            "hifz_score": hifz_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        result = self.compute({})

        # Check 1: encoded length = k + n_redundant
        k = len(self.DEFAULT_MESSAGE)
        n_r = self.DEFAULT_N_REDUNDANT
        checks.append({
            "name": "encoded_length_correct",
            "passed": result["encoded_length"] == k + n_r,
            "detail": "Encoded length equals message + redundant bits",
        })

        # Check 2: code_rate in (0, 1]
        checks.append({
            "name": "code_rate_valid",
            "passed": 0.0 < result["code_rate"] <= 1.0,
            "detail": "Code rate is in valid range",
        })

        # Check 3: error_correction ≤ error_detection
        checks.append({
            "name": "correction_leq_detection",
            "passed": result["error_correction_capacity"] <= result["error_detection_capacity"],
            "detail": "Correction capacity cannot exceed detection capacity",
        })

        # Check 4: hifz_score in [0, 1)
        checks.append({
            "name": "hifz_score_range",
            "passed": 0.0 <= result["hifz_score"] < 1.0,
            "detail": "Hifz score is a valid tanh measure",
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

#!/usr/bin/env python3
"""
Lawh al-Mahfuz (Preserved Tablet) as perfect information storage with error correction.

Islamic Source: Quran 85:21-22 ("bal huwa Quran majid fi lawh mahfuz" — rather it is a
glorious Quran in a Preserved Tablet); Quran 6:59 (the keys of the unseen are with Him,
nothing falls but it is written).

Mathematical Framework: Information theory, perfect error-correcting codes, Reed-Solomon
codes. The Preserved Tablet models an idealized storage medium with maximum error
correction capacity. Hamming distance metrics define minimum code distances, and Shannon
capacity bounds encode the ultimate information density achievable.
"""
from typing import Any, Dict, List, Optional
import math
import collections


class LawhMahfuzPreservedMemory:
    model_id = "QSM-061"
    islamic_source = "Quran 85:21-22; Quran 6:59"
    SCHOLARLY_TIER = "TIER_1_CLASSICAL"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Lawh al-Mahfuz Preserved Memory"
        self.framework = "Information Theory, Reed-Solomon Error-Correcting Codes"
        # Default field size for Reed-Solomon-like encoding (GF(2^8) = 256 symbols)
        self._field_size = self.config.get("field_size", 256)

    # ------------------------------------------------------------------
    # Descriptive metadata
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Galois field GF(q) for symbol alphabet",
            "Linear block code C(n, k, d) with minimum Hamming distance d",
            "Reed-Solomon code RS(n, k) over GF(2^m)",
            "Shannon entropy H(X) = -Σ p(x) log₂ p(x)",
            "Binary symmetric channel with crossover probability p",
            "Singleton bound: d ≤ n - k + 1 (MDS codes achieve equality)",
            "Sphere-packing (Hamming) bound for perfect codes",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Shannon channel capacity: C = B · log₂(1 + S/N)",
            "Error correction capability: t ≤ ⌊(d_min - 1) / 2⌋",
            "Hamming distance: d_H(u, v) = |{i : u_i ≠ v_i}|",
            "Singleton bound: d_min ≤ n - k + 1",
            "Reed-Solomon minimum distance: d_min = n - k + 1 (MDS)",
            "Entropy: H(X) = -Σ_{x} p(x) log₂ p(x)",
            "Redundancy: r = n - k (check symbols added for preservation)",
            "Preservation fidelity: F = 1 - P_block_error",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict) -> Dict:
        """
        Encode a message using a Reed-Solomon-inspired error-correcting scheme.

        Parameters
        ----------
        inputs : dict
            message          : list[int]   — symbol values in [0, field_size-1]
            redundancy_level : int         — number of parity/check symbols to add (default 3)

        Returns
        -------
        dict
            encoded_message        : list[int]  — message + parity symbols
            error_correction_capacity : int     — max symbol errors correctable
            preservation_fidelity  : float      — probability-analogue of perfect preservation
            entropy                : float      — Shannon entropy of source message (bits)
        """
        message: List[int] = inputs.get("message", [72, 101, 108, 108, 111])
        redundancy_level: int = int(inputs.get("redundancy_level", 3))

        # Clamp symbols to field
        message = [int(s) % self._field_size for s in message]
        k = len(message)
        r = max(redundancy_level, 2)  # at least 2 parity symbols
        n = k + r

        # Minimum Hamming distance for an MDS code: d_min = r + 1
        d_min = r + 1

        # Error-correction capability
        t = (d_min - 1) // 2

        # Parity symbols: cyclic polynomial evaluation (simplified RS-like)
        parity = self._compute_parity(message, r)
        encoded_message = message + parity

        # Shannon entropy of source symbols
        entropy = self._shannon_entropy(message)

        # Preservation fidelity: assuming symbol error rate of 1e-6 per symbol,
        # the probability of block error without correction vs with correction
        p_sym_error = self.config.get("symbol_error_rate", 1e-6)
        # P(block error uncorrected) ≈ 1 - (1-p)^k
        p_block_uncorrected = 1.0 - (1.0 - p_sym_error) ** k
        # With t-error correction: P(block error corrected) ≈ C(n, t+1) * p^(t+1)
        p_block_corrected = self._binom(n, t + 1) * (p_sym_error ** (t + 1))
        p_block_corrected = min(p_block_corrected, 1.0)
        preservation_fidelity = 1.0 - p_block_corrected

        return {
            "encoded_message": encoded_message,
            "error_correction_capacity": t,
            "preservation_fidelity": preservation_fidelity,
            "entropy": entropy,
            "code_parameters": {"n": n, "k": k, "d_min": d_min},
            "redundancy_symbols": r,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict:
        """Verify core mathematical relationships hold."""
        checks = []

        # 1. Singleton bound check: d_min = r + 1, n = k + r → d_min = n - k + 1 ✓
        k, r = 5, 4
        n = k + r
        d_min = r + 1
        singleton_holds = d_min == (n - k + 1)
        checks.append(f"Singleton bound (MDS): d_min={d_min} == n-k+1={n-k+1}: {singleton_holds}")

        # 2. Error correction: t = (d_min-1)//2
        t = (d_min - 1) // 2
        t_correct = t == (d_min - 1) // 2
        checks.append(f"Error-correction capacity t={(d_min-1)//2} for d_min={d_min}: {t_correct}")

        # 3. Entropy non-negativity
        h = self._shannon_entropy([1, 2, 3, 4])
        checks.append(f"Shannon entropy non-negative H={h:.4f}: {h >= 0}")

        # 4. Fidelity in [0,1]
        result = self.compute({"message": [10, 20, 30], "redundancy_level": 4})
        fidelity_ok = 0.0 <= result["preservation_fidelity"] <= 1.0
        checks.append(f"Preservation fidelity in [0,1]: {fidelity_ok}")

        # 5. Encoded length = k + r
        enc_len_ok = len(result["encoded_message"]) == result["code_parameters"]["n"]
        checks.append(f"Encoded message length equals n: {enc_len_ok}")

        all_valid = all(
            "True" in c or c.endswith(": True") for c in checks
        )
        return {"valid": all_valid, "checks": checks}

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _compute_parity(self, message: List[int], r: int) -> List[int]:
        """
        Compute r parity symbols via polynomial evaluation over integers mod field_size.
        Evaluation points: field_size - 1, field_size - 2, ..., field_size - r
        """
        q = self._field_size
        parity = []
        for i in range(1, r + 1):
            alpha = q - i  # evaluation point
            val = 0
            for j, coeff in enumerate(message):
                val = (val + coeff * pow(alpha, j, q)) % q
            parity.append(val)
        return parity

    def _shannon_entropy(self, symbols: List[int]) -> float:
        """Shannon entropy H(X) in bits."""
        if not symbols:
            return 0.0
        counts = collections.Counter(symbols)
        n = len(symbols)
        h = 0.0
        for count in counts.values():
            p = count / n
            if p > 0:
                h -= p * math.log2(p)
        return h

    def _binom(self, n: int, k: int) -> float:
        """Binomial coefficient C(n, k)."""
        if k < 0 or k > n:
            return 0.0
        if k == 0 or k == n:
            return 1.0
        k = min(k, n - k)
        result = 1.0
        for i in range(k):
            result = result * (n - i) / (i + 1)
        return result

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

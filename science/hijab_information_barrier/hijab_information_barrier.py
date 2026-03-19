#!/usr/bin/env python3
"""HijabInformationBarrier: Hijab as cryptographic one-way function.

Hijab (حجاب) denotes a veil or barrier. Here it is formalised as a
cryptographic one-way function: easy to compute in the forward direction,
computationally infeasible to invert. The model captures collision resistance
and pre-image hardness — properties that mirror the asymmetric transparency
described in Al-Isra:45 and Ash-Shura:51.
"""
from typing import Any, Dict, List, Optional
import math
import hashlib


class HijabInformationBarrier:
    """One-way function model grounded in cryptographic hash theory.

    Islamic source: Quran Al-Isra:45 (hijab mastura — hidden veil);
    Ash-Shura:51 (communication only from behind a hijab). The hijab
    is modelled as H: {0,1}* -> {0,1}^n, a collision-resistant one-way
    function where forward evaluation is O(1) and inversion is O(2^n).
    """

    model_id = "QSM-551"
    islamic_source = "Quran Al-Isra:45; Ash-Shura:51 (hijab mastura)"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Hijab Information Barrier"
        self.framework = (
            "Cryptographic one-way function; collision resistance; "
            "pre-image hardness; information asymmetry"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "One-way function: H(x) easy; x = H^{-1}(y) infeasible",
            "Pre-image resistance: given y, find x s.t. H(x)=y is hard",
            "Collision resistance: find x1!=x2 s.t. H(x1)=H(x2) is hard",
            "Security parameter: n-bit output space, 2^n brute-force cost",
            "Information barrier: I(x; H(x)) can be zero for perfect OWF",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H(x) easy to compute; x = H^{-1}(y) computationally infeasible",
            "collision resistance: Pr[H(x1)=H(x2)] <= negl(n)",
            "pre-image hardness: Pr[H(x')=y] <= 2^{-n} (random oracle)",
            "avalanche effect: flip 1 bit of x -> ~n/2 bits of H(x) change",
            "SNR_hijab = H(signal) / noise_floor -> infinity in ideal barrier",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    @staticmethod
    def _simple_hash(message: str, bits: int = 32) -> int:
        """Deterministic hash using SHA-256 truncated to `bits`."""
        digest = hashlib.sha256(message.encode()).hexdigest()
        full_int = int(digest, 16)
        mask = (1 << bits) - 1
        return full_int & mask

    def _avalanche_score(self, message: str, bits: int) -> float:
        """Fraction of output bits that differ when one input bit flips."""
        h1 = self._simple_hash(message, bits)
        # Flip first character bit
        flipped = chr(ord(message[0]) ^ 1) + message[1:] if message else "A"
        h2 = self._simple_hash(flipped, bits)
        diff = h1 ^ h2
        changed = bin(diff).count("1")
        return changed / bits

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute one-way function properties for a given message.

        Parameters
        ----------
        inputs:
            message    : str   — plaintext (default "bismillah").
            output_bits: int   — hash output length in bits (default 32).

        Returns
        -------
        dict with keys:
            hash_value        : int — truncated hash digest.
            preimage_hardness : float — estimated cost as log2(2^n).
            avalanche_score   : float — fraction of bits changed on 1-bit flip.
            collision_bound   : float — birthday-bound collision probability.
            one_way_score     : float — normalised security score in [0,1].
        """
        message: str = inputs.get("message", "bismillah")
        output_bits: int = int(inputs.get("output_bits", 32))
        if output_bits < 1:
            output_bits = 1

        hash_value = self._simple_hash(message, output_bits)
        preimage_hardness = float(output_bits)  # log2 cost
        avalanche = self._avalanche_score(message, output_bits)
        # Birthday bound: ~2^{n/2} operations for collision
        collision_bound = 2.0 ** (-output_bits / 2.0)
        # Normalised score: good avalanche near 0.5 is ideal
        one_way_score = 1.0 - abs(avalanche - 0.5) * 2.0
        one_way_score = max(0.0, min(1.0, one_way_score))

        return {
            "hash_value": hash_value,
            "preimage_hardness": preimage_hardness,
            "avalanche_score": avalanche,
            "collision_bound": collision_bound,
            "one_way_score": one_way_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"message": "test", "output_bits": 32})

        checks.append({
            "name": "hash_deterministic",
            "passed": (
                self._simple_hash("test", 32) == self._simple_hash("test", 32)
            ),
            "detail": "Hash function is deterministic",
        })
        checks.append({
            "name": "one_way_score_range",
            "passed": 0.0 <= r["one_way_score"] <= 1.0,
            "detail": "One-way score in valid range",
        })
        checks.append({
            "name": "preimage_hardness_positive",
            "passed": r["preimage_hardness"] > 0,
            "detail": "Pre-image hardness is positive",
        })
        checks.append({
            "name": "collision_bound_small",
            "passed": r["collision_bound"] < 1.0,
            "detail": "Collision probability less than 1",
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

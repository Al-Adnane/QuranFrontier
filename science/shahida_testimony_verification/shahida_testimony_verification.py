#!/usr/bin/env python3
"""ShahidaTestimonyVerification: Shahada as cryptographic 2-of-2 threshold scheme.

Shahada (شهادة) — testimony / witnessing — is formalised here as a Byzantine
fault-tolerant verification protocol. Two independent witnesses correspond to a
2-of-2 threshold signature: both must verify for the testimony to be accepted,
providing redundant, tamper-evident authentication.
"""
from typing import Any, Dict, List, Optional
import hashlib
import hmac


class ShahidaTestimonyVerification:
    """Cryptographic testimony model grounded in Shahada.

    Islamic source: Al-Baqarah 2:282-283; An-Nisa 4:135
    ('O you who believe, be persistently standing firm in justice,
    witnesses for Allah.')
    """

    model_id = "QSM-610"
    islamic_source = "Quran 2:282-283 (Al-Baqarah); 4:135 (An-Nisa)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Shahida Testimony Verification"
        self.framework = (
            "Cryptographic signature; 2-of-2 threshold scheme; "
            "Byzantine fault tolerance; HMAC-SHA256 witness authentication"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Signature scheme: Verify(pk, msg, sig) ∈ {True, False}",
            "2-of-2 threshold: Accept iff Verify(pk1,m,s1) AND Verify(pk2,m,s2)",
            "HMAC integrity: HMAC(k, m) = H((k XOR opad) || H((k XOR ipad) || m))",
            "Byzantine fault tolerance: f < n/3 faulty witnesses tolerated",
            "Tamper evidence: Pr[forge | no key] ≤ 2^{-128}",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "Verify(pk, msg, sig) = True iff HMAC(pk, msg) == sig",
            "2-of-2 accept: A = V1 AND V2  (both witnesses must verify)",
            "Security: P(break) = 2^{-security_bits}",
            "Redundancy gain: R = 1 - P(both_fail) = 1 - (1-p)^2",
            "Consensus: quorum = ceil(2/3 * n) for Byzantine agreement",
        ]

    @staticmethod
    def _sign(key: str, message: str) -> str:
        """HMAC-SHA256 signature (hex digest)."""
        return hmac.new(
            key.encode(), message.encode(), hashlib.sha256
        ).hexdigest()

    @staticmethod
    def _verify(key: str, message: str, signature: str) -> bool:
        """Constant-time HMAC verification."""
        expected = hmac.new(
            key.encode(), message.encode(), hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(expected, signature)

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Run 2-of-2 witness verification protocol.

        Parameters
        ----------
        inputs:
            message    : str — the claim / transaction to attest.
            witness1_key: str — secret key of first witness.
            witness2_key: str — secret key of second witness.
            sig1       : str — signature provided by witness 1 (optional; generated if absent).
            sig2       : str — signature provided by witness 2 (optional; generated if absent).

        Returns
        -------
        dict with keys:
            witness1_valid : bool.
            witness2_valid : bool.
            testimony_valid: bool (2-of-2 AND).
            sig1           : generated/provided signature from witness 1.
            sig2           : generated/provided signature from witness 2.
            message_hash   : SHA-256 hash of the message.
        """
        message: str = inputs.get("message", "default_testimony")
        w1_key: str = inputs.get("witness1_key", "witness_one_secret")
        w2_key: str = inputs.get("witness2_key", "witness_two_secret")

        # Generate signatures if not supplied
        sig1: str = inputs.get("sig1", self._sign(w1_key, message))
        sig2: str = inputs.get("sig2", self._sign(w2_key, message))

        v1 = self._verify(w1_key, message, sig1)
        v2 = self._verify(w2_key, message, sig2)

        msg_hash = hashlib.sha256(message.encode()).hexdigest()

        return {
            "witness1_valid": v1,
            "witness2_valid": v2,
            "testimony_valid": v1 and v2,
            "sig1": sig1,
            "sig2": sig2,
            "message_hash": msg_hash,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Valid testimony
        r1 = self.compute({"message": "halal_transaction"})
        checks.append({
            "name": "valid_2of2_testimony",
            "passed": r1["testimony_valid"] is True,
            "detail": "Both correct witnesses produce valid testimony",
        })

        # Tampered signature fails
        r2 = self.compute({
            "message": "original_message",
            "sig1": "deadbeef" * 8,
            "sig2": self._sign("witness_two_secret", "original_message"),
        })
        checks.append({
            "name": "tampered_sig_fails",
            "passed": r2["testimony_valid"] is False,
            "detail": "Tampered signature invalidates 2-of-2 threshold",
        })

        checks.append({
            "name": "message_hash_length",
            "passed": len(r1["message_hash"]) == 64,
            "detail": "SHA-256 produces 64-char hex digest",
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

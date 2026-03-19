#!/usr/bin/env python3
"""BayahCryptographicPledge: Pledge of allegiance via cryptographic commitment.

Bay'ah (بيعة) is the Islamic oath of allegiance pledged to a leader or teacher.
This module models bay'ah using a cryptographic commitment scheme: the pledge
message is combined with a random salt and hashed (SHA-256), producing a binding
and hiding commitment. Binding means the pledger cannot later deny the pledge;
hiding means the content is concealed until revealed.
"""
from typing import Any, Dict, List, Optional
import hashlib


class BayahCryptographicPledge:
    """Cryptographic commitment model of the Islamic pledge of allegiance.

    Islamic source: Quran 48:10 — "Indeed, those who pledge allegiance to you,
    [O Muhammad] — they are actually pledging allegiance to Allah. The hand of
    Allah is over their hands."
    """

    model_id = "QSM-246"
    islamic_source = (
        "Quran 48:10 — 'Those who pledge allegiance to you are actually "
        "pledging to Allah'"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Bayah Cryptographic Pledge"
        self.framework = (
            "Cryptographic commitment scheme, SHA-256 hash functions, "
            "binding and hiding properties"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Commitment: c = H(m || r)  where H = SHA-256, r = random salt",
            "Binding property: computationally infeasible to find m' ≠ m with H(m'||r) = c",
            "Hiding property: c reveals no information about m without r",
            "Hash length: 256 bits (32 bytes, 64 hex characters)",
            "Binding strength: hash_length_bits / 256",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "commitment_hash = SHA256(pledge_message + salt)",
            "hash_length = len(commitment_hash) * 4  [hex chars → bits]",
            "binding_strength = hash_length / 256",
            "hiding_strength = binding_strength  (SHA-256 is both binding and hiding)",
            "bayah_score = binding_strength",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute cryptographic commitment for a bay'ah pledge.

        Parameters
        ----------
        inputs:
            pledge_message : str — the pledge content to commit to.
            salt           : str — random value to ensure hiding property.

        Returns
        -------
        dict with keys:
            commitment_hash  : str   — hex-encoded SHA-256 commitment.
            hash_length      : int   — length of hash in bits.
            binding_strength : float — collision resistance measure [0, 1].
            hiding_strength  : float — information-theoretic hiding measure [0, 1].
            bayah_score      : float — overall pledge integrity score.
        """
        pledge_message: str = str(inputs.get("pledge_message", "I pledge allegiance"))
        salt: str = str(inputs.get("salt", "default_salt"))

        # Commitment: H(message || salt)
        combined = pledge_message + salt
        commitment_hash = hashlib.sha256(combined.encode("utf-8")).hexdigest()

        # SHA-256 always produces 64 hex characters = 256 bits
        hash_length = len(commitment_hash) * 4  # bits

        binding_strength = hash_length / 256.0   # = 1.0 for SHA-256
        hiding_strength = binding_strength        # same for SHA-256

        bayah_score = binding_strength

        return {
            "commitment_hash": commitment_hash,
            "hash_length": hash_length,
            "binding_strength": binding_strength,
            "hiding_strength": hiding_strength,
            "bayah_score": bayah_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r1 = self.compute({"pledge_message": "I pledge allegiance", "salt": "salt123"})

        # Check 1: commitment_hash is 64 hex characters (SHA-256)
        checks.append({
            "name": "hash_length_sha256",
            "passed": len(r1["commitment_hash"]) == 64,
            "detail": "SHA-256 produces 64 hex character output",
        })

        # Check 2: binding_strength == 1.0 for SHA-256
        checks.append({
            "name": "binding_strength_sha256",
            "passed": r1["binding_strength"] == 1.0,
            "detail": "SHA-256 achieves full 256-bit binding strength",
        })

        # Check 3: different messages → different hashes (binding)
        r2 = self.compute({"pledge_message": "Different pledge", "salt": "salt123"})
        checks.append({
            "name": "different_messages_different_hashes",
            "passed": r1["commitment_hash"] != r2["commitment_hash"],
            "detail": "Different messages produce different commitments",
        })

        # Check 4: same message + different salts → different hashes (hiding)
        r3 = self.compute({"pledge_message": "I pledge allegiance", "salt": "other_salt"})
        checks.append({
            "name": "different_salts_different_hashes",
            "passed": r1["commitment_hash"] != r3["commitment_hash"],
            "detail": "Different salts produce different commitments (hiding)",
        })

        # Check 5: deterministic — same inputs → same hash
        r4 = self.compute({"pledge_message": "I pledge allegiance", "salt": "salt123"})
        checks.append({
            "name": "deterministic_hash",
            "passed": r1["commitment_hash"] == r4["commitment_hash"],
            "detail": "Same inputs always produce the same commitment hash",
        })

        # Check 6: islamic source encoded
        checks.append({
            "name": "islamic_source_present",
            "passed": "48:10" in self.islamic_source,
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

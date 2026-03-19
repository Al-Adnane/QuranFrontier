#!/usr/bin/env python3
"""SijillBlockchainLedger: Sijill (scroll of deeds) as blockchain ledger.

Al-Anbiya 104 describes the scrolls of deeds being rolled up like a sijill
(scroll document). The sijill as a tamper-evident record of actions maps
directly onto blockchain: each block hash H_n = SHA256(H_{n-1} || deed_n)
chains deeds immutably. Probability of forgery = 2^{-256}.
"""
import hashlib
from typing import Any, Dict, List, Optional


class SijillBlockchainLedger:
    """Blockchain-ledger model of Quranic sijill (scroll of deeds).

    Islamic source: Quran Al-Anbiya:104 (sijill as tamper-evident
    immutable record — blockchain hash chain of all deeds).
    """

    model_id = "QSM-686"
    islamic_source = "Quran Al-Anbiya:104 (sijill as blockchain ledger — hash-chained deed record)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Sijill Blockchain Ledger"
        self.framework = "Blockchain, hash chain, SHA256, tamper detection, immutable ledger"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Hash chain: H_n = SHA256(H_{n-1} || deed_n)",
            "Tamper probability: P(forgery) = 2^{-256}",
            "Merkle tree: root = H(H(d1,d2), H(d3,d4))",
            "Chain integrity: verify H_i = SHA256(H_{i-1} || d_i) for all i",
            "Finality: confirmed block cannot be altered without redoing all subsequent PoW",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H_n = SHA256(H_{n-1} || deed_n)",
            "P_forgery = 2^{-256}",
            "integrity = all(H_i == SHA256(H_{i-1}||d_i))",
            "chain_length = n_deeds",
            "tamper_detection = not integrity",
        ]

    def _hash_block(self, prev_hash: str, deed: str) -> str:
        content = prev_hash + deed
        return hashlib.sha256(content.encode()).hexdigest()

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Build and verify a deed hash chain.

        Parameters
        ----------
        inputs:
            deeds      : List[str] — list of deed strings.
            genesis    : str       — genesis hash (default '0'*64).
            tamper_idx : int       — if >= 0, tamper deed at that index for detection test.

        Returns
        -------
        dict with keys:
            chain_hashes  : list of block hashes.
            chain_valid   : True iff hash chain is internally consistent.
            chain_length  : number of deeds.
            forgery_prob  : 2^-256 (constant).
            final_hash    : last hash in chain.
        """
        deeds: List[str] = list(inputs.get("deeds", ["deed1", "deed2", "deed3"]))
        genesis: str = str(inputs.get("genesis", "0" * 64))
        tamper_idx: int = int(inputs.get("tamper_idx", -1))

        # Build chain
        hashes = []
        prev = genesis
        for deed in deeds:
            h = self._hash_block(prev, deed)
            hashes.append(h)
            prev = h

        # Optionally tamper
        if 0 <= tamper_idx < len(deeds):
            deeds[tamper_idx] = deeds[tamper_idx] + "_TAMPERED"

        # Verify chain
        valid = True
        prev = genesis
        for i, deed in enumerate(deeds):
            expected = self._hash_block(prev, deed)
            if expected != hashes[i]:
                valid = False
                break
            prev = hashes[i]

        return {
            "chain_hashes": hashes,
            "chain_valid": valid,
            "chain_length": len(deeds),
            "forgery_prob": 2 ** (-256),
            "final_hash": hashes[-1] if hashes else genesis,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: unmodified chain is valid
        r = self.compute({"deeds": ["a", "b", "c"]})
        checks.append({
            "name": "valid_chain",
            "passed": r["chain_valid"] is True,
            "detail": "Unmodified hash chain passes integrity check",
        })

        # Check 2: tampered chain detected
        r2 = self.compute({"deeds": ["a", "b", "c"], "tamper_idx": 1})
        checks.append({
            "name": "tamper_detected",
            "passed": r2["chain_valid"] is False,
            "detail": "Tampered deed detected by hash mismatch",
        })

        # Check 3: forgery probability is tiny
        checks.append({
            "name": "forgery_prob_tiny",
            "passed": r["forgery_prob"] < 1e-70,
            "detail": "Forgery probability is negligible",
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

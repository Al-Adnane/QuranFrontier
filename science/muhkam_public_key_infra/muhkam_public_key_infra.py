#!/usr/bin/env python3
"""MuhkamPublicKeyInfra: Muhkam (clear verses) as public key infrastructure.

Al-Imran 7 distinguishes muhkam (clear, unambiguous) verses — the foundation
of the Book — from mutashabih (ambiguous) ones. Modelled as PKI: muhkam verses
are the public key (widely broadcast, unambiguous encoding), while deeper
interpretation (ta'wil) is the private key. RSA encryption: c = m^e mod n;
decryption requires private d = e^-1 mod phi(n).
"""
import math
from typing import Any, Dict, List, Optional


class MuhkamPublicKeyInfra:
    """PKI model of Quranic muhkam/mutashabih distinction.

    Islamic source: Quran Al-Imran:7 (muhkam as public key — clear canonical
    encoding; mutashabih as private interpretation key).
    """

    model_id = "QSM-684"
    islamic_source = "Quran Al-Imran:7 (muhkam as public key, mutashabih as private key in PKI)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Muhkam Public Key Infra"
        self.framework = "RSA cryptography, PKI, public/private key, message encoding, authentication"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "RSA encryption: c = m^e mod n",
            "RSA decryption: m = c^d mod n",
            "Key generation: n = p*q; phi(n) = (p-1)*(q-1)",
            "Private key: d = e^{-1} mod phi(n)  (extended Euclidean)",
            "Security: factoring n of 2048 bits is computationally infeasible",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "c = m^e mod n  (encrypt with public key e)",
            "m = c^d mod n  (decrypt with private key d)",
            "e*d = 1 mod phi(n)",
            "key_strength = log2(n) bits",
            "muhkam_clarity = 1 / ambiguity",
        ]

    def _mod_pow(self, base: int, exp: int, mod: int) -> int:
        """Fast modular exponentiation."""
        result = 1
        base = base % mod
        while exp > 0:
            if exp % 2 == 1:
                result = (result * base) % mod
            exp //= 2
            base = (base * base) % mod
        return result

    def _extended_gcd(self, a: int, b: int):
        if a == 0:
            return b, 0, 1
        g, x, y = self._extended_gcd(b % a, a)
        return g, y - (b // a) * x, x

    def _mod_inverse(self, e: int, phi_n: int) -> int:
        g, x, _ = self._extended_gcd(e % phi_n, phi_n)
        if g != 1:
            return -1
        return x % phi_n

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate small RSA encryption/decryption.

        Parameters
        ----------
        inputs:
            p        : int — prime p (default 61).
            q        : int — prime q (default 53).
            e        : int — public exponent (default 17).
            message  : int — plaintext integer < n.

        Returns
        -------
        dict with keys:
            n             : RSA modulus.
            public_key_e  : public exponent.
            private_key_d : private exponent.
            ciphertext    : encrypted message.
            decrypted     : recovered message.
            encryption_valid: True iff decrypted == message.
        """
        p: int = int(inputs.get("p", 61))
        q: int = int(inputs.get("q", 53))
        e: int = int(inputs.get("e", 17))
        m: int = int(inputs.get("message", 42))

        n = p * q
        phi_n = (p - 1) * (q - 1)
        m = m % n

        d = self._mod_inverse(e, phi_n)
        c = self._mod_pow(m, e, n)
        m_dec = self._mod_pow(c, d, n)

        return {
            "n": n,
            "public_key_e": e,
            "private_key_d": d,
            "ciphertext": c,
            "decrypted": m_dec,
            "encryption_valid": m_dec == m,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: decryption recovers message
        r = self.compute({"p": 61, "q": 53, "e": 17, "message": 42})
        checks.append({
            "name": "rsa_decrypt_correct",
            "passed": r["encryption_valid"] is True,
            "detail": "RSA decryption recovers original message",
        })

        # Check 2: different message -> different ciphertext
        r2 = self.compute({"p": 61, "q": 53, "e": 17, "message": 100})
        checks.append({
            "name": "different_message_different_cipher",
            "passed": r["ciphertext"] != r2["ciphertext"],
            "detail": "Different messages produce different ciphertexts",
        })

        # Check 3: n = p*q
        checks.append({
            "name": "n_is_product",
            "passed": r["n"] == 61 * 53,
            "detail": "RSA modulus n = p*q",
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

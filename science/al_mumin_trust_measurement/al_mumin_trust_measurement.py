#!/usr/bin/env python3
"""AlMuminTrustMeasurement: Al-Mumin as quantum measurement operator granting security.

Al-Mumin (المؤمن) — The Faithful/Grantor of Security — appears in Al-Hashr:23.
Al-Baqarah:283 emphasises trust (amana). This model formalises Al-Mumin as a
projective measurement operator M_aman = |aman><aman| in quantum mechanics.
The probability of security P(security) = <psi|M|psi> is the expectation value
of the trust operator in state psi.
"""
from typing import Any, Dict, List, Optional
import math


class AlMuminTrustMeasurement:
    """Quantum measurement model of divine security (Al-Mumin).

    Islamic source: Quran Al-Hashr:23; Al-Baqarah:283
    ('Al-Mu'min Al-Muhaymin Al-'Aziz').
    """

    model_id = "QSM-580"
    islamic_source = "Quran Al-Hashr:23; Al-Baqarah:283 ('Al-Mu'min Al-Muhaymin')"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Mumin Trust Measurement"
        self.framework = "Quantum measurement theory, projective measurement, expectation value"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Measurement operator: M_aman = |aman><aman|",
            "Security probability: P = <psi|M_aman|psi> = |<aman|psi>|^2",
            "Born rule: P(outcome) = |<m|psi>|^2",
            "Normalisation: <psi|psi> = 1",
            "Trust expectation: E[trust] = sum_i m_i * |<i|psi>|^2",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "M_aman = |aman><aman|  (projector onto security state)",
            "P(security) = |<aman|psi>|^2",
            "Completeness: sum_i M_i = I",
            "Post-measurement state: |psi'> = M|psi> / ||M|psi>||",
            "Trust = <psi|M_trust|psi>  (expectation value)",
        ]

    def _inner_product(self, v1: List[float], v2: List[float]) -> float:
        """Real inner product <v1|v2>."""
        n = min(len(v1), len(v2))
        return sum(v1[i] * v2[i] for i in range(n))

    def _norm(self, v: List[float]) -> float:
        """L2 norm."""
        return math.sqrt(sum(x ** 2 for x in v))

    def _normalise(self, v: List[float]) -> List[float]:
        """Normalise vector."""
        n = self._norm(v)
        if n < 1e-12:
            return v
        return [x / n for x in v]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute security measurement probability.

        Parameters
        ----------
        inputs:
            psi       : list[float] — quantum state (default [0.8, 0.6]).
            aman_state: list[float] — security basis state (default [1.0, 0.0]).

        Returns
        -------
        dict with keys:
            security_prob      : P(security) = |<aman|psi>|^2.
            trust_expectation  : expectation value of trust operator.
            state_norm         : norm of input state.
            post_measurement   : collapsed state after measurement.
            is_normalised      : True if |psi| ~ 1.
        """
        psi: List[float] = inputs.get("psi", [0.8, 0.6])
        aman: List[float] = inputs.get("aman_state", [1.0, 0.0])

        psi = [float(x) for x in psi]
        aman = [float(x) for x in aman]

        # Pad to same length
        n = max(len(psi), len(aman))
        psi = psi + [0.0] * (n - len(psi))
        aman = aman + [0.0] * (n - len(aman))

        psi_norm = self._norm(psi)
        psi_n = self._normalise(psi)
        aman_n = self._normalise(aman)

        # <aman|psi>
        overlap = self._inner_product(aman_n, psi_n)
        security_prob = overlap ** 2

        # Trust expectation = security_prob (binary: security or not)
        trust_expectation = security_prob

        # Post-measurement state (projected onto aman then renormalised)
        proj = [aman_n[i] * overlap for i in range(n)]
        proj_norm = self._norm(proj)
        post_meas = self._normalise(proj) if proj_norm > 1e-12 else aman_n

        return {
            "security_prob": security_prob,
            "trust_expectation": trust_expectation,
            "state_norm": psi_norm,
            "post_measurement": post_meas,
            "is_normalised": abs(psi_norm - 1.0) < 0.01,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Aligned: psi = aman → P=1
        r_full = self.compute({"psi": [1.0, 0.0], "aman_state": [1.0, 0.0]})
        checks.append({
            "name": "full_security_aligned",
            "passed": abs(r_full["security_prob"] - 1.0) < 1e-9,
            "detail": "State aligned with security basis gives P=1",
        })
        # Orthogonal: psi ⊥ aman → P=0
        r_zero = self.compute({"psi": [0.0, 1.0], "aman_state": [1.0, 0.0]})
        checks.append({
            "name": "zero_security_orthogonal",
            "passed": abs(r_zero["security_prob"]) < 1e-9,
            "detail": "State orthogonal to security basis gives P=0",
        })
        checks.append({
            "name": "prob_in_range",
            "passed": 0.0 <= r_full["security_prob"] <= 1.0,
            "detail": "Security probability is in [0,1]",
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

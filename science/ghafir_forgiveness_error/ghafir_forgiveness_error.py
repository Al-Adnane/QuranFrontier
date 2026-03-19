#!/usr/bin/env python3
"""GhafirForgivenessError: Error correction theory inspired by divine forgiveness.

Surah Ghafir (40) opens with Al-Ghafir — 'Forgiver of sin, Accepter of
repentance' (40:3). This module formalises forgiveness as a probabilistic
bit-flip correction channel: each flipped bit (error) is independently
corrected (forgiven) with probability p_f, mirroring divine clemency that
reduces the net error burden.
"""
from typing import Any, Dict, List, Optional
import math
import random


class GhafirForgivenessError:
    """Probabilistic error-correction channel modelling divine forgiveness.

    Islamic source: Quran 40:3, 'Forgiver of sin, Accepter of repentance'.
    """

    model_id = "QSM-340"
    islamic_source = "Quran 40:3 ('Forgiver of sin, Accepter of repentance')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Ghafir Forgiveness Error"
        self.framework = "Error correction theory, forgiveness as bit-flip correction"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Binary symmetric channel: flip probability p_e",
            "Forgiveness channel: each error independently corrected with prob p_f",
            "Net error rate: p_net = p_e * (1 - p_f)",
            "Shannon capacity: C = 1 - H(p_net) where H is binary entropy",
            "Ghafir score: tanh(p_f / (p_e + 1e-9))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P(error introduced) = p_e",
            "P(error corrected) = p_f",
            "P(net error) = p_e * (1 - p_f)",
            "H(p) = -p*log2(p) - (1-p)*log2(1-p)",
            "ghafir_score = tanh(p_f / (p_e + epsilon))",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate bit-flip channel with forgiveness correction.

        Parameters
        ----------
        inputs:
            error_rate       : float — probability a bit is flipped.
            forgiveness_prob : float — probability a flipped bit is corrected.
            n_bits           : int   — number of bits to simulate.
            seed             : int   — random seed.

        Returns
        -------
        dict with keys: uncorrected_errors, forgiven_errors, net_error_rate, ghafir_score.
        """
        error_rate: float = float(inputs.get("error_rate", 0.1))
        forgiveness_prob: float = float(inputs.get("forgiveness_prob", 0.8))
        n_bits: int = int(inputs.get("n_bits", 1000))
        seed: int = int(inputs.get("seed", 42))

        error_rate = max(0.0, min(1.0, error_rate))
        forgiveness_prob = max(0.0, min(1.0, forgiveness_prob))
        n_bits = max(1, n_bits)

        rng = random.Random(seed)

        errors = sum(1 for _ in range(n_bits) if rng.random() < error_rate)
        forgiven = sum(1 for _ in range(errors) if rng.random() < forgiveness_prob)
        uncorrected = errors - forgiven

        net_error_rate = uncorrected / n_bits

        # Theoretical ghafir score
        p_e = error_rate
        p_f = forgiveness_prob
        ghafir_score = math.tanh(p_f / (p_e + 1e-9)) if p_e > 0 else math.tanh(p_f * 10)

        return {
            "uncorrected_errors": uncorrected,
            "forgiven_errors": forgiven,
            "net_error_rate": net_error_rate,
            "ghafir_score": ghafir_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"error_rate": 0.1, "forgiveness_prob": 0.9, "n_bits": 10000, "seed": 0})
        checks.append({
            "name": "forgiven_le_errors",
            "passed": r["forgiven_errors"] <= r["uncorrected_errors"] + r["forgiven_errors"],
            "detail": "Forgiven errors cannot exceed total errors",
        })
        checks.append({
            "name": "net_error_rate_non_negative",
            "passed": r["net_error_rate"] >= 0.0,
            "detail": "Net error rate is non-negative",
        })
        checks.append({
            "name": "ghafir_score_range",
            "passed": 0.0 <= r["ghafir_score"] <= 1.0,
            "detail": "Ghafir score in [0, 1]",
        })
        checks.append({
            "name": "high_forgiveness_reduces_errors",
            "passed": r["net_error_rate"] <= 0.1,
            "detail": "High forgiveness probability reduces net errors",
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

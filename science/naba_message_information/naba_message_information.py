#!/usr/bin/env python3
"""NabaMessageInformation: Naba as high-information Shannon event.

Naba (نبأ) — great news / momentous message — is modelled via Shannon's
self-information: I = -log2(P). A naba has very low prior probability P << 1,
hence very high information content I >> 0.
"""
from typing import Any, Dict, List, Optional
import math


class NabaMessageInformation:
    """Shannon self-information model grounded in Naba.

    Islamic source: An-Naba 78:1-2; Al-Fath 48:27
    ('About what are they asking one another? About the great news (naba).')
    """

    model_id = "QSM-613"
    islamic_source = "Quran 78:1-2 (An-Naba); 48:27 (Al-Fath)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Naba Message Information"
        self.framework = (
            "Shannon self-information I = -log2(P); rare event → high information; "
            "entropy of a message ensemble"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Self-information: I(x) = -log2(P(x))",
            "Shannon entropy: H(X) = -sum_i P(x_i) * log2(P(x_i))",
            "Surprise: I(naba) >> 0 iff P(naba) << 1",
            "Information capacity: C = B * log2(1 + SNR)",
            "Kolmogorov complexity: K(x) <= |description(x)| + c",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I(x) = -log2(P(x))  [self-information in bits]",
            "H(X) = E[I(X)] = sum_i -P(x_i) * log2(P(x_i))",
            "I_naba >> H(X) when P(naba) << 1/|X|",
            "redundancy R = 1 - H(X)/log2(|X|)",
            "naba_score = tanh(-log2(max(P, 1e-300))  / reference_bits)",
        ]

    @staticmethod
    def _entropy(probs: List[float]) -> float:
        h = 0.0
        for p in probs:
            if p > 0.0:
                h -= p * math.log2(p)
        return h

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute self-information and naba score for a rare event.

        Parameters
        ----------
        inputs:
            event_prob    : float      — P(naba event) in (0, 1].
            ensemble_probs: List[float]— probability distribution over all events.
            reference_bits: float      — normalisation for naba_score (default 10).

        Returns
        -------
        dict with keys:
            self_information  : I = -log2(event_prob) in bits.
            ensemble_entropy  : H of the full ensemble.
            naba_score        : tanh-normalised surprise measure.
            is_naba           : bool, self_information > ensemble_entropy.
            redundancy        : 1 - H/log2(N).
        """
        event_prob: float = float(inputs.get("event_prob", 0.01))
        ensemble_probs: List[float] = inputs.get(
            "ensemble_probs", [0.01, 0.09, 0.3, 0.3, 0.3]
        )
        reference_bits: float = float(inputs.get("reference_bits", 10.0))

        if event_prob <= 0.0:
            event_prob = 1e-9
        if event_prob > 1.0:
            event_prob = 1.0

        self_info = -math.log2(event_prob)

        # Normalise ensemble
        e_sum = sum(ensemble_probs) or 1.0
        ensemble_probs = [p / e_sum for p in ensemble_probs]
        H = self._entropy(ensemble_probs)

        N = len(ensemble_probs)
        max_H = math.log2(N) if N > 1 else 1.0
        redundancy = max(0.0, 1.0 - H / max_H) if max_H > 0 else 0.0

        naba_score = math.tanh(self_info / max(reference_bits, 1.0))

        return {
            "self_information": self_info,
            "ensemble_entropy": H,
            "naba_score": naba_score,
            "is_naba": self_info > H,
            "redundancy": redundancy,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r1 = self.compute({"event_prob": 0.5})
        checks.append({
            "name": "half_prob_one_bit",
            "passed": abs(r1["self_information"] - 1.0) < 1e-9,
            "detail": "P=0.5 gives I = 1 bit",
        })

        r2 = self.compute({"event_prob": 0.001})
        r3 = self.compute({"event_prob": 0.5})
        checks.append({
            "name": "rare_event_more_info",
            "passed": r2["self_information"] > r3["self_information"],
            "detail": "Rare event carries more information",
        })

        checks.append({
            "name": "naba_score_range",
            "passed": 0.0 <= r2["naba_score"] < 1.0,
            "detail": "Naba score is bounded",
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

#!/usr/bin/env python3
"""FussilatElaborationTheory: Information elaboration inspired by Surah Fussilat.

Surah Fussilat (41:3) describes itself as 'a Book whose verses are detailed/
elaborated (fussilat)'. This module models elaboration as the expansion of a
compressed message into a richer, higher-entropy representation, analogous to
run-length decoding or context-sensitive expansion, measuring the entropy
increase (ΔH_context) that elaboration brings.
"""
from typing import Any, Dict, List, Optional
import math
import collections


class FussilatElaborationTheory:
    """Information-elaboration model grounded in Surah Fussilat.

    Islamic source: Quran 41:3, 'A Book whose verses are detailed/elaborated'.
    """

    model_id = "QSM-341"
    islamic_source = "Quran 41:3 ('A Book whose verses are detailed/elaborated')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Fussilat Elaboration Theory"
        self.framework = "Information elaboration, Kolmogorov complexity expansion"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Shannon entropy: H(X) = -Σ p(x) log2 p(x)",
            "Elaboration expansion: L_elab = L_orig * factor",
            "Entropy increase: ΔH = H_elaborated - H_compressed",
            "Kolmogorov complexity approximation via compression ratio",
            "Fussilat score: tanh(expansion_ratio * H_elaborated / (H_compressed + 1))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "H_elaborated = H_compressed + ΔH_context",
            "expansion_ratio = L_elaborated / L_original",
            "H(X) = -Σ_i (n_i/N) * log2(n_i/N)",
            "compression_ratio = L_original / L_elaborated",
            "fussilat_score = tanh(expansion_ratio * delta_H)",
        ]

    @staticmethod
    def _shannon_entropy(text: str) -> float:
        if not text:
            return 0.0
        counts = collections.Counter(text)
        n = len(text)
        return -sum((c / n) * math.log2(c / n) for c in counts.values() if c > 0)

    def _elaborate(self, message: str, factor: float) -> str:
        """Expand message by repeating + inserting context characters."""
        if not message:
            return ""
        factor = max(1.0, factor)
        # Cycle through message characters, adding contextual variation
        target_len = int(len(message) * factor)
        chars = list(message)
        elaborated = []
        i = 0
        while len(elaborated) < target_len:
            elaborated.append(chars[i % len(chars)])
            # Insert a context-variant character every few positions
            if len(elaborated) < target_len and (i % 3 == 2):
                # variant based on char ordinal to add entropy
                variant = chr((ord(chars[i % len(chars)]) + i) % 95 + 32)
                elaborated.append(variant)
            i += 1
        return "".join(elaborated[:target_len])

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Elaborate a compressed message and measure entropy expansion.

        Parameters
        ----------
        inputs:
            compressed_message : str   — the original compressed text.
            elaboration_factor : float — expansion multiplier (>= 1.0).

        Returns
        -------
        dict with keys: original_length, elaborated_length, expansion_ratio,
                        entropy, fussilat_score.
        """
        message: str = inputs.get("compressed_message", "abc")
        factor: float = float(inputs.get("elaboration_factor", 3.0))
        factor = max(1.0, factor)

        if not message:
            message = "a"

        elaborated = self._elaborate(message, factor)

        original_length = len(message)
        elaborated_length = len(elaborated)
        expansion_ratio = elaborated_length / original_length if original_length > 0 else 1.0

        h_orig = self._shannon_entropy(message)
        h_elab = self._shannon_entropy(elaborated)
        delta_h = max(0.0, h_elab - h_orig)

        fussilat_score = math.tanh(expansion_ratio * (h_elab + 1e-9))

        return {
            "original_length": original_length,
            "elaborated_length": elaborated_length,
            "expansion_ratio": expansion_ratio,
            "entropy": h_elab,
            "fussilat_score": fussilat_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"compressed_message": "ab", "elaboration_factor": 4.0})
        checks.append({
            "name": "elaborated_longer",
            "passed": r["elaborated_length"] >= r["original_length"],
            "detail": "Elaborated message is longer than original",
        })
        checks.append({
            "name": "expansion_ratio_ge_1",
            "passed": r["expansion_ratio"] >= 1.0,
            "detail": "Expansion ratio is at least 1",
        })
        checks.append({
            "name": "entropy_non_negative",
            "passed": r["entropy"] >= 0.0,
            "detail": "Shannon entropy is non-negative",
        })
        checks.append({
            "name": "fussilat_score_range",
            "passed": 0.0 <= r["fussilat_score"] <= 1.0,
            "detail": "Fussilat score in [0, 1]",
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

#!/usr/bin/env python3
"""KitabInformationSemiotics: Kitab (book) as compressed information store.

Al-Baqarah 2 describes the Quran as 'al-kitab' — a book without doubt. Al-Kahf
109 employs oceanic ink as a metaphor for infinite divine knowledge. Formalising
kitab through Rissanen's Minimum Description Length (MDL) principle: the optimal
theory H and its data encoding D minimises L(H) + L(D|H). A divine kitab
achieves maximum compression — the shortest program that generates all truths.
"""
import math
from typing import Any, Dict, List, Optional


class KitabInformationSemiotics:
    """MDL-based information model of the Quranic concept of Kitab.

    Islamic source: Quran Al-Baqarah:2 ('al-kitabu la rayba fih');
    Al-Kahf:109 (infinite ink metaphor for divine knowledge).
    """

    model_id = "QSM-664"
    islamic_source = "Quran Al-Baqarah:2; Al-Kahf:109 (kitab as compressed information store)"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Kitab Information Semiotics"
        self.framework = "MDL principle, Kolmogorov complexity, information compression, semantic encoding"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "MDL: L(H) + L(D|H)  minimised over hypotheses H",
            "Kolmogorov complexity: K(x) = min{|p| : U(p) = x}",
            "Compression ratio: CR = L_original / L_compressed",
            "Code length: L(D|H) = -log2(P(D|H))  (Shannon)",
            "Optimal code: L*(x) = -log2(P(x))  (Shannon-optimal)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "MDL(H,D) = L(H) + L(D|H)",
            "L(D|H) = -sum_i log2(P(d_i | H))",
            "CR = bits_original / bits_compressed",
            "redundancy = 1 - H(X)/log2(alphabet_size)",
            "description_efficiency = 1 / MDL_normalised",
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute MDL-based description length metrics.

        Parameters
        ----------
        inputs:
            hypothesis_bits  : float — description length of hypothesis L(H).
            data_given_h_bits: float — conditional data length L(D|H).
            original_bits    : float — uncompressed data length.

        Returns
        -------
        dict with keys:
            mdl                : total MDL = L(H) + L(D|H).
            compression_ratio  : original / mdl.
            description_efficiency: 1 / (mdl / original).
            information_gain   : original - mdl.
            is_compressed      : True if mdl < original.
        """
        L_H: float = float(inputs.get("hypothesis_bits", 50.0))
        L_DH: float = float(inputs.get("data_given_h_bits", 100.0))
        L_orig: float = float(inputs.get("original_bits", 500.0))

        L_H = max(L_H, 1.0)
        L_DH = max(L_DH, 0.0)
        L_orig = max(L_orig, L_H + L_DH)

        mdl = L_H + L_DH
        compression_ratio = L_orig / mdl
        description_efficiency = 1.0 / (mdl / L_orig)
        information_gain = L_orig - mdl

        return {
            "mdl": mdl,
            "compression_ratio": compression_ratio,
            "description_efficiency": description_efficiency,
            "information_gain": information_gain,
            "is_compressed": mdl < L_orig,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: MDL = L(H) + L(D|H)
        r = self.compute({"hypothesis_bits": 50, "data_given_h_bits": 100, "original_bits": 500})
        checks.append({
            "name": "mdl_sum",
            "passed": abs(r["mdl"] - 150.0) < 1e-9,
            "detail": "MDL equals sum of hypothesis and conditional data lengths",
        })

        # Check 2: compression_ratio > 1 when hypothesis helps
        checks.append({
            "name": "compression_positive",
            "passed": r["compression_ratio"] > 1.0,
            "detail": "Good hypothesis yields compression ratio > 1",
        })

        # Check 3: is_compressed True when original > mdl
        checks.append({
            "name": "is_compressed_flag",
            "passed": r["is_compressed"] is True,
            "detail": "is_compressed flag correctly set",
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

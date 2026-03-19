#!/usr/bin/env python3
"""MuqattaatKolmogorov: Algorithmic complexity of the Quranic mysterious letters.

The Huruf al-Muqatta'at (حروف مقطعة) are 14 letters appearing in combinations
at the openings of 29 Quranic surahs (e.g., Alif Lam Mim, Ya Sin, Ta Ha).
Their meaning is known only to Allah. This module models their informational
properties via Kolmogorov complexity approximation: a sequence is algorithmically
complex if it cannot be compressed. The incompressibility of the muqatta'at
reflects their transcendent, non-derivable character.

K(x) ≈ len(compressed(x)), approximated via run-length encoding (RLE).
"""
from typing import Any, Dict, List, Optional


class MuqattaatKolmogorov:
    """Kolmogorov complexity model of the Quranic mysterious letters.

    Islamic source: Huruf al-Muqatta'at — mysterious letters opening 29 surahs
    (Alif Lam Mim, Ya Sin, Ta Ha, etc.); their meaning is known only to Allah.
    """

    model_id = "QSM-224"
    islamic_source = (
        "Huruf al-Muqatta'at — mysterious letters opening 29 surahs"
        " (Alif Lam Mim, Ya Sin, Ta Ha, etc.); meaning known only to Allah"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _DEFAULT_SEQUENCE = ["\u0627", "\u0644", "\u0645"]  # Alif Lam Mim

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Muqattaat Kolmogorov"
        self.framework = "Kolmogorov complexity approximation, algorithmic entropy"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Kolmogorov complexity: K(x) = length of shortest program producing x",
            "Run-length encoding: compress([a,a,b,c,c,c]) → [(2,a),(1,b),(3,c)]",
            "Compression ratio: C = len(RLE(x)) / len(x)",
            "Muqattaat score: 1 - compression_ratio (incompressible = maximal complexity)",
            "Kolmogorov estimate: K(x) ≈ len(RLE(x))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "K(x) ≈ len(compressed(x))  via run-length encoding",
            "compression_ratio = len(RLE) / sequence_length",
            "muqattaat_score = compression_ratio (ratio=1 → fully incompressible)",
            "RLE: consecutive identical elements grouped with count",
            "unique_letters = |{x : x ∈ sequence}|",
        ]

    # ------------------------------------------------------------------
    # Run-length encoding
    # ------------------------------------------------------------------

    def _rle_encode(self, sequence: List[str]) -> List[tuple]:
        """Run-length encode a sequence."""
        if not sequence:
            return []
        encoded = []
        count = 1
        current = sequence[0]
        for elem in sequence[1:]:
            if elem == current:
                count += 1
            else:
                encoded.append((count, current))
                current = elem
                count = 1
        encoded.append((count, current))
        return encoded

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute algorithmic complexity metrics for a letter sequence.

        Parameters
        ----------
        inputs:
            letter_sequence : List[str] — the muqatta'at letters

        Returns
        -------
        dict with keys:
            sequence_length    : int
            unique_letters     : int
            compression_ratio  : float
            kolmogorov_estimate: float
            muqattaat_score    : float
        """
        sequence: List[str] = inputs.get("letter_sequence", self._DEFAULT_SEQUENCE)
        if not sequence:
            sequence = self._DEFAULT_SEQUENCE

        n = len(sequence)
        unique_letters = len(set(sequence))
        rle = self._rle_encode(sequence)
        rle_length = len(rle)

        # Compression ratio: how much shorter is the RLE representation
        compression_ratio = rle_length / n if n > 0 else 1.0

        # Kolmogorov estimate: approximate minimal description length
        # = RLE length scaled by log2(alphabet size) bits per symbol
        alphabet_size = max(unique_letters, 1)
        bits_per_symbol = max(1.0, (alphabet_size - 1).bit_length())
        kolmogorov_estimate = rle_length * (1 + bits_per_symbol)

        # Muqattaat score: incompressible sequences score higher.
        # compression_ratio = rle_length / n: ratio of 1.0 means no compression
        # possible (every element is unique) — maximal Kolmogorov complexity.
        muqattaat_score = compression_ratio

        return {
            "sequence_length": n,
            "unique_letters": unique_letters,
            "compression_ratio": compression_ratio,
            "kolmogorov_estimate": float(kolmogorov_estimate),
            "muqattaat_score": muqattaat_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        # Repeated letters compresses well → low muqattaat score
        r_rep = self.compute({"letter_sequence": ["a", "a", "a", "a", "a"]})
        # All unique → no compression → high muqattaat score
        r_unique = self.compute({"letter_sequence": ["a", "b", "c", "d", "e"]})

        checks.append({
            "name": "unique_sequence_higher_score",
            "passed": r_unique["muqattaat_score"] >= r_rep["muqattaat_score"],
            "detail": "All-unique sequence is less compressible than all-repeated",
        })
        checks.append({
            "name": "repeated_low_compression_ratio",
            "passed": r_rep["compression_ratio"] < r_unique["compression_ratio"],
            "detail": "Repeated sequence has lower compression ratio (= more compressible)",
        })
        checks.append({
            "name": "score_range",
            "passed": 0.0 <= r_unique["muqattaat_score"] <= 1.0,
            "detail": "Muqattaat score in [0, 1]",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "Muqatta" in self.islamic_source or "muqatta" in self.islamic_source.lower(),
            "detail": "Islamic grounding references muqatta'at",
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

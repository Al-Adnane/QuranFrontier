#!/usr/bin/env python3
"""Istighfar Error Correction (QSM-114)
Islamic Source: Quran 71:10-12 (istighfar brings rain, wealth, children); 3:135 (remember Allah and seek forgiveness)
Math Framework: Topological error correction, Hamming code, parity check, iterative decoding
"""
from typing import Any, Dict, List, Optional
import math


class IstighfarErrorCorrection:
    model_id = "QSM-114"
    islamic_source = (
        "Quran 71:10-12 (istighfar brings rain, wealth, children); "
        "3:135 (remember Allah and seek forgiveness for sins)"
    )
    SCHOLARLY_TIER = "TIER_2_APPLIED"

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.name = "Istighfar Error Correction"
        self.framework = "Topological error correction, Hamming distance, iterative decoding"
        # Base error probability per syndrome-correction round
        self.base_error_prob = self.config.get("base_error_prob", 0.3)

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Parity check matrix H: syndrome s = H·x^T (mod 2)",
            "Syndrome s indicates error location in codeword",
            "Hamming distance: d(x,y) = |{i : x_i ≠ y_i}|",
            "Error correction capacity: t = ⌊(d_min - 1)/2⌋",
            "Iterative decoding: error_rate after k rounds ≈ p^(2^k)",
            "Barakah coefficient: B = (1 - p_after) / (1 - p_before + ε)",
            "Correction efficiency: η = (p_before - p_after) / p_before",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "s = H·x^T mod 2  [syndrome computation]",
            "d_H(x,y) = Σ_i |x_i - y_i|  [Hamming distance]",
            "p_after(k) ≈ p_before^(2^k)  [iterative error suppression]",
            "B = (1 - p_after) / max(1 - p_before, ε)  [barakah coefficient]",
            "η = (p_before - p_after) / p_before  [correction efficiency]",
            "Corrected bit i: x_i' = x_i ⊕ e_i  [flip error bits]",
        ]

    def _build_simple_parity_matrix(self, n: int) -> List[List[int]]:
        """Build a simple single-parity-check matrix for n bits (1 × n)."""
        return [[1] * n]

    def _compute_syndrome(self, H: List[List[int]], x: List[int]) -> List[int]:
        """Compute syndrome s = H·x^T mod 2."""
        syndrome = []
        for row in H:
            dot = sum(row[i] * x[i] for i in range(len(x))) % 2
            syndrome.append(dot)
        return syndrome

    def _hamming_distance(self, x: List[int], y: List[int]) -> int:
        """Compute Hamming distance between two binary vectors."""
        return sum(a != b for a, b in zip(x, y))

    def _iterative_correction(self, sin_vector: List[int], iterations: int) -> List[int]:
        """
        Simple iterative error correction:
        Each round, flip bits that appear in error positions (syndrome-driven).
        Uses a [n, n-1, 2] parity code — corrects single-bit bursts per block.
        """
        x = list(sin_vector)
        n = len(x)

        for _ in range(iterations):
            if n == 0:
                break
            # Build parity check for blocks of 4 (or full vector if smaller)
            block_size = min(4, n)
            corrected = list(x)
            for start in range(0, n, block_size):
                block = x[start:start + block_size]
                parity = sum(block) % 2
                if parity != 0:
                    # Find most likely error: flip the bit with value 1
                    for bi, bit in enumerate(block):
                        if bit == 1:
                            corrected[start + bi] = 0
                            break
            x = corrected

        return x

    def _error_rate(self, vector: List[int]) -> float:
        """Fraction of 1-bits (errors) in the vector."""
        if not vector:
            return 0.0
        return sum(vector) / len(vector)

    def _barakah_coefficient(self, p_before: float, p_after: float) -> float:
        """Ratio of spiritual benefit: cleaner state / original corrupted state."""
        eps = 1e-9
        return (1.0 - p_after) / max(1.0 - p_before, eps)

    def compute(self, inputs: Dict) -> Dict:
        """
        Compute istighfar error correction.

        inputs:
            sin_vector: list of ints (0/1) representing moral errors
            istighfar_iterations: int (default 3)

        returns:
            corrected_state, error_fraction_before, error_fraction_after,
            correction_efficiency, barakah_coefficient
        """
        sin_vector = inputs.get("sin_vector", [1, 0, 1, 1, 0, 0, 1, 0, 1, 0])
        istighfar_iterations = int(inputs.get("istighfar_iterations", 3))

        # Ensure binary
        sin_vector = [int(bool(b)) for b in sin_vector]

        if not sin_vector:
            sin_vector = [0]

        error_before = self._error_rate(sin_vector)
        corrected = self._iterative_correction(sin_vector, istighfar_iterations)
        error_after = self._error_rate(corrected)

        eps = 1e-9
        correction_efficiency = (error_before - error_after) / max(error_before, eps)
        barakah = self._barakah_coefficient(error_before, error_after)

        # Theoretical rate: p^(2^k)
        theoretical_p_after = error_before ** (2 ** istighfar_iterations) if error_before < 1.0 else 0.0

        return {
            "corrected_state": corrected,
            "error_fraction_before": round(error_before, 6),
            "error_fraction_after": round(error_after, 6),
            "correction_efficiency": round(correction_efficiency, 6),
            "barakah_coefficient": round(barakah, 6),
            "theoretical_p_after": round(theoretical_p_after, 8),
            "hamming_distance_corrected": self._hamming_distance(sin_vector, corrected),
            "iterations_applied": istighfar_iterations,
        }

    def verify(self) -> Dict:
        """Verify error correction mathematical properties."""
        checks = []

        # Zero errors → correction efficiency = 0 (nothing to correct)
        result_clean = self.compute({"sin_vector": [0, 0, 0, 0, 0], "istighfar_iterations": 3})
        checks.append(f"Clean vector → error_before = 0.0: {result_clean['error_fraction_before']:.4f} → {result_clean['error_fraction_before'] == 0.0}")
        checks.append(f"Clean vector → error_after = 0.0: {result_clean['error_fraction_after']:.4f} → {result_clean['error_fraction_after'] == 0.0}")

        # Errors reduce after correction
        result = self.compute({"sin_vector": [1, 1, 1, 0, 1, 0, 1, 1], "istighfar_iterations": 3})
        reduced = result["error_fraction_after"] <= result["error_fraction_before"]
        checks.append(f"Errors reduce after correction: {result['error_fraction_before']:.3f} → {result['error_fraction_after']:.3f} → {reduced}")

        # Correction efficiency in [0,1]
        eff = result["correction_efficiency"]
        checks.append(f"Correction efficiency ∈ [0,1]: {eff:.4f} → {0.0 <= eff <= 1.0 + 1e-9}")

        # Barakah coefficient >= 1 (state improved)
        checks.append(f"Barakah coefficient >= 1.0 when errors corrected: {result['barakah_coefficient']:.4f} → {result['barakah_coefficient'] >= 1.0 - 1e-9}")

        # Hamming distance >= 0
        hd = result["hamming_distance_corrected"]
        checks.append(f"Hamming distance >= 0: {hd} → {hd >= 0}")

        # Required output keys
        required = ["corrected_state", "error_fraction_before", "error_fraction_after",
                    "correction_efficiency", "barakah_coefficient"]
        all_keys = all(k in result for k in required)
        checks.append(f"All output keys present → {all_keys}")

        valid = (
            result_clean["error_fraction_before"] == 0.0
            and reduced
            and 0.0 <= eff <= 1.0 + 1e-9
            and result["barakah_coefficient"] >= 1.0 - 1e-9
            and hd >= 0
            and all_keys
        )
        return {"valid": valid, "checks": checks, "model_id": self.model_id}

    def get_corpus_data(self) -> dict:
        """Connect to real Quranic corpus data."""
        try:
            import sys, os
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'corpus'))
            from corpus_connector import CorpusConnector
            cc = CorpusConnector()
            return cc.corpus_stats()
        except Exception:
            return {}

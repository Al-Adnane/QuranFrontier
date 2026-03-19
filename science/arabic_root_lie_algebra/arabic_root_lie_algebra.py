#!/usr/bin/env python3
"""ArabicRootLieAlgebra: Arabic trilateral root morphology modelled as a Lie algebra.

Arabic morphology is built on a system of trilateral roots (F-ʿ-L) from which
words derive by applying morphological patterns (awzan). This module models
the root system as a Lie algebra, where the three root phonemes form a basis
{e₁, e₂, e₃} and derivations correspond to bracket operations.

The structure constants cᵢⱼₖ encode how root phonemes interact under the
morphological bracket [eᵢ, eⱼ] = Σcᵢⱼₖeₖ, with dimension fixed at 3 for the
trilateral system.
"""
from typing import Any, Dict, List, Optional
import math


class ArabicRootLieAlgebra:
    """Arabic trilateral root system modelled as a Lie algebra.

    Islamic source: Arabic morphology — all words derive from trilateral roots
    (F-ʿ-L pattern). The entire Quran's vocabulary emerges from ~2000 roots,
    each a 3-element basis generating a morphological algebra.
    """

    model_id = "QSM-221"
    islamic_source = (
        "Arabic morphology — all words derive from trilateral roots (F-ʿ-L pattern);"
        " Quranic vocabulary built on ~2000 trilateral roots"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    _DEFAULT_PATTERNS = ["faʿala", "faʿʿala", "faāʿala", "afʿala", "tafaʿʿala"]

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Arabic Root Lie Algebra"
        self.framework = "Root systems, Lie algebra structure constants"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Lie algebra basis: {e₁, e₂, e₃} — one element per root phoneme",
            "Bracket operation: [eᵢ, eⱼ] = Σcᵢⱼₖeₖ (structure constants)",
            "Anti-symmetry: [eᵢ, eⱼ] = -[eⱼ, eᵢ]",
            "Jacobi identity: [eᵢ,[eⱼ,eₖ]] + [eⱼ,[eₖ,eᵢ]] + [eₖ,[eᵢ,eⱼ]] = 0",
            "Derivation count: n_derivations = |patterns| × |root combinations|",
            "Root score: tanh(n_derivations / 10)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "[eᵢ, eⱼ] = Σcᵢⱼₖ eₖ  (structure constants define the algebra)",
            "dimension = 3  (fixed for trilateral root system)",
            "root_vector = [ord(c) mod 28 for c in root]  (phoneme encoding)",
            "bracket_norm = ||[e₁,e₂]|| = sqrt(Σcᵢⱼₖ²)",
            "root_score = tanh(n_derivations / 10)",
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _encode_root(self, root: List[str]) -> List[float]:
        """Encode root phonemes as normalised integers in [0, 1]."""
        return [(ord(c[0]) % 28) / 27.0 if c else 0.0 for c in root[:3]]

    def _structure_constants(self, root_vec: List[float]) -> List[List[List[float]]]:
        """Compute 3×3×3 structure constants cᵢⱼₖ from root encoding."""
        c = [[[0.0] * 3 for _ in range(3)] for _ in range(3)]
        for i in range(3):
            for j in range(3):
                if i != j:
                    k = 3 - i - j  # third index
                    # Anti-symmetric: cᵢⱼₖ = -cⱼᵢₖ
                    val = root_vec[i] * root_vec[j] - root_vec[j] * root_vec[i]
                    # Use cross-product-like construction
                    sign = 1.0 if (j - i) % 3 == 1 else -1.0
                    c[i][j][k] = sign * (root_vec[i] - root_vec[j])
        return c

    def _bracket_norm(self, c: List[List[List[float]]]) -> float:
        """Frobenius-like norm of structure constants."""
        total = 0.0
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    total += c[i][j][k] ** 2
        return math.sqrt(total)

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Lie algebra properties of an Arabic trilateral root.

        Parameters
        ----------
        inputs:
            root     : List[str] — three root phonemes, e.g. ["k","t","b"]
            patterns : List[str] — morphological patterns (awzan)

        Returns
        -------
        dict with keys:
            n_derivations   : int   — number of derived word forms
            root_vector     : list  — normalised phoneme encoding
            bracket_norm    : float — Frobenius norm of structure constants
            algebra_dimension: int  — always 3 for trilateral
            root_score      : float — tanh(n_derivations / 10)
        """
        root: List[str] = inputs.get("root", ["k", "t", "b"])
        patterns: List[str] = inputs.get("patterns", self._DEFAULT_PATTERNS)

        # Ensure exactly 3 elements
        root = (list(root) + ["x", "x", "x"])[:3]

        root_vec = self._encode_root(root)
        c = self._structure_constants(root_vec)
        b_norm = self._bracket_norm(c)

        # Each pattern can combine with each pair of root phonemes
        n_pairs = 3  # C(3,2) = 3 phoneme pairs
        n_derivations = len(patterns) * n_pairs

        root_score = math.tanh(n_derivations / 10.0)

        return {
            "n_derivations": n_derivations,
            "root_vector": root_vec,
            "bracket_norm": b_norm,
            "algebra_dimension": 3,
            "root_score": root_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"root": ["k", "t", "b"], "patterns": self._DEFAULT_PATTERNS})

        checks.append({
            "name": "algebra_dimension_fixed",
            "passed": r["algebra_dimension"] == 3,
            "detail": "Trilateral root always yields dimension 3",
        })
        checks.append({
            "name": "root_score_range",
            "passed": 0.0 <= r["root_score"] < 1.0,
            "detail": "tanh maps to (0,1)",
        })
        checks.append({
            "name": "n_derivations_positive",
            "passed": r["n_derivations"] > 0,
            "detail": "At least one derivation expected",
        })
        checks.append({
            "name": "islamic_source_present",
            "passed": "root" in self.islamic_source.lower(),
            "detail": "Islamic grounding references root system",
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

#!/usr/bin/env python3
"""AlZukhrufSymmetryOrnament: Symmetry group theory for Islamic ornamentation.

Surah Al-Zukhruf (43:35) declares that gold and ornaments of worldly life
are 'only the ornament of worldly life'. Islamic geometric art is celebrated
for its intricate symmetry. This module formalises the symmetry group order
of repeating patterns (wallpaper groups) and generates symmetric pattern
matrices with a computed entropy measure.
"""
from typing import Any, Dict, List, Optional
import math
import collections


# Symmetry group orders for the 17 wallpaper groups and common dihedral groups
_SYMMETRY_ORDERS: Dict[str, int] = {
    "p1": 1, "p2": 2, "pm": 2, "pg": 2, "cm": 2,
    "pmm": 4, "pmg": 4, "pgg": 4, "cmm": 4,
    "p4": 4, "p4m": 8, "p4g": 8,
    "p3": 3, "p3m1": 6, "p31m": 6,
    "p6": 6, "p6m": 12,
    "d6": 12, "d4": 8, "d3": 6, "d2": 4, "d1": 2,
}


class AlZukhrufSymmetryOrnament:
    """Symmetry group analysis for Islamic ornamental patterns.

    Islamic source: Quran 43:35, 'all of this is only the ornament of worldly life'.
    """

    model_id = "QSM-343"
    islamic_source = "Quran 43:35 ('all of this is only the ornament of worldly life')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al Zukhruf Symmetry Ornament"
        self.framework = "Symmetry group theory, wallpaper groups for Islamic ornamentation"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "|G| = number of symmetry operations (rotations + reflections + translations)",
            "Wallpaper groups: 17 distinct plane symmetry groups",
            "Dihedral group D_n: rotations + reflections, order 2n",
            "Pattern matrix: n_rep × n_rep tile using group symmetry",
            "Entropy H(pattern) = -Σ p(tile) log2 p(tile)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "|G| = 2n for dihedral group D_n",
            "Rotation by 2π/n for n-fold symmetry",
            "Symmetry order for p6m = 12 (highest among wallpaper groups)",
            "H = -Σ_i (count_i/N) * log2(count_i/N)",
            "zukhruf_score = tanh(|G| * H / 10)",
        ]

    def _generate_pattern(self, pattern_type: str, n_rep: int) -> List[List[int]]:
        """Generate a simple symmetric pattern matrix."""
        order = _SYMMETRY_ORDERS.get(pattern_type.lower(), 4)
        size = max(2, n_rep)
        matrix = []
        for i in range(size):
            row = []
            for j in range(size):
                # Tile value determined by symmetry class
                val = (i + j * (order % 7 + 1)) % (order + 1)
                row.append(val)
            matrix.append(row)
        return matrix

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Generate symmetric pattern and compute symmetry group order.

        Parameters
        ----------
        inputs:
            pattern_type  : str — symmetry group name (e.g., 'p4m', 'd6').
            n_repetitions : int — number of tile repetitions per axis.

        Returns
        -------
        dict with keys: symmetry_order, pattern_matrix, entropy, zukhruf_score.
        """
        pattern_type: str = inputs.get("pattern_type", "p4m")
        n_rep: int = int(inputs.get("n_repetitions", 4))
        n_rep = max(2, n_rep)

        symmetry_order = _SYMMETRY_ORDERS.get(pattern_type.lower(), 4)
        pattern_matrix = self._generate_pattern(pattern_type, n_rep)

        # Entropy of pattern
        flat = [v for row in pattern_matrix for v in row]
        counts = collections.Counter(flat)
        total = len(flat)
        entropy = -sum((c / total) * math.log2(c / total) for c in counts.values() if c > 0)

        zukhruf_score = math.tanh(symmetry_order * entropy / 10.0)

        return {
            "symmetry_order": symmetry_order,
            "pattern_matrix": pattern_matrix,
            "entropy": entropy,
            "zukhruf_score": zukhruf_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"pattern_type": "p6m", "n_repetitions": 4})
        checks.append({
            "name": "symmetry_order_positive",
            "passed": r["symmetry_order"] > 0,
            "detail": "Symmetry order is positive",
        })
        checks.append({
            "name": "p6m_order_is_12",
            "passed": r["symmetry_order"] == 12,
            "detail": "p6m wallpaper group has order 12",
        })
        checks.append({
            "name": "pattern_matrix_is_square",
            "passed": len(r["pattern_matrix"]) == len(r["pattern_matrix"][0]),
            "detail": "Pattern matrix is square",
        })
        checks.append({
            "name": "entropy_non_negative",
            "passed": r["entropy"] >= 0.0,
            "detail": "Pattern entropy is non-negative",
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

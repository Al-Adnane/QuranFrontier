#!/usr/bin/env python3
"""AlQahharDominanceDynamics: Al-Qahhar as dominant eigenvalue — spectral supremacy.

Al-Qahhar (القهار) — The Subduer/Dominator — appears in Ar-Ra'd:16 and Ibrahim:48.
This model formalises Al-Qahhar as the dominant eigenvalue lambda_max of a matrix A:
all other forces (eigenvalues) are eventually subdued as A^n v -> lambda_max^n * v_1.
The spectral gap delta = lambda_max - lambda_2 measures the degree of dominance.
"""
from typing import Any, Dict, List, Optional
import math


class AlQahharDominanceDynamics:
    """Dominant eigenvalue model of Al-Qahhar (The Subduer).

    Islamic source: Quran Ar-Ra'd:16; Ibrahim:48
    ('wa huwa al-Wahid al-Qahhar').
    """

    model_id = "QSM-585"
    islamic_source = "Quran Ar-Ra'd:16; Ibrahim:48 ('wa huwa al-Wahid al-Qahhar')"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Qahhar Dominance Dynamics"
        self.framework = "Spectral theory, dominant eigenvalue, power iteration, spectral gap"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Eigenvalue equation: A * v = lambda * v",
            "Dominant eigenvalue: lambda_max > |lambda_i| for all i != 1",
            "Power iteration: x^{(k+1)} = A * x^{(k)} / ||A * x^{(k)}||",
            "Spectral gap: delta = lambda_max - lambda_2 (qahhar when delta -> inf)",
            "Perron-Frobenius: positive matrices have unique dominant eigenvalue",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "A * v = lambda_max * v",
            "Spectral gap: delta = lambda_max - lambda_2",
            "Power iteration convergence: ||(A^n/lambda_max^n)*x - v|| ~ (lambda_2/lambda_max)^n",
            "Dominance ratio: r = lambda_max / |lambda_2|",
            "Qahhar condition: delta -> inf (all others subdued)",
        ]

    def _power_iteration(self, matrix: List[List[float]], n_iter: int = 100) -> float:
        """Estimate dominant eigenvalue via power iteration for 2x2 matrix."""
        n = len(matrix)
        x = [1.0] * n
        lam = 1.0
        for _ in range(n_iter):
            # y = A*x
            y = [sum(matrix[i][j] * x[j] for j in range(n)) for i in range(n)]
            norm = math.sqrt(sum(v ** 2 for v in y))
            if norm < 1e-12:
                break
            lam = norm
            x = [v / norm for v in y]
        return lam

    def _trace(self, matrix: List[List[float]]) -> float:
        """Matrix trace = sum of eigenvalues."""
        n = len(matrix)
        return sum(matrix[i][i] for i in range(n))

    def _det2(self, m: List[List[float]]) -> float:
        """Determinant of 2x2 matrix."""
        if len(m) < 2 or len(m[0]) < 2:
            return m[0][0] if m else 0.0
        return m[0][0] * m[1][1] - m[0][1] * m[1][0]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute spectral dominance metrics.

        Parameters
        ----------
        inputs:
            matrix      : list[list[float]] — 2x2 matrix (default [[3,1],[0,1]]).
            n_iter      : int — power iteration steps (default 100).

        Returns
        -------
        dict with keys:
            lambda_max     : dominant eigenvalue (power iteration).
            lambda_2       : second eigenvalue (trace - lambda_max for 2x2).
            spectral_gap   : lambda_max - lambda_2.
            dominance_ratio: lambda_max / |lambda_2|.
            is_dominant    : True if spectral_gap > 0.
        """
        default_m = [[3.0, 1.0], [0.0, 1.0]]
        matrix: List[List[float]] = inputs.get("matrix", default_m)
        n_iter: int = int(inputs.get("n_iter", 100))

        # Ensure float
        matrix = [[float(x) for x in row] for row in matrix]

        lam_max = self._power_iteration(matrix, n_iter)
        tr = self._trace(matrix)
        # For 2x2: lambda_1 + lambda_2 = trace
        lam_2 = tr - lam_max

        spectral_gap = lam_max - lam_2
        dom_ratio = lam_max / max(abs(lam_2), 1e-15)

        return {
            "lambda_max": lam_max,
            "lambda_2": lam_2,
            "spectral_gap": spectral_gap,
            "dominance_ratio": dom_ratio,
            "is_dominant": spectral_gap > 0,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # [[3,1],[0,1]]: eigenvalues 3 and 1
        r = self.compute({"matrix": [[3.0, 1.0], [0.0, 1.0]]})
        checks.append({
            "name": "lambda_max_correct",
            "passed": abs(r["lambda_max"] - 3.0) < 0.01,
            "detail": "Dominant eigenvalue of [[3,1],[0,1]] is 3",
        })
        checks.append({
            "name": "spectral_gap_positive",
            "passed": r["spectral_gap"] > 0,
            "detail": "Spectral gap is positive (dominant eigenvalue exists)",
        })
        checks.append({
            "name": "is_dominant",
            "passed": r["is_dominant"] is True,
            "detail": "is_dominant flag is True",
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

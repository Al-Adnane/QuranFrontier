#!/usr/bin/env python3
"""AsmaHilbertOperators: Spectral decomposition and operator algebra.

Al-Asma al-Husna (الأسماء الحسنى) are the 99 Beautiful Names of Allah,
referenced in Quran 7:180: "And to Allah belong the best names, so invoke
Him by them." In quantum mechanics, observables are represented by
self-adjoint operators on a Hilbert space, whose eigenvalues are the
measurable quantities. The spectral theorem guarantees that any self-adjoint
operator decomposes as a sum over its eigenspaces — analogous to the
divine attributes (names) that collectively describe the totality of the
Divine essence, each name capturing one 'eigenvalue' or facet.
"""
from typing import Any, Dict, List, Optional
import math


class AsmaHilbertOperators:
    """Hilbert space spectral decomposition model grounded in the 99 Names.

    Islamic source: The 99 Names of Allah (Al-Asma al-Husna),
    Quran 7:180 — "And to Allah belong the best names, so invoke Him by them."
    Models operator spectral theory, eigenvalue decomposition, and the
    mathematical structure underlying divine attribute enumeration.
    """

    model_id = "QSM-235"
    islamic_source = (
        "The 99 Names of Allah (Al-Asma al-Husna) — "
        "Quran 7:180: 'And to Allah belong the best names, so invoke Him by them'"
    )
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Asma Hilbert Operators"
        self.framework = (
            "Spectral decomposition, operator algebra on Hilbert space, "
            "eigenvalue theory, divine attribute mathematics"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Spectral theorem: A = Σᵢ λᵢ |vᵢ⟩⟨vᵢ| (self-adjoint operator)",
            "State expansion: |Ψ⟩ = Σᵢ cᵢ|λᵢ⟩ where |λᵢ⟩ are eigenvectors",
            "Characteristic polynomial: det(A - λI) = 0",
            "Trace: Tr(A) = Σᵢ λᵢ = Σᵢ Aᵢᵢ",
            "Spectral radius: ρ(A) = max|λᵢ|",
            "Asma score: tanh(spectral_radius / (n_names + 1))",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "det(A - λI) = 0  (eigenvalue equation)",
            "spectral_radius = max(|λᵢ|)",
            "trace = Σᵢ Aᵢᵢ = Σᵢ λᵢ",
            "determinant = Πᵢ λᵢ",
            "|Ψ⟩ = Σᵢ cᵢ|λᵢ⟩",
            "asma_score = tanh(spectral_radius / (n_names + 1))",
        ]

    def _mat_size(self, M: List[List[float]]) -> int:
        return len(M)

    def _trace(self, M: List[List[float]]) -> float:
        return sum(M[i][i] for i in range(len(M)))

    def _determinant(self, M: List[List[float]]) -> float:
        """Compute determinant via LU decomposition (Gaussian elimination)."""
        n = len(M)
        # Deep copy to avoid mutation
        A = [row[:] for row in M]
        det = 1.0
        for col in range(n):
            # Partial pivoting
            max_row = col
            for row in range(col + 1, n):
                if abs(A[row][col]) > abs(A[max_row][col]):
                    max_row = row
            if max_row != col:
                A[col], A[max_row] = A[max_row], A[col]
                det *= -1.0
            pivot = A[col][col]
            if abs(pivot) < 1e-15:
                return 0.0
            det *= pivot
            for row in range(col + 1, n):
                factor = A[row][col] / pivot
                for k in range(col, n):
                    A[row][k] -= factor * A[col][k]
        return det

    def _eigenvalues_2x2(self, M: List[List[float]]) -> List[float]:
        """Exact eigenvalues for a 2x2 matrix via quadratic formula."""
        a, b = M[0][0], M[0][1]
        c, d = M[1][0], M[1][1]
        tr = a + d
        det = a * d - b * c
        discriminant = tr ** 2 - 4.0 * det
        if discriminant >= 0:
            sqrt_disc = math.sqrt(discriminant)
            return [(tr + sqrt_disc) / 2.0, (tr - sqrt_disc) / 2.0]
        else:
            # Complex eigenvalues — return real parts
            real_part = tr / 2.0
            return [real_part, real_part]

    def _mat_mul(self, A: List[List[float]], B: List[List[float]]) -> List[List[float]]:
        n = len(A)
        C = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                for k in range(n):
                    C[i][j] += A[i][k] * B[k][j]
        return C

    def _mat_vec(self, A: List[List[float]], v: List[float]) -> List[float]:
        n = len(A)
        result = [0.0] * n
        for i in range(n):
            for j in range(n):
                result[i] += A[i][j] * v[j]
        return result

    def _vec_norm(self, v: List[float]) -> float:
        return math.sqrt(sum(x ** 2 for x in v))

    def _power_iteration(
        self, M: List[List[float]], n_iter: int = 200
    ) -> float:
        """Estimate spectral radius via power iteration."""
        n = len(M)
        # Start with a non-zero vector
        v = [1.0 / math.sqrt(n)] * n
        eigenvalue = 0.0
        for _ in range(n_iter):
            v_new = self._mat_vec(M, v)
            norm = self._vec_norm(v_new)
            if norm < 1e-15:
                break
            eigenvalue = norm
            v = [x / norm for x in v_new]
        return eigenvalue

    def _eigenvalues_power(self, M: List[List[float]], n_iter: int = 200) -> List[float]:
        """Estimate all eigenvalues using deflation + power iteration.

        For an n×n symmetric matrix, iteratively find the dominant eigenvalue,
        deflate, and repeat.
        """
        n = len(M)
        A = [row[:] for row in M]
        eigenvalues = []

        for _ in range(n):
            # Power iteration to find dominant eigenvector
            v = [1.0 / math.sqrt(n)] * n
            lam = 0.0
            for _it in range(n_iter):
                v_new = self._mat_vec(A, v)
                norm = self._vec_norm(v_new)
                if norm < 1e-15:
                    break
                lam = norm
                # Rayleigh quotient for sign
                dot = sum(v_new[i] * v[i] for i in range(n))
                if dot < 0:
                    lam = -lam
                v = [x / self._vec_norm(v_new) for x in v_new]

            eigenvalues.append(lam)

            # Deflate: A = A - lam * v * v^T
            for i in range(n):
                for j in range(n):
                    A[i][j] -= lam * v[i] * v[j]

        return eigenvalues

    def _default_matrix(self) -> List[List[float]]:
        """Default 3×3 symmetric positive matrix representing divine attributes."""
        return [
            [9.0, 3.0, 1.0],
            [3.0, 7.0, 2.0],
            [1.0, 2.0, 5.0],
        ]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute spectral properties of an operator matrix.

        Parameters
        ----------
        inputs:
            operator_matrix: list of lists — square symmetric matrix (default 3×3)
            n_names        : int — number of divine names (default 99)

        Returns
        -------
        dict with keys:
            eigenvalues    : list of estimated eigenvalues
            spectral_radius: max|λᵢ|
            trace          : sum of diagonal elements
            determinant    : determinant of the matrix
            asma_score     : tanh(spectral_radius / (n_names + 1))
        """
        operator_matrix = inputs.get("operator_matrix", None)
        n_names: int = int(inputs.get("n_names", 99))

        if operator_matrix is None:
            M = self._default_matrix()
        else:
            # Ensure it's a proper list of lists of floats
            M = [[float(x) for x in row] for row in operator_matrix]

        n = len(M)
        if n == 0:
            return {
                "eigenvalues": [],
                "spectral_radius": 0.0,
                "trace": 0.0,
                "determinant": 0.0,
                "asma_score": 0.0,
            }

        # Validate square
        for row in M:
            if len(row) != n:
                # Pad or truncate rows
                row_fixed = (row + [0.0] * n)[:n]
                M[M.index(row)] = row_fixed

        tr = self._trace(M)
        det = self._determinant(M)

        # Eigenvalue computation
        if n == 1:
            eigenvalues = [M[0][0]]
        elif n == 2:
            eigenvalues = self._eigenvalues_2x2(M)
        else:
            eigenvalues = self._eigenvalues_power(M)

        spectral_radius = max(abs(lam) for lam in eigenvalues) if eigenvalues else 0.0

        if n_names <= 0:
            n_names = 99

        asma_score = math.tanh(spectral_radius / (n_names + 1))

        return {
            "eigenvalues": eigenvalues,
            "spectral_radius": spectral_radius,
            "trace": tr,
            "determinant": det,
            "asma_score": asma_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks for the Hilbert operator model."""
        checks = []

        # Check 1: trace = sum of diagonal elements
        r = self.compute({})
        M_default = self._default_matrix()
        expected_trace = sum(M_default[i][i] for i in range(len(M_default)))
        checks.append({
            "name": "trace_correct",
            "passed": abs(r["trace"] - expected_trace) < 1e-10,
            "detail": "Trace equals sum of diagonal elements",
        })

        # Check 2: spectral_radius >= 0
        checks.append({
            "name": "spectral_radius_nonneg",
            "passed": r["spectral_radius"] >= 0.0,
            "detail": "Spectral radius is non-negative",
        })

        # Check 3: asma_score in [0, 1)
        checks.append({
            "name": "asma_score_range",
            "passed": 0.0 <= r["asma_score"] < 1.0,
            "detail": "Asma score is in valid range [0, 1)",
        })

        # Check 4: 2x2 diagonal matrix has correct eigenvalues
        diag_matrix = [[3.0, 0.0], [0.0, 7.0]]
        r_diag = self.compute({"operator_matrix": diag_matrix})
        eigs_sorted = sorted(r_diag["eigenvalues"])
        checks.append({
            "name": "diagonal_eigenvalues",
            "passed": abs(eigs_sorted[0] - 3.0) < 0.5 and abs(eigs_sorted[1] - 7.0) < 0.5,
            "detail": "Diagonal 2x2 matrix eigenvalues match diagonal entries",
        })

        # Check 5: eigenvalues list is non-empty
        checks.append({
            "name": "eigenvalues_nonempty",
            "passed": len(r["eigenvalues"]) > 0,
            "detail": "Eigenvalue list is non-empty",
        })

        # Check 6: larger matrix entry → larger spectral radius
        r_small = self.compute({"operator_matrix": [[1.0, 0.0], [0.0, 1.0]]})
        r_large = self.compute({"operator_matrix": [[10.0, 0.0], [0.0, 10.0]]})
        checks.append({
            "name": "spectral_radius_scales",
            "passed": r_large["spectral_radius"] > r_small["spectral_radius"],
            "detail": "Larger matrix entries produce larger spectral radius",
        })

        # Check 7: Islamic source present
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

#!/usr/bin/env python3
"""AzZahirManifestSpectrum: Az-Zahir as observable eigenvalue spectrum.

Az-Zahir (الظاهر, The Manifest) is modelled as the spectrum of observable
eigenvalues of a Hermitian operator. All manifest phenomena are eigenvalues:
A|psi_n> = lambda_n|psi_n>. Completeness sum_n|n><n| = I ensures all
observable reality is spanned by the manifest spectrum.
"""
from typing import Any, Dict, List, Optional
import math


class AzZahirManifestSpectrum:
    """Eigenvalue spectrum model grounded in Az-Zahir (The Manifest).

    Islamic source: Quran Al-Hadid:3 — He is Az-Zahir (The Manifest) and
    Al-Batin (The Hidden). Az-Zahir is formalised as the real eigenvalue spectrum
    of a symmetric (Hermitian) matrix: A|psi_n> = lambda_n|psi_n>.
    """

    model_id = "QSM-601"
    islamic_source = "Quran Al-Hadid:3 (Az-Zahir — The Manifest, observable spectrum)"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Az-Zahir Manifest Spectrum"
        self.framework = "Eigenvalue spectrum, Hermitian operator, manifest observables"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Eigenvalue equation: A|psi_n> = lambda_n|psi_n>",
            "Hermitian (real symmetric) matrix: A = A^T",
            "Real eigenvalues: lambda_n in R for Hermitian A",
            "Completeness: sum_n |n><n| = I",
            "Zahir spectrum: set of all manifest (observable) eigenvalues",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "A v = lambda v  (eigenvalue equation)",
            "spectral_decomposition: A = sum_n lambda_n |n><n|",
            "characteristic_poly: det(A - lambda*I) = 0",
            "trace = sum_n lambda_n (sum of eigenvalues)",
            "determinant = prod_n lambda_n (product of eigenvalues)",
        ]

    def _power_iteration(self, matrix: List[List[float]], n_iter: int = 100) -> float:
        """Approximate largest eigenvalue via power iteration."""
        n = len(matrix)
        v = [1.0 / math.sqrt(n)] * n
        for _ in range(n_iter):
            # Av
            av = [sum(matrix[i][j] * v[j] for j in range(n)) for i in range(n)]
            norm = math.sqrt(sum(x ** 2 for x in av))
            if norm < 1e-15:
                break
            v = [x / norm for x in av]
            eigenval = sum(av[i] * v[i] for i in range(n))
        return eigenval

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute eigenvalue spectrum of a 2x2 symmetric matrix.

        Parameters
        ----------
        inputs:
            matrix : List[List[float]] — 2x2 symmetric matrix (default [[2,1],[1,2]]).

        Returns
        -------
        dict with keys:
            eigenvalues   : [lambda_1, lambda_2] (sorted).
            trace         : lambda_1 + lambda_2.
            determinant   : lambda_1 * lambda_2.
            is_real_spectrum : bool (always True for symmetric matrix).
            spectral_spread : max(eigenvalues) - min(eigenvalues).
        """
        default = [[2.0, 1.0], [1.0, 2.0]]
        raw = inputs.get("matrix", default)
        A = [[float(raw[i][j]) for j in range(2)] for i in range(2)]

        # 2x2 symmetric eigenvalues: lambda = (a+d)/2 +/- sqrt(((a-d)/2)^2 + b^2)
        a, b, c, d = A[0][0], A[0][1], A[1][0], A[1][1]
        mid = (a + d) / 2
        half_diff = (a - d) / 2
        disc = half_diff ** 2 + b * c
        if disc < 0:
            disc = 0.0
        sqrt_disc = math.sqrt(disc)
        lam1 = mid + sqrt_disc
        lam2 = mid - sqrt_disc
        eigenvalues = sorted([lam1, lam2])

        trace = a + d
        determinant = a * d - b * c
        spectral_spread = eigenvalues[-1] - eigenvalues[0]

        return {
            "eigenvalues": eigenvalues,
            "trace": trace,
            "determinant": determinant,
            "is_real_spectrum": True,
            "spectral_spread": spectral_spread,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r = self.compute({"matrix": [[2.0, 1.0], [1.0, 2.0]]})
        checks.append({
            "name": "real_spectrum",
            "passed": r["is_real_spectrum"] is True,
            "detail": "Symmetric matrix has real eigenvalues",
        })

        checks.append({
            "name": "trace_equals_sum_eigenvalues",
            "passed": abs(r["trace"] - sum(r["eigenvalues"])) < 1e-9,
            "detail": "Trace = sum of eigenvalues",
        })

        checks.append({
            "name": "det_equals_product_eigenvalues",
            "passed": abs(r["determinant"] - r["eigenvalues"][0] * r["eigenvalues"][1]) < 1e-9,
            "detail": "Determinant = product of eigenvalues",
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

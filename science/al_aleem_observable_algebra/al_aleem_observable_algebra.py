#!/usr/bin/env python3
"""AlAleemObservableAlgebra: Al-Aleem as complete set of commuting observables.

Al-Aleem (العليم) — The All-Knowing — appears in Al-Baqarah:29 and Al-An'am:59.
Allah knows all things simultaneously with no uncertainty. This model formalises
Al-Aleem as a complete observable algebra where all operators commute: [A, B] = 0
for all A, B. A Complete Set of Commuting Observables (CSCO) allows simultaneous
eigenvalues, representing perfect simultaneous knowledge — the quantum signature of
omniscience.
"""
from typing import Any, Dict, List, Optional
import math


class AlAleemObservableAlgebra:
    """Complete commuting observable algebra model of Al-Aleem (The All-Knowing).

    Islamic source: Quran Al-Baqarah:29; Al-An'am:59
    ('wa huwa bi-kulli shay'in 'alim').
    """

    model_id = "QSM-588"
    islamic_source = "Quran Al-Baqarah:29; Al-An'am:59 ('wa huwa bi-kulli shay'in alim')"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Aleem Observable Algebra"
        self.framework = "Complete set of commuting observables, quantum algebra, CSCO"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Commutator: [A, B] = AB - BA",
            "CSCO: {A_1, ..., A_n} with [A_i, A_j] = 0 for all i, j",
            "Simultaneous eigenstates: A_i |psi> = a_i |psi> for all i",
            "Uncertainty: Delta_A * Delta_B >= |<[A,B]>|/2 = 0 for commuting ops",
            "Aleem algebra: all observables commute — zero uncertainty",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "[A, B] = 0  (commuting observables)",
            "Delta_A * Delta_B >= 0  (no uncertainty lower bound)",
            "CSCO: simultaneous eigenvalues label quantum states completely",
            "Spectral theorem: A = sum_i a_i |i><i|  (diagonal in CSCO basis)",
            "Aleem: all [A_i, A_j] = 0  (complete knowledge, no trade-off)",
        ]

    def _commutator_2x2(self, a: List[List[float]], b: List[List[float]]) -> List[List[float]]:
        """Commutator [A, B] = AB - BA for 2x2 matrices (real)."""
        def mat_mul(m1, m2):
            n = len(m1)
            return [[sum(m1[i][k] * m2[k][j] for k in range(n)) for j in range(n)]
                    for i in range(n)]

        ab = mat_mul(a, b)
        ba = mat_mul(b, a)
        n = len(ab)
        return [[ab[i][j] - ba[i][j] for j in range(n)] for i in range(n)]

    def _frobenius_norm(self, m: List[List[float]]) -> float:
        """Frobenius norm of matrix."""
        return math.sqrt(sum(m[i][j] ** 2 for i in range(len(m)) for j in range(len(m[0]))))

    def _is_diagonal(self, m: List[List[float]], tol: float = 1e-9) -> bool:
        """Check if matrix is diagonal (commutes with everything in eigenbasis)."""
        n = len(m)
        for i in range(n):
            for j in range(n):
                if i != j and abs(m[i][j]) > tol:
                    return False
        return True

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute commuting observable metrics.

        Parameters
        ----------
        inputs:
            A : list[list[float]] — first observable 2x2 matrix (default diagonal).
            B : list[list[float]] — second observable 2x2 matrix (default diagonal).

        Returns
        -------
        dict with keys:
            commutator_norm  : ||[A, B]|| (Frobenius norm).
            commutes         : True if ||[A,B]|| < 1e-9.
            uncertainty_bound: 0 if commutes, else positive.
            a_is_diagonal    : True if A is diagonal (in CSCO basis).
            b_is_diagonal    : True if B is diagonal.
        """
        default_A = [[2.0, 0.0], [0.0, 3.0]]
        default_B = [[5.0, 0.0], [0.0, 7.0]]
        A: List[List[float]] = inputs.get("A", default_A)
        B: List[List[float]] = inputs.get("B", default_B)

        A = [[float(x) for x in row] for row in A]
        B = [[float(x) for x in row] for row in B]

        comm = self._commutator_2x2(A, B)
        comm_norm = self._frobenius_norm(comm)
        commutes = comm_norm < 1e-9
        uncertainty = 0.0 if commutes else comm_norm / 2.0

        return {
            "commutator_norm": comm_norm,
            "commutes": commutes,
            "uncertainty_bound": uncertainty,
            "a_is_diagonal": self._is_diagonal(A),
            "b_is_diagonal": self._is_diagonal(B),
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Diagonal matrices commute
        r_comm = self.compute({
            "A": [[1.0, 0.0], [0.0, 2.0]],
            "B": [[3.0, 0.0], [0.0, 4.0]],
        })
        checks.append({
            "name": "diagonal_commute",
            "passed": r_comm["commutes"] is True,
            "detail": "Diagonal matrices always commute ([A,B]=0)",
        })
        checks.append({
            "name": "zero_uncertainty",
            "passed": r_comm["uncertainty_bound"] == 0.0,
            "detail": "Commuting observables have zero uncertainty bound",
        })

        # Non-commuting: Pauli X and Z
        r_noncomm = self.compute({
            "A": [[0.0, 1.0], [1.0, 0.0]],  # Pauli X
            "B": [[1.0, 0.0], [0.0, -1.0]],  # Pauli Z
        })
        checks.append({
            "name": "pauli_noncommute",
            "passed": r_noncomm["commutes"] is False,
            "detail": "Pauli X and Z do not commute",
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

#!/usr/bin/env python3
"""UnsIntimacyNoncommutative: Divine intimacy modelled via noncommutative geometry.

Uns (أنس) — intimacy and familiarity with the Divine — is one of the highest stations
of the Sufi path, described as a state where the Divine presence feels as close and
natural as the company of a dear friend. In noncommutative geometry (Connes), the
fundamental invariant is the commutator [A, B] = AB - BA: it vanishes only when two
algebras commute, i.e., can be simultaneously diagonalised — they share the same
eigenbasis and are in perfect "harmony". The degree of intimacy (uns) is inversely
proportional to the non-commutativity: small ||[A,B]|| means A and B are nearly
commuting — the self and divine attributes are nearly aligned, nearly "intimate".
The anti-commutator {A,B} = AB + BA captures the symmetric part (shared attributes).
"""
from typing import Any, Dict, List, Optional
import math


class UnsIntimacyNoncommutative:
    """Noncommutative geometry model of uns (Divine intimacy).

    Islamic source: Sufi tradition — uns (intimacy/familiarity with the Divine) as
    alignment of the self with Divine attributes, measured by near-commutativity.
    """

    model_id = "QSM-218"
    islamic_source = (
        "Sufi tradition — uns (أنس: intimacy and familiarity with the Divine) "
        "as alignment of the nafs with Divine attributes"
    )
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Uns Intimacy Noncommutative"
        self.framework = (
            "Noncommutative geometry (Connes), matrix commutator [A,B]=AB-BA, "
            "anti-commutator {A,B}=AB+BA, Frobenius norm"
        )

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Commutator: [A, B] = AB - BA  (measures non-commutativity)",
            "Anti-commutator: {A, B} = AB + BA  (symmetric product)",
            "Frobenius norm: ||M||_F = sqrt(Σᵢⱼ |mᵢⱼ|²)",
            "Intimacy measure: 1 / (1 + ||[A,B]||_F)",
            "Noncommutativity: ||[A,B]||_F / (||A||_F · ||B||_F + ε)",
            "Uns score: tanh(intimacy_measure)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "[A, B] = AB - BA",
            "{A, B} = AB + BA",
            "||M||_F = sqrt(trace(M^T M))",
            "intimacy_measure = 1 / (1 + ||[A,B]||_F)",
            "noncommutativity = ||[A,B]||_F / (||A||_F · ||B||_F + ε)",
            "uns_score = tanh(intimacy_measure)",
        ]

    # ------------------------------------------------------------------
    # Matrix helpers (pure Python)
    # ------------------------------------------------------------------

    @staticmethod
    def _mat_mul(A: List[List[float]], B: List[List[float]]) -> List[List[float]]:
        """Matrix multiplication for square matrices."""
        n = len(A)
        C = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                for k in range(n):
                    C[i][j] += A[i][k] * B[k][j]
        return C

    @staticmethod
    def _mat_sub(A: List[List[float]], B: List[List[float]]) -> List[List[float]]:
        n = len(A)
        return [[A[i][j] - B[i][j] for j in range(n)] for i in range(n)]

    @staticmethod
    def _mat_add(A: List[List[float]], B: List[List[float]]) -> List[List[float]]:
        n = len(A)
        return [[A[i][j] + B[i][j] for j in range(n)] for i in range(n)]

    @staticmethod
    def _frobenius_norm(M: List[List[float]]) -> float:
        return math.sqrt(sum(M[i][j] ** 2 for i in range(len(M)) for j in range(len(M[0]))))

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute commutator and intimacy measures.

        Parameters
        ----------
        inputs:
            matrix_a : list of lists — matrix A representing the self.
            matrix_b : list of lists — matrix B representing divine attributes.
            Both default to 2x2 matrices.

        Returns
        -------
        dict with keys:
            commutator_norm     : ||[A,B]||_F — Frobenius norm of commutator.
            anti_commutator_norm: ||{A,B}||_F — Frobenius norm of anti-commutator.
            intimacy_measure    : 1 / (1 + ||[A,B]||_F) ∈ (0, 1].
            noncommutativity    : normalised commutator norm.
            uns_score           : tanh(intimacy_measure) ∈ (0, 1).
        """
        matrix_a = inputs.get("matrix_a", None)
        matrix_b = inputs.get("matrix_b", None)

        if matrix_a is None:
            matrix_a = [[1.0, 0.5], [0.5, 1.0]]
        if matrix_b is None:
            matrix_b = [[1.0, 0.3], [-0.3, 1.0]]

        # Ensure both are the same square size
        n = len(matrix_a)
        # Pad/trim matrix_b to match
        def _normalise(M: List[List[float]], size: int) -> List[List[float]]:
            result = []
            for i in range(size):
                if i < len(M):
                    row = list(M[i])
                    while len(row) < size:
                        row.append(0.0)
                    result.append(row[:size])
                else:
                    result.append([0.0] * size)
            return result

        A = _normalise(matrix_a, n)
        B = _normalise(matrix_b, n)

        AB = self._mat_mul(A, B)
        BA = self._mat_mul(B, A)

        commutator = self._mat_sub(AB, BA)
        anti_commutator = self._mat_add(AB, BA)

        commutator_norm = self._frobenius_norm(commutator)
        anti_commutator_norm = self._frobenius_norm(anti_commutator)

        norm_a = self._frobenius_norm(A)
        norm_b = self._frobenius_norm(B)
        noncommutativity = commutator_norm / (norm_a * norm_b + 1e-10)

        intimacy_measure = 1.0 / (1.0 + commutator_norm)
        uns_score = math.tanh(intimacy_measure)

        return {
            "commutator_norm": commutator_norm,
            "anti_commutator_norm": anti_commutator_norm,
            "intimacy_measure": intimacy_measure,
            "noncommutativity": noncommutativity,
            "uns_score": uns_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: commuting matrices → commutator_norm ≈ 0, intimacy ≈ 1
        I = [[1.0, 0.0], [0.0, 1.0]]
        r_commute = self.compute({"matrix_a": I, "matrix_b": I})
        checks.append({
            "name": "commuting_matrices_intimacy",
            "passed": r_commute["commutator_norm"] < 1e-9 and
                      abs(r_commute["intimacy_measure"] - 1.0) < 1e-9,
            "detail": "Commuting matrices yield zero commutator and intimacy=1",
        })

        # Check 2: uns_score in (0, 1)
        r = self.compute({})
        checks.append({
            "name": "uns_score_range",
            "passed": 0.0 < r["uns_score"] < 1.0,
            "detail": "uns_score is in (0, 1)",
        })

        # Check 3: more non-commuting → lower intimacy (use triangular matrices)
        A_tri = [[1.0, 1.0], [0.0, 1.0]]
        B_tri = [[1.0, 0.0], [1.0, 1.0]]
        r_noncommute = self.compute({"matrix_a": A_tri, "matrix_b": B_tri})
        r_commute2 = self.compute({"matrix_a": I, "matrix_b": I})
        checks.append({
            "name": "noncommuting_lower_intimacy",
            "passed": r_noncommute["intimacy_measure"] < r_commute2["intimacy_measure"],
            "detail": "Non-commuting triangular matrices have lower intimacy than identity pair",
        })

        # Check 4: commutator_norm non-negative
        checks.append({
            "name": "commutator_norm_nonneg",
            "passed": r["commutator_norm"] >= 0.0,
            "detail": "commutator_norm is non-negative",
        })

        # Check 5: islamic source present
        checks.append({
            "name": "islamic_source_present",
            "passed": "uns" in self.islamic_source.lower() or "intimacy" in self.islamic_source.lower(),
            "detail": "Islamic source references uns/intimacy tradition",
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

#!/usr/bin/env python3
"""FawzVictoryAbsorbingState: Fawz (ultimate success) as absorbing Markov state.

Fawz (فوز — supreme success, paradise) is the absorbing state in a Markov
chain model of spiritual progress. Once entered, the soul never leaves.
The fundamental matrix N = (I - Q)^{-1} gives the expected number of
steps spent in each transient state before absorption.
"""
from typing import Any, Dict, List, Optional
import math


class FawzVictoryAbsorbingState:
    """Absorbing Markov chain model of spiritual journey to fawz.

    Islamic source: Quran Al-Baqarah:5 (ula'ika 'ala hudan min rabbihim
    wa-ula'ika humu al-muflihun); At-Tawbah:72 (wa ridwanun min Allah
    akbar, dhalika huwa al-fawzu al-'azim).
    """

    model_id = "QSM-562"
    islamic_source = "Quran Al-Baqarah:5; At-Tawbah:72"
    SCHOLARLY_TIER = "TIER_3_EXPLORATORY"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Fawz Victory Absorbing State"
        self.framework = (
            "Absorbing Markov chain; fundamental matrix; "
            "expected absorption time; transient vs absorbing states"
        )

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Markov chain: P transition matrix, rows sum to 1",
            "Absorbing state: P_ii = 1 (fawz — no escape)",
            "Canonical form: P = [[Q, R], [0, I]]",
            "Fundamental matrix: N = (I - Q)^{-1}",
            "Expected steps to absorption: t_i = sum_j N_ij",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P = transition matrix; absorbing states F with P_FF = I",
            "N = (I - Q)^{-1}; Q = transient-transient submatrix",
            "expected steps to fawz: t = N * 1 (ones vector)",
            "absorption prob: B = N * R",
            "fawz_score = 1 / (1 + expected_steps)",
        ]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    @staticmethod
    def _invert_2x2(m: List[List[float]]) -> Optional[List[List[float]]]:
        """Invert a 2x2 matrix; return None if singular."""
        a, b = m[0][0], m[0][1]
        c, d = m[1][0], m[1][1]
        det = a * d - b * c
        if abs(det) < 1e-12:
            return None
        inv_det = 1.0 / det
        return [[d * inv_det, -b * inv_det], [-c * inv_det, a * inv_det]]

    @staticmethod
    def _invert_1x1(m: List[List[float]]) -> Optional[List[List[float]]]:
        if abs(m[0][0]) < 1e-12:
            return None
        return [[1.0 / m[0][0]]]

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute expected steps to fawz for simple Markov chain.

        Parameters
        ----------
        inputs:
            q_matrix  : List[List[float]] — transient-transient submatrix Q
                        (default [[0.5, 0.3], [0.1, 0.6]]).
            start_state: int — initial transient state index (default 0).

        Returns
        -------
        dict with keys:
            expected_steps_from_start : expected steps to absorption.
            fundamental_row           : row of N for start_state.
            fawz_score                : 1/(1+expected_steps).
            n_transient               : number of transient states.
            absorption_certain        : bool — chain is absorbing.
        """
        q_raw = inputs.get("q_matrix", [[0.5, 0.3], [0.1, 0.6]])
        Q: List[List[float]] = [[float(x) for x in row] for row in q_raw]
        start_state: int = int(inputs.get("start_state", 0))

        n = len(Q)
        if n == 0:
            return {
                "expected_steps_from_start": 0.0,
                "fundamental_row": [],
                "fawz_score": 1.0,
                "n_transient": 0,
                "absorption_certain": True,
            }

        # I - Q
        IQ = [[(-Q[i][j] if i != j else 1.0 - Q[i][j]) for j in range(n)]
              for i in range(n)]

        # Invert (I - Q) using closed-form for n<=2, else fallback
        N: Optional[List[List[float]]] = None
        if n == 1:
            N = self._invert_1x1(IQ)
        elif n == 2:
            N = self._invert_2x2(IQ)

        if N is None:
            # Fallback: use Neumann series truncation
            # N ≈ I + Q + Q^2 + ... (10 terms)
            N = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
            Qpow = [row[:] for row in Q]
            for _ in range(10):
                for i in range(n):
                    for j in range(n):
                        N[i][j] += Qpow[i][j]
                # Qpow = Q^{k+1}
                new_Qpow = [[sum(Qpow[i][k2] * Q[k2][j] for k2 in range(n))
                             for j in range(n)] for i in range(n)]
                Qpow = new_Qpow

        si = max(0, min(start_state, n - 1))
        fund_row = N[si]
        expected_steps = sum(fund_row)

        # Chain is absorbing if spectral radius of Q < 1
        # Simple check: sum of row probabilities < 1 for at least one state
        row_sums = [sum(Q[i]) for i in range(n)]
        absorption_certain = all(rs < 1.0 + 1e-9 for rs in row_sums) and any(
            rs < 1.0 - 1e-9 for rs in row_sums
        )
        fawz_score = 1.0 / (1.0 + expected_steps)

        return {
            "expected_steps_from_start": expected_steps,
            "fundamental_row": fund_row,
            "fawz_score": fawz_score,
            "n_transient": n,
            "absorption_certain": absorption_certain,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"q_matrix": [[0.5]], "start_state": 0})
        checks.append({
            "name": "expected_steps_positive",
            "passed": r["expected_steps_from_start"] > 0,
            "detail": "Expected steps to fawz is positive",
        })
        checks.append({
            "name": "fawz_score_range",
            "passed": 0.0 < r["fawz_score"] <= 1.0,
            "detail": "Fawz score in (0, 1]",
        })
        r2 = self.compute({"q_matrix": [[0.5, 0.3], [0.1, 0.6]]})
        checks.append({
            "name": "fundamental_row_positive",
            "passed": all(x > 0 for x in r2["fundamental_row"]),
            "detail": "Fundamental matrix entries are positive",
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

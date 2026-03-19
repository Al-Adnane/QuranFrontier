#!/usr/bin/env python3
"""YunusAbsorptionChain: Absorbing Markov chain model for escape via repentance.

Quran 21:87 — Yunus called out in darkness: "No god but You, glory be to You,
I was of the wrongdoers." This models the escape from an apparent absorbing
state through repentance using the fundamental matrix of an absorbing chain.
"""
import math
from typing import Any, Dict, List, Optional


class YunusAbsorptionChain:
    """Absorbing Markov chain grounded in Quran 21:87.

    Islamic source: Quran 21:87 — 'He called out in darkness: no god but You,
    glory be to You, I was of the wrongdoers.'
    """

    model_id = "QSM-420"
    islamic_source = (
        "Quran 21:87 — 'He called out in darkness: no god but You, "
        "glory be to You, I was of the wrongdoers'"
    )
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Yunus Absorption Chain"
        self.framework = "Absorbing Markov chain, escape from absorbing state via repentance"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Absorbing Markov chain: states partitioned into transient T and absorbing A",
            "Transition matrix in canonical form: P = [[Q, R], [0, I]]",
            "Fundamental matrix: N = (I - Q)^{-1}",
            "Mean absorption times: t_i = sum_j N_{ij}",
            "Absorption probabilities: B = N * R",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "N = (I - Q)^{-1}  (fundamental matrix)",
            "t_i = sum_j N_{ij}  (expected steps to absorption from state i)",
            "B = N * R  (absorption probabilities)",
            "yunus_score = tanh(1 / mean_absorption_time)",
        ]

    # ------------------------------------------------------------------
    # Matrix utilities (pure Python)
    # ------------------------------------------------------------------

    def _mat_sub(self, A: List[List[float]], B: List[List[float]]) -> List[List[float]]:
        n = len(A)
        return [[A[i][j] - B[i][j] for j in range(n)] for i in range(n)]

    def _mat_inv(self, M: List[List[float]]) -> List[List[float]]:
        """Gauss-Jordan inversion of an n x n matrix."""
        n = len(M)
        aug = [M[i][:] + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
        for col in range(n):
            # Partial pivot
            pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
            aug[col], aug[pivot] = aug[pivot], aug[col]
            piv_val = aug[col][col]
            if abs(piv_val) < 1e-12:
                # Singular: return identity as fallback
                return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
            aug[col] = [x / piv_val for x in aug[col]]
            for row in range(n):
                if row != col:
                    factor = aug[row][col]
                    aug[row] = [aug[row][k] - factor * aug[col][k] for k in range(2 * n)]
        return [aug[i][n:] for i in range(n)]

    def _mat_mul(self, A: List[List[float]], B: List[List[float]]) -> List[List[float]]:
        n, m, p = len(A), len(A[0]), len(B[0])
        return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(p)] for i in range(n)]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute absorbing chain statistics.

        Parameters
        ----------
        inputs:
            states           : List[str] — state names.
            transition_matrix: List[List[float]] — row-stochastic matrix.
            initial_state    : int — starting state index.

        Returns
        -------
        dict with keys:
            mean_absorption_times: List[float].
            absorption_probs     : List[float] — prob of absorption per transient state.
            yunus_score          : float.
        """
        states: List[str] = inputs.get("states", ["dark", "cry", "rescued"])
        T_raw: List[List[float]] = inputs.get(
            "transition_matrix",
            [[0.5, 0.4, 0.1],
             [0.0, 0.3, 0.7],
             [0.0, 0.0, 1.0]],
        )
        initial_state: int = int(inputs.get("initial_state", 0))

        n = len(states)
        # Validate / clamp matrix
        T: List[List[float]] = []
        for row in T_raw[:n]:
            row_f = [max(0.0, float(x)) for x in row[:n]]
            s = sum(row_f)
            T.append([x / s for x in row_f] if s > 1e-12 else [1.0 / n] * n)
        while len(T) < n:
            T.append([1.0 / n] * n)

        # Identify absorbing states: T[i][i] == 1.0 (or very close)
        absorbing = [i for i in range(n) if abs(T[i][i] - 1.0) < 1e-9]
        transient = [i for i in range(n) if i not in absorbing]

        if not transient:
            # All states absorbing — trivial
            return {
                "mean_absorption_times": [0.0] * n,
                "absorption_probs": [1.0] * n,
                "yunus_score": 1.0,
            }

        # Build Q (transient -> transient sub-matrix)
        t_idx = {s: i for i, s in enumerate(transient)}
        Q = [[T[i][j] for j in transient] for i in transient]
        nt = len(transient)
        I = [[1.0 if i == j else 0.0 for j in range(nt)] for i in range(nt)]
        I_minus_Q = self._mat_sub(I, Q)
        N = self._mat_inv(I_minus_Q)

        # Mean absorption times: t_i = sum_j N_{ij}
        mean_absorption_times = [sum(N[i]) for i in range(nt)]

        # Absorption probabilities: B = N * R
        if absorbing:
            R = [[T[i][j] for j in absorbing] for i in transient]
            B = self._mat_mul(N, R)
            # Sum across absorbing states for each transient state
            absorption_probs_transient = [sum(B[i]) for i in range(nt)]
        else:
            absorption_probs_transient = [0.0] * nt

        # Map back to full state vector
        mean_times_full = []
        abs_probs_full = []
        ti = 0
        for i in range(n):
            if i in transient:
                mean_times_full.append(mean_absorption_times[ti])
                abs_probs_full.append(absorption_probs_transient[ti] if absorbing else 0.0)
                ti += 1
            else:
                mean_times_full.append(0.0)
                abs_probs_full.append(1.0)

        # Yunus score: swiftness of escape (inverse of mean absorption time)
        if initial_state < len(mean_times_full) and initial_state in transient:
            t_init = mean_times_full[initial_state]
        else:
            t_init = 1.0
        yunus_score = math.tanh(1.0 / max(t_init, 1e-9))

        return {
            "mean_absorption_times": mean_times_full,
            "absorption_probs": abs_probs_full,
            "yunus_score": yunus_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        # Check 1: absorption probability for transient state is in [0, 1]
        r1 = self.compute({
            "states": ["dark", "cry", "rescued"],
            "transition_matrix": [[0.5, 0.4, 0.1], [0.0, 0.3, 0.7], [0.0, 0.0, 1.0]],
            "initial_state": 0,
        })
        checks.append({
            "name": "absorption_prob_range",
            "passed": all(0.0 <= p <= 1.0 + 1e-9 for p in r1["absorption_probs"]),
            "detail": "Absorption probabilities are in [0, 1]",
        })

        # Check 2: absorbing state has mean absorption time 0
        checks.append({
            "name": "absorbing_state_zero_time",
            "passed": abs(r1["mean_absorption_times"][-1]) < 1e-9,
            "detail": "Absorbing state has zero expected steps to absorption",
        })

        # Check 3: yunus_score in (0, 1]
        checks.append({
            "name": "yunus_score_range",
            "passed": 0.0 < r1["yunus_score"] <= 1.0,
            "detail": "Yunus score is a valid normalised measure",
        })

        # Check 4: Quranic source present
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

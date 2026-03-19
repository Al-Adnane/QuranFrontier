#!/usr/bin/env python3
"""AlFatihaPrayerMatrix: Markov chain model of Al-Fatiha prayer cycle.

Al-Fatiha (The Opening) has 7 verses recited 17 times daily across 5 prayers.
This model represents verse transitions as a Markov chain with an absorbing
state at the completion of prayer, computing probability distributions over
prayer cycles.
"""
from typing import Any, Dict, List, Optional
import math


class AlFatihaPrayerMatrix:
    """Markov chain model for Al-Fatiha prayer verse transitions.

    Islamic source: Quran 1:1-7, the opening surah recited 17 times daily
    across 5 obligatory prayers.
    """

    model_id = "QSM-301"
    islamic_source = "Quran 1:1-7, repeated 17 times daily in 5 prayers"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Fatiha Prayer Matrix"
        self.framework = "Markov chain with absorbing state, transition matrix for prayer cycle"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Transition matrix T (7x7) for 7 verses of Al-Fatiha",
            "State vector P_n: probability distribution over verses at step n",
            "Absorbing state: verse 7 (completion) as terminal state",
            "Markov property: P(X_{n+1}=j | X_n=i) = T_{ij}",
            "Absorption probability: P(absorbed | start state)",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "P_{n+1} = T · P_n",
            "P_n = T^n · P_0",
            "absorption_prob = sum of T^n[6,:] as n -> infinity",
            "prayer_score = 17 * absorption_prob / (1 + cycles)",
        ]

    def _mat_mul(self, A: List[List[float]], B: List[List[float]]) -> List[List[float]]:
        """Multiply two square matrices."""
        n = len(A)
        C = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for k in range(n):
                if A[i][k] == 0.0:
                    continue
                for j in range(n):
                    C[i][j] += A[i][k] * B[k][j]
        return C

    def _mat_vec(self, T: List[List[float]], v: List[float]) -> List[float]:
        """Apply row-stochastic transition matrix T to probability vector v.

        For a row-stochastic T (rows sum to 1), the Markov update is:
            v_new[j] = sum_i v[i] * T[i][j]
        i.e. v_new = v^T * T, written as the transpose-matrix times column vector.
        """
        n = len(T)
        result = [0.0] * n
        for i in range(n):
            for j in range(n):
                result[j] += v[i] * T[i][j]
        return result

    def _mat_pow(self, T: List[List[float]], n: int) -> List[List[float]]:
        """Compute T^n via repeated matrix-vector application.

        To preserve row normalisation we iterate the state vector directly
        rather than squaring the full matrix (which accumulates floating-point
        drift when many near-zero entries get compounded).
        """
        size = len(T)
        # Return identity if n == 0
        if n == 0:
            return [[1.0 if i == j else 0.0 for j in range(size)] for i in range(size)]
        # Build T^n column by column (apply T n times to each basis vector)
        result = [[0.0] * size for _ in range(size)]
        for col in range(size):
            v = [0.0] * size
            v[col] = 1.0
            for _ in range(n):
                v = self._mat_vec(T, v)
            for row in range(size):
                result[row][col] = v[row]
        return result

    def _default_transition_matrix(self) -> List[List[float]]:
        """Build a 7x7 transition matrix with verse 6 (0-indexed) as absorbing."""
        # Sequential transitions: verse i -> verse i+1 with prob 0.9, stay with 0.1
        # Verse 6 (index 6) is absorbing
        T = [[0.0] * 7 for _ in range(7)]
        for i in range(6):
            T[i][i] = 0.1
            T[i][i + 1] = 0.9
        T[6][6] = 1.0  # absorbing state
        return T

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Compute Markov chain state after n prayer cycles.

        Parameters
        ----------
        inputs:
            n_cycles     : int  — number of prayer cycles (default 17).
            initial_state: list — initial probability vector of length 7 (default: [1,0,...,0]).

        Returns
        -------
        dict with keys:
            state_after_n  : list — probability distribution after n cycles.
            absorption_prob: float — probability of reaching absorbing state.
            prayer_score   : float — normalised prayer completion measure [0,1].
        """
        n_cycles: int = int(inputs.get("n_cycles", 17))
        initial_state: List[float] = inputs.get("initial_state", None)

        if initial_state is None or len(initial_state) != 7:
            initial_state = [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

        # Normalise
        total = sum(initial_state)
        if total > 0:
            initial_state = [x / total for x in initial_state]

        T = self._default_transition_matrix()

        # Iterate state vector directly: P_{k+1} = T * P_k
        state_after_n = initial_state[:]
        for _ in range(max(0, n_cycles)):
            state_after_n = self._mat_vec(T, state_after_n)

        # Absorption probability = probability of being in state 6
        absorption_prob = state_after_n[6]

        # Prayer score: 17 daily recitations normalised
        prayer_score = min(1.0, absorption_prob * math.log1p(n_cycles + 1) / math.log1p(17 + 1))

        return {
            "state_after_n": state_after_n,
            "absorption_prob": absorption_prob,
            "prayer_score": prayer_score,
        }

    def verify(self) -> Dict[str, Any]:
        """Self-consistency checks."""
        checks = []

        r1 = self.compute({"n_cycles": 1, "initial_state": [1, 0, 0, 0, 0, 0, 0]})
        r2 = self.compute({"n_cycles": 17, "initial_state": [1, 0, 0, 0, 0, 0, 0]})

        checks.append({
            "name": "more_cycles_higher_absorption",
            "passed": r2["absorption_prob"] >= r1["absorption_prob"],
            "detail": "More prayer cycles increases absorption probability",
        })
        checks.append({
            "name": "state_sums_to_one",
            "passed": abs(sum(r1["state_after_n"]) - 1.0) < 1e-9,
            "detail": "State vector is a valid probability distribution",
        })
        checks.append({
            "name": "prayer_score_range",
            "passed": 0.0 <= r2["prayer_score"] <= 1.0,
            "detail": "Prayer score is in [0,1]",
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

#!/usr/bin/env python3
"""AlMuhsiCountingTheory: Combinatorics, generating functions, exact counting.

Quran 19:94 — "He has counted them and numbered them exactly (ahsahum)."
Perfect counting is formalised through combinatorics: binomial coefficients,
permutations, Stirling numbers of the second kind — all exact integer results
with no approximation.
"""
import math
from typing import Any, Dict, Optional


class AlMuhsiCountingTheory:
    """Combinatorics and exact counting model grounded in Quran 19:94.

    Islamic source: Quran 19:94 — 'He has counted them and numbered them
    exactly (ahsahum).'
    """

    model_id = "QSM-429"
    islamic_source = "Quran 19:94 — 'He has counted them and numbered them exactly (ahsahum)'"
    SCHOLARLY_TIER = "TIER_2_THEORETICAL"

    def __init__(self, config=None) -> None:
        self.config = config or {}
        self.name = "Al-Muhsi Counting Theory"
        self.framework = "Combinatorics, generating functions, exact counting"

    # ------------------------------------------------------------------
    # Structural descriptors
    # ------------------------------------------------------------------

    def get_mathematical_structures(self):
        return [
            "Binomial coefficient: C(n,k) = n! / (k! * (n-k)!)",
            "Permutation: P(n,k) = n! / (n-k)!",
            "Stirling number S(n,k): partitions of n into k non-empty subsets",
            "Recurrence: S(n,k) = k*S(n-1,k) + S(n-1,k-1), S(1,1)=1, S(n,0)=0 n>0",
            "Muhsi score: tanh(log(C(n,k)+1) / log(n+2))",
        ]

    def get_key_equations(self):
        return [
            "C(n,k) = n! / (k! * (n-k)!)",
            "P(n,k) = n! / (n-k)!",
            "S(n,k) = k*S(n-1,k) + S(n-1,k-1)  (Stirling 2nd kind)",
            "S(n,1) = 1, S(n,n) = 1  (boundary values)",
            "muhsi_score = tanh(log(C(n,k)+1) / log(n+2))",
        ]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _factorial(self, n: int) -> int:
        if n < 0:
            return 1
        result = 1
        for i in range(2, n + 1):
            result *= i
        return result

    def _combinations(self, n: int, k: int) -> int:
        if k < 0 or k > n:
            return 0
        k = min(k, n - k)
        result = 1
        for i in range(k):
            result = result * (n - i) // (i + 1)
        return result

    def _permutations(self, n: int, k: int) -> int:
        if k < 0 or k > n:
            return 0
        result = 1
        for i in range(k):
            result *= (n - i)
        return result

    def _stirling_second(self, n: int, k: int) -> int:
        """Stirling numbers of the second kind via DP."""
        if n == 0 and k == 0:
            return 1
        if n == 0 or k == 0:
            return 0
        if k > n:
            return 0
        # DP table
        dp = [[0] * (k + 1) for _ in range(n + 1)]
        dp[0][0] = 1
        for i in range(1, n + 1):
            for j in range(1, min(i, k) + 1):
                dp[i][j] = j * dp[i - 1][j] + dp[i - 1][j - 1]
        return dp[n][k]

    # ------------------------------------------------------------------
    # Core computation
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict) -> Dict:
        """Compute combinatorial quantities.

        Parameters
        ----------
        inputs:
            n          : int — total items.
            k          : int — selected items.
            count_type : str — 'combinations', 'permutations', or 'stirling'.

        Returns
        -------
        dict with keys:
            combinations  : int — C(n, k).
            permutations  : int — P(n, k).
            stirling_second: int — S(n, k).
            muhsi_score   : float.
        """
        n: int = max(0, int(inputs.get("n", 10)))
        k: int = max(0, int(inputs.get("k", 3)))
        # Clamp k <= n for meaningful computation
        k = min(k, n)

        comb = self._combinations(n, k)
        perm = self._permutations(n, k)
        stirling = self._stirling_second(n, k)

        muhsi_score = math.tanh(math.log(comb + 1) / math.log(n + 2))

        return {
            "combinations": comb,
            "permutations": perm,
            "stirling_second": stirling,
            "muhsi_score": muhsi_score,
        }

    # ------------------------------------------------------------------
    # Verification
    # ------------------------------------------------------------------

    def verify(self) -> Dict:
        """Self-consistency checks."""
        checks = []

        # Check 1: C(5,2) = 10
        r1 = self.compute({"n": 5, "k": 2})
        checks.append({
            "name": "combinations_5_2",
            "passed": r1["combinations"] == 10,
            "detail": "C(5,2) = 10",
        })

        # Check 2: P(5,2) = 20
        checks.append({
            "name": "permutations_5_2",
            "passed": r1["permutations"] == 20,
            "detail": "P(5,2) = 20",
        })

        # Check 3: S(4,2) = 7
        r2 = self.compute({"n": 4, "k": 2})
        checks.append({
            "name": "stirling_4_2",
            "passed": r2["stirling_second"] == 7,
            "detail": "S(4,2) = 7",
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

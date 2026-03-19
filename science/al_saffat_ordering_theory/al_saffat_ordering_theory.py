#!/usr/bin/env python3
"""AlSaffatOrderingTheory: Sorting algorithms and inversion counting.

Quran 37:1: "Wal-saffati saffa" — "By those ranged in rows." This is
interpreted as the angels arranged in perfect ordered ranks before their Lord.
Order theory and sorting algorithms formalise the transition from disorder to
perfect order. This module implements merge sort with comparison counting and
counts inversions (disorder measure) in a sequence.
"""
from typing import Any, Dict, List, Optional


class AlSaffatOrderingTheory:
    """Sorting and order theory — inversions, comparisons, disorder measure.

    Islamic source: Quran 37:1 — 'By those ranged in rows' (angels in ordered ranks).
    """

    model_id = "QSM-337"
    islamic_source = "Quran 37:1 — 'By those ranged in rows' — angels in ordered ranks"
    SCHOLARLY_TIER = "TIER_1_APPLIED"

    def __init__(self, config: Optional[Dict] = None) -> None:
        self.config = config or {}
        self.name = "Al-Saffat Ordering Theory"
        self.framework = "Sorting algorithms, order theory, total ordering"

    def get_mathematical_structures(self) -> List[str]:
        return [
            "Inversions: I = #{(i,j) : i<j but a[i]>a[j]}",
            "Maximum inversions: I_max = n(n-1)/2",
            "Normalised inversion distance: d = I / I_max",
            "Merge sort: T(n) = 2T(n/2) + O(n), T(n) = O(n log n)",
            "Kendall tau distance: equivalent to inversion count",
        ]

    def get_key_equations(self) -> List[str]:
        return [
            "I = #{(i,j): i<j but a[i]>a[j]}, I_max = n(n-1)/2",
            "d = I / I_max  [normalised Kendall tau distance]",
            "T_mergesort = O(n log n)",
        ]

    # ------------------------------------------------------------------
    # Internal algorithms
    # ------------------------------------------------------------------

    def _merge_sort_count(self, arr: List) -> tuple:
        """Merge sort counting both comparisons and inversions."""
        if len(arr) <= 1:
            return arr[:], 0, 0

        mid = len(arr) // 2
        left, left_cmp, left_inv = self._merge_sort_count(arr[:mid])
        right, right_cmp, right_inv = self._merge_sort_count(arr[mid:])

        merged = []
        comparisons = 0
        inversions = 0
        i = j = 0

        while i < len(left) and j < len(right):
            comparisons += 1
            if left[i] <= right[j]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                inversions += len(left) - i  # all remaining left elements form inversions
                j += 1

        merged.extend(left[i:])
        merged.extend(right[j:])

        total_cmp = comparisons + left_cmp + right_cmp
        total_inv = inversions + left_inv + right_inv
        return merged, total_cmp, total_inv

    def _bubble_sort_count(self, arr: List) -> tuple:
        """Bubble sort counting comparisons and inversions."""
        a = arr[:]
        n = len(a)
        comparisons = 0
        inversions = 0
        for i in range(n):
            for j in range(n - i - 1):
                comparisons += 1
                if a[j] > a[j + 1]:
                    a[j], a[j + 1] = a[j + 1], a[j]
                    inversions += 1
        return a, comparisons, inversions

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def compute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Sort a sequence and measure order-related quantities.

        Parameters
        ----------
        inputs:
            sequence  : list — items to sort (default [5,2,8,1,9,3,7,4,6]).
            algorithm : str — 'merge' or 'bubble' (default 'merge').

        Returns
        -------
        dict: sorted, n_comparisons, n_inversions, inversion_distance, saffat_score.
        """
        sequence = list(inputs.get("sequence", [5, 2, 8, 1, 9, 3, 7, 4, 6]))
        algorithm = str(inputs.get("algorithm", "merge")).lower()

        if not sequence:
            sequence = [1]

        if algorithm == "bubble":
            sorted_arr, n_cmp, n_inv = self._bubble_sort_count(sequence)
        else:
            sorted_arr, n_cmp, n_inv = self._merge_sort_count(sequence)

        n = len(sequence)
        max_inv = n * (n - 1) / 2
        inversion_distance = n_inv / (max_inv + 1e-9)

        # Saffat score: orderliness (1 = perfectly sorted)
        saffat_score = 1.0 - inversion_distance

        return {
            "sorted": sorted_arr,
            "n_comparisons": n_cmp,
            "n_inversions": n_inv,
            "inversion_distance": inversion_distance,
            "saffat_score": saffat_score,
        }

    def verify(self) -> Dict[str, Any]:
        checks = []

        r = self.compute({"sequence": [3, 1, 2], "algorithm": "merge"})
        checks.append({
            "name": "sorted_correct",
            "passed": r["sorted"] == [1, 2, 3],
            "detail": "Sorted output is correct",
        })
        checks.append({
            "name": "inversions_correct",
            "passed": r["n_inversions"] == 2,  # (3,1) and (3,2)
            "detail": "Inversion count is correct for [3,1,2]",
        })
        checks.append({
            "name": "inversion_distance_range",
            "passed": 0.0 <= r["inversion_distance"] <= 1.0,
            "detail": "Inversion distance in [0,1]",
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

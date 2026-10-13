
"""Finite machine-checkable certificates (not open-problem solutions)."""

from __future__ import annotations

from typing import Any, Dict, List, Tuple


def certificate_collatz_range(n_max: int = 5000) -> Dict[str, Any]:
    def reaches(n: int) -> bool:
        seen = set()
        steps = 0
        while n != 1 and steps < 1_000_000:
            if n in seen:
                return False
            seen.add(n)
            n = n // 2 if n % 2 == 0 else 3 * n + 1
            steps += 1
        return n == 1
    bad = [n for n in range(1, n_max + 1) if not reaches(n)]
    return {
        "certificate": "collatz_finite_range",
        "n_max": n_max,
        "all_reach_one": len(bad) == 0,
        "failures": bad[:20],
        "status": "MACHINE_CHECKED_FINITE" if not bad else "REFUTED_IN_RANGE",
        "disclaimer": "Finite range only — does not prove Collatz for all n.",
    }


def certificate_r3_table(max_n: int = 12) -> Dict[str, Any]:
    """Recompute small r3 and compare to locked gold table."""
    def has_3ap(s: Tuple[int, ...]) -> bool:
        aset = set(s)
        n = len(s)
        for i in range(n):
            for j in range(i + 1, n):
                a, b = s[i], s[j]
                for c in (2 * b - a, 2 * a - b):
                    if c in aset and c not in (a, b):
                        return True
        return False

    def r3(N: int) -> int:
        best = 0
        nums = list(range(1, N + 1))
        def dfs(i, cur):
            nonlocal best
            if len(cur) + (N - i) <= best:
                return
            if i == N:
                best = max(best, len(cur))
                return
            dfs(i + 1, cur)
            cur.append(nums[i])
            if not has_3ap(tuple(cur)):
                dfs(i + 1, cur)
            cur.pop()
        dfs(0, [])
        return best

    gold = {1:1,2:2,3:2,4:3,5:4,6:4,7:4,8:4,9:5,10:5,11:6,12:6}
    computed = {n: r3(n) for n in range(1, max_n + 1)}
    ok = all(computed[n] == gold[n] for n in computed)
    return {
        "certificate": "r3_small_gold",
        "computed": computed,
        "gold": {n: gold[n] for n in computed},
        "matches_gold": ok,
        "status": "MACHINE_CHECKED_FINITE" if ok else "FAILED",
    }

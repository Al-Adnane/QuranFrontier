"""Additive-combinatorics instrument: r3 verification + Behrend sphere construction."""
from __future__ import annotations
from itertools import product
from typing import Any, Dict, List


def r3_bruteforce(n: int) -> int:
    """Largest 3-AP-free subset of [1..n]. Verifies mathlab/r3_small.json for n<=16."""
    best = 0
    for mask in range(1 << n):
        if mask.bit_count() <= best:
            continue
        ok = True
        for a in range(n):
            if not (mask >> a) & 1:
                continue
            for d in range(1, (n - 1 - a) // 2 + 1):
                if (mask >> (a + d)) & 1 and (mask >> (a + 2 * d)) & 1:
                    ok = False; break
            if not ok:
                break
        if ok:
            best = mask.bit_count()
    return best


def verify_r3_table(table: Dict[int, int]) -> Dict[str, Any]:
    bad = {n: (r3_bruteforce(n), k) for n, k in table.items() if r3_bruteforce(n) != k}
    return {"verified": not bad, "mismatches": bad, "status": "PROVED" if not bad else "FAILED"}


def behrend_set(N: int, d: int = 8) -> Dict[str, Any]:
    """Classic sphere construction: x in [0,d)^d, ||x||^2 = k, value = sum x_i (2d)^i."""
    b, target = 2 * d, None
    by_k: Dict[int, List[int]] = {}
    for x in product(range(d), repeat=d):
        k = sum(c * c for c in x)
        v = sum(c * b ** i for i, c in enumerate(x))
        if 1 <= v <= N:
            by_k.setdefault(k, []).append(v)
    if not by_k:
        return {"status": "EMPTY"}
    target = max(by_k, key=lambda k: len(by_k[k]))
    A = sorted(by_k[target])
    S = set(A)                                   # 3-AP-free by strict convexity of the sphere
    assert all(a >= c or (a + c) % 2 or (a + c) // 2 not in S for a in A for c in A)
    return {"N": N, "d": d, "k": target, "size": len(A),
            "density": round(len(A) / N, 6),
            "status": "INSTRUMENT_VERIFIED_3AP_FREE"}

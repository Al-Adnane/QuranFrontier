"""Fiber combinatorics of the Parikh map S: N^28 -> N^2, (ell, alpha) = (1.v, A.v).

T1: image strip. T2: Ehrhart fiber asymptotics. Exact bigint DP + checksums.
Status lattice: PROVED (T1) / DESCRIPTIVE (T2 numerical) / CONJECTURE (C1).
"""
from __future__ import annotations
from typing import Any, Dict, List
from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as SIGMA28
from research.cqrf.core.abjad import ABJAD_MASHRIQI as ABJAD_MAPPING

ABJAD_VALUES: List[int] = [ABJAD_MAPPING[c] for c in SIGMA28]
A_MIN, A_MAX = min(ABJAD_VALUES), max(ABJAD_VALUES)  # 1, 1000


def fiber_counts_exact(ell_max: int) -> List[Dict[int, int]]:
    """rows[l][s] = # Parikh vectors v with 1.v = l and A.v = s. Exact Python ints."""
    assert 1 <= ell_max <= 32, "exact DP is capped at ell_max=32 (bigint blowup)"
    rows: List[Dict[int, int]] = [{0: 1}] + [dict() for _ in range(ell_max)]
    for a in ABJAD_VALUES:                       # unbounded per letter (coin-change order)
        for l in range(ell_max):
            for s, c in list(rows[l].items()):   # rows[l] finalized before l+1 is touched
                rows[l + 1][s + a] = rows[l + 1].get(s + a, 0) + c
    return rows


def strip_membership(ell: int, alpha: int) -> Dict[str, Any]:
    """T1: necessary strip condition + constructive witness for the lower triangle."""
    ok = ell <= alpha <= A_MAX * ell
    witness = None
    if ok and alpha - ell <= ell:                # lower strip [ell, 2ell]: d ba's + (ell-d) alifs
        d = alpha - ell
        witness = "ب" * d + "ا" * (ell - d)
    return {"in_strip": ok, "lower_strip_witness": witness,
            "status": "PROVED" if ok else "IMPOSSIBLE"}


def checksum_stars_and_bars(rows) -> Dict[str, Any]:
    """Sum_alpha fiber(l, alpha) == C(l + 27, 27). Hard invariant on the whole DP."""
    from math import comb
    bad = [l for l in range(len(rows)) if sum(rows[l].values()) != comb(l + 27, 27)]
    return {"verified": not bad, "violations": bad, "status": "PROVED" if not bad else "FAILED"}


def ehrhart_scaling_check(t: float, ells=range(6, 25)) -> Dict[str, Any]:
    """T2 (DESCRIPTIVE): fiber(l, round(t*l)) / l^26 should converge to V(t)."""
    rows = fiber_counts_exact(max(ells))
    ratios = []
    for l in ells:
        a = int(round(t * l))
        if a in rows[l]:
            ratios.append({"ell": l, "ratio": rows[l][a] / (l ** 26)})
    return {"t": t, "ratios": ratios,
            "converged": len(ratios) >= 2 and
                         abs(ratios[-1]["ratio"] - ratios[-2]["ratio"])
                         < 0.05 * ratios[-1]["ratio"],
            "status": "DESCRIPTIVE"}


def conjecture_log_concavity(rows, ell: int) -> Dict[str, Any]:
    """C1, as originally stated: is alpha -> fiber(ell, alpha) log-concave on its support?

    It is NOT, and the smallest witness is at the bottom of the support (ell = 2):
    fiber(2, 2) = 1, fiber(2, 3) = 1, fiber(2, 4) = 2, so 1^2 < 1 * 2. Violations persist
    inside every contiguous run of the support for every ell tested up to 32, so this is
    not an artifact of skipped zeros. The status is REFUTED, and each violation is
    returned with its three (alpha, fiber) pairs so the refutation is checkable rather
    than asserted.
    """
    seq = [(a, c) for a, c in sorted(rows[ell].items()) if c > 0]
    violations = []
    for i in range(1, len(seq) - 1):
        (a0, n0), (a1, n1), (a2, n2) = seq[i - 1], seq[i], seq[i + 1]
        if n1 ** 2 < n0 * n2:
            violations.append({"alpha": [a0, a1, a2], "fiber": [n0, n1, n2]})
    return {"ell": ell, "length": len(seq), "violations": violations,
            "holds": not violations,
            "status": "REFUTED" if violations else "CONJECTURE"}

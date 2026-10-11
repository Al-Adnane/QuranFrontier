
"""Density-matrix style operators on discrete sequences / graphs.

Descriptive linear-algebra proxies. Not a claim about quantum gravity or revelation.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Any, Dict, Hashable, List, Sequence, Tuple


def transition_density(seq: Sequence[Hashable]) -> Dict[str, Any]:
    if len(seq) < 2:
        return {"available": False}
    letters = sorted(set(seq))
    idx = {c: i for i, c in enumerate(letters)}
    n = len(letters)
    M = [[0.0] * n for _ in range(n)]
    for a, b in zip(seq, seq[1:]):
        M[idx[a]][idx[b]] += 1.0
    for i in range(n):
        s = sum(M[i]) or 1.0
        M[i] = [x / s for x in M[i]]
    # rho proxy from M M^T
    MM = [[sum(M[i][k] * M[j][k] for k in range(n)) for j in range(n)] for i in range(n)]
    tr = sum(MM[i][i] for i in range(n)) or 1.0
    rho = [[MM[i][j] / tr for j in range(n)] for i in range(n)]
    tr_rho2 = sum(rho[i][j] ** 2 for i in range(n) for j in range(n))
    pairs = Counter(zip(seq, seq[1:]))
    tot = sum(pairs.values()) or 1
    H = -sum((c / tot) * math.log2(c / tot) for c in pairs.values() if c)
    return {
        "available": True,
        "n_states": n,
        "S_bits": round(H, 6),
        "tr_rho2": round(tr_rho2, 8),
        "purity_proxy": round(tr_rho2, 8),
        "disclaimer": "Discrete transition operator stats — not experimental quantum measurement.",
    }


def spectral_gap_proxy(seq: Sequence[Hashable]) -> Dict[str, Any]:
    """Crude spectral gap proxy from transition matrix eigenvalues (numpy-free power method on small n)."""
    td = transition_density(seq)
    if not td.get("available"):
        return td
    letters = sorted(set(seq))
    idx = {c: i for i, c in enumerate(letters)}
    n = len(letters)
    M = [[0.0] * n for _ in range(n)]
    for a, b in zip(seq, seq[1:]):
        M[idx[a]][idx[b]] += 1.0
    for i in range(n):
        s = sum(M[i]) or 1.0
        M[i] = [x / s for x in M[i]]
    # power iteration for dominant; then deflate-ish residual norm as gap proxy
    v = [1.0 / n] * n
    for _ in range(40):
        w = [sum(M[i][j] * v[j] for j in range(n)) for i in range(n)]
        norm = math.sqrt(sum(x * x for x in w)) or 1.0
        v = [x / norm for x in w]
    # Rayleigh
    Mv = [sum(M[i][j] * v[j] for j in range(n)) for i in range(n)]
    lam1 = sum(v[i] * Mv[i] for i in range(n))
    # residual
    res = math.sqrt(sum((Mv[i] - lam1 * v[i]) ** 2 for i in range(n)))
    return {
        "lambda1_proxy": round(lam1, 6),
        "residual_proxy": round(res, 6),
        "gap_note": "Residual after power iteration — not exact eigengap",
        "disclaimer": "Numerical proxy only.",
    }

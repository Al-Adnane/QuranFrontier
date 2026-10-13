"""T3: exact spectral theory of the boundary-respecting bigram operator (scipy)."""
from __future__ import annotations
from typing import Any, Dict, List, Sequence
import numpy as np
from scipy.linalg import eig
from research.cqrf.core.normalizer import ARABIC_ALPHABET_28 as SIGMA28, normalize_sigma28

IDX = {c: i for i, c in enumerate(SIGMA28)}
N = 28


def _counts(verses: Sequence[str]) -> np.ndarray:
    C = np.zeros((N, N))
    for text in verses:
        nu = normalize_sigma28(text)
        for a, b in zip(nu, nu[1:]):             # resets at verse boundary by construction
            C[IDX[a], IDX[b]] += 1.0
    return C


def corpus_spectral(verses: Sequence[str]) -> Dict[str, Any]:
    C = _counts(verses)
    T = C / np.where(C.sum(1, keepdims=True) == 0, 1, C.sum(1, keepdims=True))
    lam, vl, vr = eig(T, left=True, right=True)
    k = int(np.argmin(np.abs(lam - 1.0)))
    pi = np.real(vl[:, k]); pi = np.abs(pi) / np.abs(pi).sum()
    H = lambda p: float(-(p[p > 0] * np.log2(p[p > 0])).sum())
    h = float(sum(pi[i] * H(T[i]) for i in range(N) if pi[i] > 0))
    others = np.abs(np.delete(lam, k))
    gap = float(1 - others.max())
    kemeny = float(np.real(np.sum(1.0 / (1.0 - np.delete(lam, k)))).sum())
    return {"entropy_rate_bits": round(h, 6), "log2_28": round(np.log2(N), 6),
            "spectral_gap": round(gap, 6), "relaxation_time": round(1 / gap, 4) if gap > 0 else float("inf"),
            "kemeny_constant": round(kemeny, 4), "status": "PROVED_CLASSICAL"}


def verse_divergences(verses: Sequence[str]) -> List[Dict[str, Any]]:
    """Mean KL divergence of each verse's bigram rows from the pooled corpus rows."""
    Tc = _counts(verses); pc = (Tc + 1).sum(1, keepdims=True)
    P = (Tc + 1) / pc                                       # +1 smoothing
    out = []
    for i, v in enumerate(verses):
        Cv = _counts([v]); pv = (Cv + 1).sum(1, keepdims=True)
        Q = (Cv + 1) / pv
        rows = np.where(Cv.sum(1) > 0)[0]
        kl = float(sum(Q[r] @ np.log2(Q[r] / P[r]) for r in rows)) / len(rows)
        out.append({"index": i, "kl_bits": round(kl, 6)})
    return out

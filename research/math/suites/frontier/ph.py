"""VR persistent H0/H1 via full boundary-matrix reduction over GF(2)."""
from __future__ import annotations
from itertools import combinations
from typing import Any, Callable, Dict, List, Sequence, Tuple


def vr_persistence(dist: Callable[[int, int], float], n: int) -> Dict[str, Any]:
    simplices: List[Tuple[float, int, frozenset]] = [(0.0, 0, frozenset([i])) for i in range(n)]
    for i, j in combinations(range(n), 2):
        simplices.append((dist(i, j), 1, frozenset((i, j))))
    for tri in combinations(range(n), 3):
        w = max(dist(i, j) for i, j in combinations(tri, 2))
        simplices.append((w, 2, frozenset(tri)))
    simplices.sort(key=lambda s: (s[0], s[1]))
    rank_of = {s: r for r, (f, d, s) in enumerate(simplices)}
    faces = lambda s: [frozenset(s - {x}) for x in s if len(s) > 1]
    pivot_col: Dict[int, frozenset] = {}
    paired_birth = set()
    h0, h1 = [], []

    def reduce(col):
        while col:
            low = max(col)
            if low not in pivot_col:
                return col, low
            col = col ^ pivot_col[low]
        return col, None

    for fil, dim, simp in simplices:
        col = {rank_of[f] for f in faces(simp) if f in rank_of}
        col, low = reduce(col)
        if low is None:
            continue                                    # creator
        pivot_col[low] = col
        bfil, bdim, bsimp = simplices[low]
        paired_birth.add(bsimp)
        if bdim == 0:
            h0.append({"birth": bfil, "death": fil})
        elif bdim == 1:
            h1.append({"birth": bfil, "death": fil})
    essentials0 = [(s[0], float("inf")) for s in simplices
                   if s[1] == 0 and s[2] not in paired_birth]
    return {"H0": h0 + [{"birth": b, "death": d} for b, d in essentials0],
            "H1": h1, "status": "PROVED_ALGORITHM"}


def bigram_jaccard_dist(u: str, v: str) -> float:
    from research.cqrf.core.normalizer import normalize_sigma28
    from collections import Counter
    nu, nv = normalize_sigma28(u), normalize_sigma28(v)
    bu = Counter(nu[i:i + 2] for i in range(max(0, len(nu) - 1)))
    bv = Counter(nv[i:i + 2] for i in range(max(0, len(nv) - 1)))
    su, sv = set(bu), set(bv)
    return 1.0 - len(su & sv) / len(su | sv) if su and sv else 1.0

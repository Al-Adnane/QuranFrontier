
"""Minimal TDA-style tools without heavy dependencies.

- Connected components (Betti_0) for a distance threshold on point sets
- 1D persistence pairs for a real-valued filter on a graph path / sorted values

Not a full Ripser replacement. Descriptive geometry only.
"""

from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple
import math


def _dist(a: Sequence[float], b: Sequence[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def vietoris_rips_betti0(points: Sequence[Sequence[float]], radius: float) -> Dict[str, Any]:
    """Union-find components when edge if dist <= radius."""
    n = len(points)
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i: int, j: int) -> None:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[rj] = ri

    edges = 0
    for i in range(n):
        for j in range(i + 1, n):
            if _dist(points[i], points[j]) <= radius:
                union(i, j)
                edges += 1
    comps = len({find(i) for i in range(n)}) if n else 0
    return {
        "betti0": comps,
        "n_points": n,
        "radius": radius,
        "n_edges": edges,
        "status": "DESCRIPTIVE_TDA_LITE",
        "disclaimer": "Single-scale Betti0 only — not full persistent homology of a moduli space.",
    }


def persistence_pairs_1d(values: Sequence[float]) -> Dict[str, Any]:
    """
    0-dimensional persistence on a sorted filtration of scalar values (sublevel sets on R).
    Birth/death of components when scanning sorted unique thresholds.
    """
    if not values:
        return {"pairs": [], "betti0_at_end": 0}
    # For points on a line, sublevel components merge predictably
    indexed = sorted((float(v), i) for i, v in enumerate(values))
    parent = {}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    pairs = []
    active = 0
    for v, i in indexed:
        parent[i] = i
        active += 1
        # merge with neighbors present
        for j in (i - 1, i + 1):
            if j in parent:
                ri, rj = find(i), find(j)
                if ri != rj:
                    # death of younger
                    parent[rj] = ri
                    active -= 1
                    pairs.append({"merge_value": v, "components_after": active})
    return {
        "n": len(values),
        "merge_events": pairs[:50],
        "components_final": active,
        "status": "1D_SUBLEVEL_PROXY",
        "disclaimer": "Toy 1D persistence proxy — not algebraic topology of elliptic curves.",
    }

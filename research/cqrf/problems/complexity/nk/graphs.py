"""Graphs of controlled treewidth (Task 1 of the NK treewidth plan).

A graph is ``(n, edges)``: vertices are ``0 .. n-1`` and ``edges`` is a
frozenset of pairs ``(u, v)`` with ``u < v``. All randomness comes from an
explicit seed through ``random.Random``.
"""

from __future__ import annotations

import itertools
import random

Graph = tuple[int, frozenset[tuple[int, int]]]

EXACT_MAX_N = 16


def _edge(u: int, v: int) -> tuple[int, int]:
    if u == v:
        raise ValueError(f"self-loop at vertex {u}")
    return (u, v) if u < v else (v, u)


def _adjacency(g: Graph) -> list[set[int]]:
    n, edges = g
    adj: list[set[int]] = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    return adj


def partial_ktree(n: int, k: int, keep: float, seed: int) -> Graph:
    """A k-tree on ``n`` vertices with each non-clique edge kept with
    probability ``keep``.

    The k-tree starts from the (k+1)-clique on ``0 .. k``; every later vertex
    is joined to a uniformly chosen existing k-clique. Edges of the starting
    clique are always kept, so with ``keep == 1.0`` the result is a k-tree
    (treewidth exactly k) and otherwise a partial k-tree (treewidth <= k).
    """
    if k < 1 or n < k + 1:
        raise ValueError(f"need k >= 1 and n >= k + 1, got n={n}, k={k}")
    if not 0.0 <= keep <= 1.0:
        raise ValueError(f"keep must lie in [0, 1], got {keep}")
    rng = random.Random(seed)
    base = range(k + 1)
    clique_edges = {_edge(u, v) for u, v in itertools.combinations(base, 2)}
    cliques: list[tuple[int, ...]] = list(itertools.combinations(base, k))
    attach_edges: set[tuple[int, int]] = set()
    for v in range(k + 1, n):
        c = cliques[rng.randrange(len(cliques))]
        for u in c:
            attach_edges.add(_edge(u, v))
        for i in range(k):
            cliques.append(tuple(sorted(c[:i] + c[i + 1:] + (v,))))
    kept = {e for e in sorted(attach_edges) if rng.random() < keep}
    return n, frozenset(clique_edges | kept)


def grid(rows: int, cols: int) -> Graph:
    """The rows x cols grid; vertex ``r * cols + c``. Treewidth min(rows, cols)."""
    if rows < 1 or cols < 1:
        raise ValueError(f"grid needs rows, cols >= 1, got {rows}x{cols}")
    edges: set[tuple[int, int]] = set()
    for r in range(rows):
        for c in range(cols):
            v = r * cols + c
            if c + 1 < cols:
                edges.add(_edge(v, v + 1))
            if r + 1 < rows:
                edges.add(_edge(v, v + cols))
    return rows * cols, frozenset(edges)


def series_parallel(n: int, seed: int) -> Graph:
    """A random simple series-parallel graph on ``n`` vertices (treewidth <= 2).

    Starts from the single edge (0, 1). Each new vertex either subdivides a
    random existing edge (series step) or is joined to both endpoints of a
    random existing edge (parallel step, a 2-tree step). Both steps keep the
    treewidth at most 2.
    """
    if n < 2:
        raise ValueError(f"series_parallel needs n >= 2, got {n}")
    rng = random.Random(seed)
    edges: set[tuple[int, int]] = {(0, 1)}
    for v in range(2, n):
        u, w = sorted(edges)[rng.randrange(len(edges))]
        if rng.random() < 0.5:
            edges.discard((u, w))
        edges.add(_edge(u, v))
        edges.add(_edge(w, v))
    return n, frozenset(edges)


def random_graph(n: int, degree: int, seed: int) -> Graph:
    """A uniform random simple graph with ``min(n * degree // 2, C(n, 2))``
    edges, so the average degree is about ``degree``."""
    if n < 0 or degree < 0:
        raise ValueError(f"need n, degree >= 0, got n={n}, degree={degree}")
    rng = random.Random(seed)
    pairs = list(itertools.combinations(range(n), 2))
    m = min(n * degree // 2, len(pairs))
    return n, frozenset(rng.sample(pairs, m))


def treewidth_exact(g: Graph) -> int:
    """Exact treewidth by the O(2^n) subset dynamic program.

    TW(S) = min over v in S of max(TW(S - {v}), |Q(S - {v}, v)|), where
    Q(S, v) is the set of vertices outside S and other than v that are
    reachable from v by a path whose inner vertices all lie in S.
    TW(empty) = -1, and the treewidth is TW(V), floored at 0 for n = 0.
    Raises ``ValueError`` for n > 16.
    """
    n, _ = g
    if n > EXACT_MAX_N:
        raise ValueError(f"treewidth_exact supports n <= {EXACT_MAX_N}, got {n}")
    if n == 0:
        return 0
    adj = [0] * n
    for u, nbrs in enumerate(_adjacency(g)):
        for w in nbrs:
            adj[u] |= 1 << w

    def q_size(s: int, v: int) -> int:
        # Component of v in G[s | {v}], then its neighbours outside s | {v}.
        inside = s | (1 << v)
        comp = 1 << v
        frontier = comp
        nbhd = 0
        while frontier:
            low = frontier & -frontier
            frontier ^= low
            nb = adj[low.bit_length() - 1]
            nbhd |= nb
            new = nb & s & ~comp
            comp |= new
            frontier |= new
        return bin(nbhd & ~inside).count("1")

    full = (1 << n) - 1
    tw = [0] * (full + 1)
    tw[0] = -1
    for s in range(1, full + 1):
        best = n
        rest = s
        while rest:
            low = rest & -rest
            rest ^= low
            v = low.bit_length() - 1
            prev = s ^ low
            val = max(tw[prev], q_size(prev, v))
            if val < best:
                best = val
        tw[s] = best
    return max(tw[full], 0)


def elimination_order(g: Graph) -> list[int]:
    """A min-fill elimination order (ties broken by smallest vertex id)."""
    n, _ = g
    adj = _adjacency(g)
    remaining = set(range(n))
    order: list[int] = []
    while remaining:
        best_v = -1
        best_fill = -1
        for v in sorted(remaining):
            nbrs = sorted(adj[v])
            fill = sum(
                1
                for a, b in itertools.combinations(nbrs, 2)
                if b not in adj[a]
            )
            if best_v < 0 or fill < best_fill:
                best_v, best_fill = v, fill
        _eliminate(adj, best_v)
        remaining.discard(best_v)
        order.append(best_v)
    return order


def _eliminate(adj: list[set[int]], v: int) -> int:
    nbrs = list(adj[v])
    for a, b in itertools.combinations(nbrs, 2):
        adj[a].add(b)
        adj[b].add(a)
    for a in nbrs:
        adj[a].discard(v)
    adj[v] = set()
    return len(nbrs)


def width_of_order(g: Graph, order: list[int]) -> int:
    """Width of the elimination order: the largest number of neighbours a
    vertex has when it is eliminated (0 for a graph with no vertices)."""
    n, _ = g
    if sorted(order) != list(range(n)):
        raise ValueError("order must be a permutation of the vertices")
    adj = _adjacency(g)
    width = 0
    for v in order:
        width = max(width, _eliminate(adj, v))
    return width

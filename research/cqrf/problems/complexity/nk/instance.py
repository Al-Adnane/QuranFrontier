"""NK threshold instances and the exact solver (Task 2 of the NK treewidth plan).

An instance has ``n`` binary variables and ``n`` local functions. Local
function ``i`` depends on ``scopes[i]`` (variable ``i`` first, then its graph
neighbours in increasing order) and is given by ``tables[i]``, a tuple of
``2 ** len(scopes[i])`` entries in {0, 1}. Indexing rule: the bit for
``scopes[i][j]`` is bit ``j`` of the table index. The value of an assignment
is the sum of the local functions. All randomness comes from an explicit seed.
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass

from .graphs import Graph, elimination_order

BRUTE_MAX_N = 20


@dataclass(frozen=True)
class NKInstance:
    n: int
    scopes: tuple[tuple[int, ...], ...]
    tables: tuple[tuple[int, ...], ...]


def from_graph(g: Graph, density: float, seed: int) -> NKInstance:
    """The instance on graph ``g``: the scope of ``i`` is ``i`` followed by its
    neighbours in increasing order; each table entry is 1 with probability
    ``density``."""
    if not 0.0 <= density <= 1.0:
        raise ValueError(f"density must lie in [0, 1], got {density}")
    n, edges = g
    nbrs: list[set[int]] = [set() for _ in range(n)]
    for u, v in edges:
        nbrs[u].add(v)
        nbrs[v].add(u)
    rng = random.Random(seed)
    scopes: list[tuple[int, ...]] = []
    tables: list[tuple[int, ...]] = []
    for i in range(n):
        scope = (i, *sorted(nbrs[i]))
        scopes.append(scope)
        tables.append(
            tuple(1 if rng.random() < density else 0 for _ in range(2 ** len(scope)))
        )
    return NKInstance(n=n, scopes=tuple(scopes), tables=tuple(tables))


def _index(scope: tuple[int, ...], x: tuple[int, ...]) -> int:
    idx = 0
    for j, var in enumerate(scope):
        if x[var]:
            idx |= 1 << j
    return idx


def value(inst: NKInstance, x: tuple[int, ...]) -> int:
    """Sum of the local functions at the assignment ``x`` (length ``n``)."""
    if len(x) != inst.n:
        raise ValueError(f"assignment has length {len(x)}, expected {inst.n}")
    return sum(t[_index(s, x)] for s, t in zip(inst.scopes, inst.tables))


def brute_max(inst: NKInstance) -> int:
    """Maximum value over all 2^n assignments (n <= 20)."""
    if inst.n > BRUTE_MAX_N:
        raise ValueError(f"brute_max supports n <= {BRUTE_MAX_N}, got {inst.n}")
    return max(value(inst, x) for x in itertools.product((0, 1), repeat=inst.n))


def _primal_graph(inst: NKInstance) -> Graph:
    edges = {
        (min(u, v), max(u, v))
        for scope in inst.scopes
        for u, v in itertools.combinations(scope, 2)
        if u != v
    }
    return inst.n, frozenset(edges)


def dp_max(inst: NKInstance, order: list[int] | None = None) -> int:
    """Exact maximum by variable elimination with max-sum.

    A factor is ``(vars, table)`` with the same indexing rule as the
    instance tables. Eliminating ``v`` replaces every factor that mentions
    ``v`` by one factor over the union of their other variables, whose entry
    is the maximum over ``v`` of the sum of those factors. The default order
    is the min-fill order on the primal graph of the scopes.
    """
    if order is None:
        order = elimination_order(_primal_graph(inst))
    if sorted(order) != list(range(inst.n)):
        raise ValueError("order must be a permutation of the variables")
    factors: list[tuple[tuple[int, ...], list[int]]] = [
        (s, list(t)) for s, t in zip(inst.scopes, inst.tables)
    ]
    constant = 0
    for v in order:
        touching = [f for f in factors if v in f[0]]
        factors = [f for f in factors if v not in f[0]]
        if not touching:
            continue
        new_vars = tuple(sorted({u for vs, _ in touching for u in vs if u != v}))
        pos = {u: j for j, u in enumerate(new_vars)}
        new_table = [0] * (2 ** len(new_vars))
        for idx in range(len(new_table)):
            best = None
            for bit in (0, 1):
                total = 0
                for vs, table in touching:
                    fi = 0
                    for j, u in enumerate(vs):
                        b = bit if u == v else (idx >> pos[u]) & 1
                        if b:
                            fi |= 1 << j
                    total += table[fi]
                if best is None or total > best:
                    best = total
            new_table[idx] = best
        if new_vars:
            factors.append((new_vars, new_table))
        else:
            constant += new_table[0]
    for vs, table in factors:
        # Only empty-scope factors can remain once every variable is gone.
        constant += table[0]
    return constant

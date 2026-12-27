"""Task 1 of the NK treewidth plan: graph generators of controlled treewidth,
the exact treewidth dynamic program, and the min-fill elimination order."""

from __future__ import annotations

import pytest

from research.cqrf.problems.complexity.nk.graphs import (
    elimination_order,
    grid,
    partial_ktree,
    random_graph,
    series_parallel,
    treewidth_exact,
    width_of_order,
)


def _edges(pairs):
    return frozenset((min(u, v), max(u, v)) for u, v in pairs)


def test_known_widths() -> None:
    tree = (10, _edges([(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6), (3, 7), (4, 8), (6, 9)]))
    assert treewidth_exact(tree) == 1
    cycle = (6, _edges([(i, (i + 1) % 6) for i in range(6)]))
    assert treewidth_exact(cycle) == 2
    k5 = (5, _edges([(u, v) for u in range(5) for v in range(u + 1, 5)]))
    assert treewidth_exact(k5) == 4
    assert treewidth_exact(grid(3, 4)) == 3
    assert treewidth_exact((5, frozenset())) == 0


@pytest.mark.parametrize("k", [1, 2, 3, 4])
def test_partial_ktree_width_at_most_k(k: int) -> None:
    for seed in range(5):
        assert treewidth_exact(partial_ktree(12, k, 1.0, seed)) == k
        assert treewidth_exact(partial_ktree(12, k, 0.6, seed)) <= k


def test_series_parallel_width_le_2() -> None:
    for seed in range(10):
        g = series_parallel(12, seed)
        assert g[0] == 12
        assert treewidth_exact(g) <= 2


def test_components() -> None:
    # K4 plus an isolated vertex (Review Focus 4).
    g = (5, _edges([(u, v) for u in range(4) for v in range(u + 1, 4)]))
    assert treewidth_exact(g) == 3
    order = elimination_order(g)
    assert sorted(order) == list(range(5))
    assert width_of_order(g, order) == 3


def test_order_width_upper_bound() -> None:
    for seed in range(20):
        g = random_graph(10 + seed % 4, 3 + seed % 3, seed)
        order = elimination_order(g)
        assert sorted(order) == list(range(g[0]))
        assert width_of_order(g, order) >= treewidth_exact(g)


def test_deterministic() -> None:
    assert partial_ktree(12, 3, 0.6, 7) == partial_ktree(12, 3, 0.6, 7)
    assert series_parallel(12, 7) == series_parallel(12, 7)
    assert random_graph(12, 4, 7) == random_graph(12, 4, 7)
    assert grid(3, 4) == grid(3, 4)


def test_edges_are_ordered_pairs() -> None:
    for g in (partial_ktree(12, 3, 0.6, 1), series_parallel(12, 1), random_graph(12, 4, 1), grid(3, 4)):
        n, edges = g
        assert all(0 <= u < v < n for u, v in edges)


def test_exact_refuses_large_graphs() -> None:
    with pytest.raises(ValueError):
        treewidth_exact(grid(4, 5))

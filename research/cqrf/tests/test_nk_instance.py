"""Task 2 of the NK treewidth plan: NK threshold instances on a graph, the
brute-force maximum, and the exact maximum by variable elimination."""

from __future__ import annotations

import random

import pytest

from research.cqrf.problems.complexity.nk.graphs import (
    grid,
    partial_ktree,
    random_graph,
    series_parallel,
)
from research.cqrf.problems.complexity.nk.instance import (
    NKInstance,
    brute_max,
    dp_max,
    from_graph,
    value,
)


def _family_graph(family: int, seed: int):
    if family == 0:
        return partial_ktree(10, 1 + seed % 3, 0.7, seed)
    if family == 1:
        return grid(2, 5)
    if family == 2:
        return series_parallel(10, seed)
    return random_graph(10, 2 + seed % 3, seed)


def _instances(count: int):
    densities = (0.3, 0.5, 0.7)
    for seed in range(count):
        g = _family_graph(seed % 4, seed)
        yield from_graph(g, densities[seed % 3], seed)


def test_value_by_hand() -> None:
    # f0 depends on (x0, x1); f1 depends on (x1, x0). Bit j of the index is
    # the value of scope[j].
    inst = NKInstance(
        n=2,
        scopes=((0, 1), (1, 0)),
        tables=((1, 0, 0, 1), (0, 1, 1, 1)),
    )
    # x = (x0, x1). f0 index = x0 + 2*x1; f1 index = x1 + 2*x0.
    assert value(inst, (0, 0)) == 1 + 0
    assert value(inst, (1, 0)) == 0 + 1
    assert value(inst, (0, 1)) == 0 + 1
    assert value(inst, (1, 1)) == 1 + 1
    assert brute_max(inst) == 2
    assert dp_max(inst) == 2


def test_from_graph_shape() -> None:
    g = grid(2, 3)
    inst = from_graph(g, 0.5, 7)
    assert inst.n == 6
    _, edges = g
    for i, scope in enumerate(inst.scopes):
        nbrs = sorted({v for u, v in edges if u == i} | {u for u, v in edges if v == i})
        assert scope == (i, *nbrs)
        assert len(inst.tables[i]) == 2 ** len(scope)
        assert set(inst.tables[i]) <= {0, 1}
    assert from_graph(g, 0.5, 7) == inst


def test_dp_equals_brute() -> None:
    count = 0
    for inst in _instances(200):
        assert dp_max(inst) == brute_max(inst)
        count += 1
    assert count == 200


def test_dp_any_order() -> None:
    for idx, inst in enumerate(_instances(30)):
        rng = random.Random(1000 + idx)
        expected = dp_max(inst)
        for _ in range(3):
            order = list(range(inst.n))
            rng.shuffle(order)
            assert dp_max(inst, order) == expected


def test_extreme_densities() -> None:
    g = series_parallel(8, 3)
    assert brute_max(from_graph(g, 0.0, 1)) == 0
    assert dp_max(from_graph(g, 0.0, 1)) == 0
    assert brute_max(from_graph(g, 1.0, 1)) == 8
    assert dp_max(from_graph(g, 1.0, 1)) == 8


def test_brute_refuses_large() -> None:
    inst = from_graph(grid(3, 7), 0.5, 0)
    with pytest.raises(ValueError):
        brute_max(inst)


def test_bad_order_rejected() -> None:
    inst = from_graph(grid(2, 2), 0.5, 0)
    with pytest.raises(ValueError):
        dp_max(inst, [0, 1, 2])

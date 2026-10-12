"""Test suite for tropical_jurisprudence module."""

import pytest

from research.science.tier2.tropical_jurisprudence.tropical_jurisprudence import (
    TropicalLegalSemiring, FiqhProofGraph, _build_sample_proof_graph,
    trop_add, trop_mul, INF
)


class TestTropicalJurisprudence:
    """Test tropical_jurisprudence functionality."""

    def test_tropical_semiring_instantiates(self):
        semiring = TropicalLegalSemiring()
        assert semiring is not None

    def test_tropical_arithmetic_is_correct(self):
        # Tropical addition is min
        assert trop_add(3, 5) == 3
        assert trop_add(5, 3) == 3
        # Tropical multiplication is regular addition
        assert trop_mul(3, 5) == 8
        # Identity element for multiplication is 0
        assert trop_mul(0, 7) == 7
        # Identity element for addition is INF
        assert trop_add(INF, 7) == 7

    def test_fiqh_proof_graph_instantiates(self):
        G = FiqhProofGraph()
        assert G is not None

    def test_sample_proof_graph_builds(self):
        G = _build_sample_proof_graph()
        assert len(G.nodes) > 0
        assert len(G.edges) > 0

    def test_shortest_proof_dijkstra_returns_finite_cost(self):
        G = _build_sample_proof_graph()
        cost, path = G.shortest_proof_dijkstra("Q_2:275", "ruling_riba_haram")
        assert cost < INF
        assert isinstance(path, list)
        assert len(path) >= 2

    def test_tropical_variety_returns_dict(self):
        G = _build_sample_proof_graph()
        result = G.tropical_variety(("ruling_riba_haram", "ruling_futures_mubah"))
        assert isinstance(result, dict)
        assert "variety_exists" in result
        assert "min_path_difference" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

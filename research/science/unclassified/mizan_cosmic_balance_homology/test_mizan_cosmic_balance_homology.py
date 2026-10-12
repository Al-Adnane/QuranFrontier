#!/usr/bin/env python3
"""Tests for the MizanCosmicBalanceHomology module (QSM-087)."""
import pytest
import math
from research.science.unclassified.mizan_cosmic_balance_homology.mizan_cosmic_balance_homology import MizanCosmicBalanceHomology


class TestMizanCosmicBalanceHomology:

    @pytest.fixture
    def model(self):
        return MizanCosmicBalanceHomology()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-087"
        assert model.islamic_source is not None
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert isinstance(structs, list)
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert isinstance(eqs, list)
        assert len(eqs) > 0

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"simplices": [[0, 1], [1, 2], [0, 2], [0], [1], [2]]})
        assert "betti_numbers" in result
        assert "euler_characteristic" in result
        assert "balance_score" in result
        assert "homology_groups" in result

    def test_single_point(self, model):
        """Single vertex: beta_0=1, chi=1."""
        result = model.compute({"simplices": [[0]]})
        assert result["betti_numbers"][0] == 1
        assert result["euler_characteristic"] == 1

    def test_circle_topology(self, model):
        """Triangle boundary (circle): beta_0=1, beta_1=1, chi=0."""
        circle = {"simplices": [[0, 1], [1, 2], [0, 2], [0], [1], [2]]}
        result = model.compute(circle)
        assert result["betti_numbers"][0] == 1
        assert result["betti_numbers"][1] == 1
        assert result["euler_characteristic"] == 0

    def test_disk_topology(self, model):
        """Filled triangle (disk): beta_0=1, beta_1=0, chi=1."""
        disk = {"simplices": [[0, 1, 2]]}
        result = model.compute(disk)
        assert result["betti_numbers"][0] == 1
        assert result["euler_characteristic"] == 1

    def test_euler_characteristic_circle_balanced(self, model):
        """Circle has chi=0, so balance_score should be 1."""
        circle = {"simplices": [[0, 1], [1, 2], [0, 2], [0], [1], [2]]}
        result = model.compute(circle)
        assert abs(result["balance_score"] - 1.0) < 1e-9

    def test_balance_score_range(self, model):
        for s in [[[0]], [[0, 1]], [[0, 1, 2]]]:
            result = model.compute({"simplices": s})
            assert 0.0 < result["balance_score"] <= 1.0

    def test_homology_groups_is_list(self, model):
        result = model.compute({"simplices": [[0, 1], [0], [1]]})
        assert isinstance(result["homology_groups"], list)

    def test_homology_groups_are_strings(self, model):
        result = model.compute({"simplices": [[0, 1], [0], [1]]})
        assert all(isinstance(g, str) for g in result["homology_groups"])

    def test_betti_numbers_nonnegative(self, model):
        result = model.compute({"simplices": [[0, 1, 2]]})
        assert all(b >= 0 for b in result["betti_numbers"])

    def test_two_disconnected_points(self, model):
        """Two disconnected vertices: beta_0=2."""
        result = model.compute({"simplices": [[0], [1]]})
        assert result["betti_numbers"][0] == 2

    def test_edge_connected(self, model):
        """Two points connected by edge: beta_0=1."""
        result = model.compute({"simplices": [[0, 1]]})
        assert result["betti_numbers"][0] == 1

    def test_face_closure(self, model):
        """Providing only a 2-simplex should auto-close to include all faces."""
        result = model.compute({"simplices": [[0, 1, 2]]})
        assert result["betti_numbers"][0] == 1

    def test_empty_simplices_default(self, model):
        """Empty simplices should use default and not crash."""
        result = model.compute({"simplices": []})
        assert isinstance(result, dict)
        assert result["euler_characteristic"] == 0  # default = circle

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0

    def test_islamic_source_contains_quran(self, model):
        assert "Quran" in model.islamic_source

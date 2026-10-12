#!/usr/bin/env python3
"""
Tests for RahmaMercyKernel (QSM-052)
"""
import pytest
from research.science.unclassified.rahma_mercy_kernel.rahma_mercy_kernel import RahmaMercyKernel


class TestRahmaMercyKernel:

    @pytest.fixture
    def model(self):
        return RahmaMercyKernel()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-052"
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"
        assert "RKHS" in model.framework or "Kernel" in model.framework

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert any("kernel" in s.lower() or "Kernel" in s for s in structures)
        assert any("Hilbert" in s or "RKHS" in s for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert any("exp" in eq for eq in equations)
        assert any("sigma" in eq or "σ" in eq for eq in equations)

    def test_compute_default(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "mercy_allocation" in result
        assert "kernel_matrix" in result
        assert "total_rahma" in result

    def test_compute_with_agents(self, model):
        result = model.compute({
            "agents": [{"need": 0.3}, {"need": 0.7}, {"need": 0.5}],
            "mercy_bandwidth": 1.0,
        })
        assert isinstance(result["mercy_allocation"], list)
        assert len(result["mercy_allocation"]) == 3

    def test_mercy_allocation_sums_to_one(self, model):
        result = model.compute({
            "agents": [{"need": 0.2}, {"need": 0.6}, {"need": 0.9}],
            "mercy_bandwidth": 1.0,
        })
        total = sum(result["mercy_allocation"])
        assert abs(total - 1.0) < 1e-4

    def test_kernel_matrix_shape(self, model):
        n = 4
        agents = [{"need": float(i) / n} for i in range(1, n + 1)]
        result = model.compute({"agents": agents, "mercy_bandwidth": 0.5})
        km = result["kernel_matrix"]
        assert len(km) == n
        assert all(len(row) == n for row in km)

    def test_kernel_matrix_symmetric(self, model):
        result = model.compute({
            "agents": [{"need": 0.1}, {"need": 0.5}, {"need": 0.9}],
            "mercy_bandwidth": 1.0,
        })
        km = result["kernel_matrix"]
        n = len(km)
        for i in range(n):
            for j in range(n):
                assert abs(km[i][j] - km[j][i]) < 1e-4, f"K[{i}][{j}] != K[{j}][{i}]"

    def test_higher_need_more_mercy_narrow_bandwidth(self, model):
        """With narrow bandwidth, higher-need agent should get more mercy."""
        result = model.compute({
            "agents": [{"need": 0.1}, {"need": 0.9}],
            "mercy_bandwidth": 0.3,
        })
        assert result["mercy_allocation"][1] > result["mercy_allocation"][0]

    def test_total_rahma_value(self, model):
        result = model.compute({
            "agents": [{"need": 0.5}, {"need": 0.5}],
        })
        assert abs(result["total_rahma"] - 1.0) < 1e-4

    def test_mercy_entropy_nonnegative(self, model):
        result = model.compute({"agents": [{"need": 0.4}, {"need": 0.6}]})
        assert result["mercy_entropy"] >= 0

    def test_gini_mercy_bounds(self, model):
        result = model.compute({
            "agents": [{"need": 0.1}, {"need": 0.5}, {"need": 0.9}],
        })
        assert 0.0 <= result["gini_mercy"] <= 1.0

    def test_verse_reference_present(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "6:12" in result["verse_reference"] or "7:156" in result["verse_reference"]

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0
        assert all(c["passed"] for c in result["checks"])

    def test_non_dict_input_handled(self, model):
        result = model.compute(None)
        assert isinstance(result, dict)

    def test_equal_needs_equal_mercy(self, model):
        """Equal needs should produce equal mercy allocation."""
        result = model.compute({
            "agents": [{"need": 0.5}, {"need": 0.5}, {"need": 0.5}],
            "mercy_bandwidth": 1.0,
        })
        alloc = result["mercy_allocation"]
        assert len(alloc) == 3
        assert abs(alloc[0] - alloc[1]) < 1e-4
        assert abs(alloc[1] - alloc[2]) < 1e-4

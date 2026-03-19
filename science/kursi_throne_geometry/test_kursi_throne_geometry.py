#!/usr/bin/env python3
"""Tests for KursiThroneGeometry (QSM-063)."""
import pytest
import math
from science.kursi_throne_geometry.kursi_throne_geometry import KursiThroneGeometry


class TestKursiThroneGeometry:
    @pytest.fixture
    def model(self):
        return KursiThroneGeometry()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-063"
        assert model.name == "Kursi Throne Geometry"
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert isinstance(structures, list)
        assert len(structures) > 0
        assert any("Riemannian" in s for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert isinstance(equations, list)
        assert len(equations) > 0
        assert any("Vol" in eq or "volume" in eq.lower() for eq in equations)
        assert any("geodesic" in eq.lower() for eq in equations)

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "manifold_volume" in result
        assert "geodesic_diameter" in result
        assert "embedding_dimension" in result
        assert "coverage_ratio" in result

    def test_default_dimensions(self, model):
        result = model.compute({})
        assert result["dimensions"] == 7
        assert result["embedding_dimension"] == 14

    def test_manifold_volume_positive(self, model):
        result = model.compute({"dimensions": 7})
        assert result["manifold_volume"] > 0

    def test_flat_geometry_infinite_diameter(self, model):
        result = model.compute({"dimensions": 3, "curvature": 0.0})
        assert math.isinf(result["geodesic_diameter"])

    def test_positive_curvature_finite_diameter(self, model):
        result = model.compute({"dimensions": 3, "curvature": 1.0})
        assert math.isfinite(result["geodesic_diameter"])
        assert abs(result["geodesic_diameter"] - math.pi) < 1e-9

    def test_negative_curvature_finite_diameter(self, model):
        result = model.compute({"dimensions": 3, "curvature": -1.0})
        assert math.isfinite(result["geodesic_diameter"])
        assert result["geodesic_diameter"] > 0

    def test_coverage_ratio_in_range(self, model):
        result = model.compute({"dimensions": 7})
        assert 0.0 <= result["coverage_ratio"] <= 1.0

    def test_embedding_dimension_is_double(self, model):
        for n in [2, 3, 5, 7]:
            result = model.compute({"dimensions": n})
            assert result["embedding_dimension"] == 2 * n

    def test_two_sphere_volume(self, model):
        # V_2 = 4π
        v2 = model._sphere_volume(2)
        assert abs(v2 - 4 * math.pi) < 1e-6

    def test_ricci_scalar_flat(self, model):
        result = model.compute({"dimensions": 5, "curvature": 0.0})
        assert abs(result["ricci_scalar"]) < 1e-12

    def test_ricci_scalar_positive_curvature(self, model):
        result = model.compute({"dimensions": 3, "curvature": 2.0})
        # R = n(n-1)K = 3*2*2 = 12
        assert abs(result["ricci_scalar"] - 12.0) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert "valid" in result
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0

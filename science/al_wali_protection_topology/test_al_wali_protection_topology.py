#!/usr/bin/env python3
"""Tests for AlWaliProtectionTopology (QSM-597)."""
import math
import pytest
from science.al_wali_protection_topology.al_wali_protection_topology import AlWaliProtectionTopology


class TestAlWaliProtectionTopology:

    @pytest.fixture
    def model(self):
        return AlWaliProtectionTopology()

    def test_initialization(self, model):
        assert model.model_id == "QSM-597"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("winding_number", "is_protected", "walayah_strength", "total_angle"):
            assert key in result

    def test_unit_circle_winding_one(self, model):
        result = model.compute({})
        assert result["winding_number"] == 1

    def test_interior_point_protected(self, model):
        result = model.compute({"point_x": 0.0, "point_y": 0.0})
        assert result["is_protected"] is True

    def test_exterior_point_not_protected(self, model):
        result = model.compute({"point_x": 2.0, "point_y": 0.0})
        assert result["winding_number"] == 0
        assert result["is_protected"] is False

    def test_walayah_strength_equals_abs_winding(self, model):
        result = model.compute({})
        assert result["walayah_strength"] == abs(result["winding_number"])

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

#!/usr/bin/env python3
"""Tests for AlSajdahProstrationTopology (QSM-332)."""
import math
import pytest
from science.al_sajdah_prostration_topology.al_sajdah_prostration_topology import AlSajdahProstrationTopology


class TestAlSajdahProstrationTopology:

    @pytest.fixture
    def model(self):
        return AlSajdahProstrationTopology()

    def test_initialization(self, model):
        assert model.model_id == "QSM-332"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("winding" in e.lower() or "dθ" in e or "2π" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("winding_number", "total_rotation", "prostration_count", "sajdah_score"):
            assert key in result

    def test_winding_number_is_integer(self, model):
        result = model.compute({})
        assert isinstance(result["winding_number"], int)

    def test_full_positive_rotation(self, model):
        angles = [2 * math.pi * i / 100 for i in range(101)]
        result = model.compute({"angles": angles})
        assert result["winding_number"] == 1

    def test_full_negative_rotation(self, model):
        angles = [-2 * math.pi * i / 100 for i in range(101)]
        result = model.compute({"angles": angles})
        assert result["winding_number"] == -1

    def test_total_rotation_non_negative(self, model):
        result = model.compute({})
        assert result["total_rotation"] >= 0.0

    def test_sajdah_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["sajdah_score"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

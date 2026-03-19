#!/usr/bin/env python3
"""Tests for SujudContactGeometry (QSM-205)."""
import math
import pytest
from science.sujud_contact_geometry.sujud_contact_geometry import SujudContactGeometry


class TestSujudContactGeometry:

    @pytest.fixture
    def model(self):
        return SujudContactGeometry()

    def test_initialization(self, model):
        assert model.model_id == "QSM-205"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("shoelace" in s.lower() or "area" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_required_keys(self, model):
        result = model.compute({})
        for key in ("n_contact_points", "centroid", "support_area", "stability_index", "sujud_score"):
            assert key in result

    def test_default_seven_contact_points(self, model):
        result = model.compute({})
        assert result["n_contact_points"] == 7

    def test_support_area_positive(self, model):
        result = model.compute({})
        assert result["support_area"] > 0.0

    def test_sujud_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["sujud_score"] < 1.0

    def test_centroid_is_list_of_three(self, model):
        result = model.compute({})
        assert isinstance(result["centroid"], list)
        assert len(result["centroid"]) == 3

    def test_stability_non_negative(self, model):
        result = model.compute({})
        assert result["stability_index"] >= 0.0

    def test_shoelace_unit_square(self, model):
        # Unit square should have area 1.0
        square = [[0,0,0],[1,0,0],[1,1,0],[0,1,0]]
        result = model.compute({"contact_points": square})
        assert abs(result["support_area"] - 1.0) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "Bukhari" in model.islamic_source or "Quran" in model.islamic_source or "Sahih" in model.islamic_source

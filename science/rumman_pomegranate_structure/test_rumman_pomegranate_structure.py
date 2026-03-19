#!/usr/bin/env python3
"""Tests for RummanPomegranateStructure (QSM-625)."""
import math
import pytest
from science.rumman_pomegranate_structure.rumman_pomegranate_structure import RummanPomegranateStructure


class TestRummanPomegranateStructure:

    @pytest.fixture
    def model(self):
        return RummanPomegranateStructure()

    def test_initialization(self, model):
        assert model.model_id == "QSM-625"
        assert model.name is not None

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
        for key in ("fruit_volume_cm3", "aril_count", "packing_fraction",
                    "voronoi_volume", "fcc_packing"):
            assert key in result

    def test_fcc_packing_value(self, model):
        assert abs(model.FCC_PACKING_FRACTION - 0.7405) < 0.001

    def test_aril_count_reasonable(self, model):
        result = model.compute({})
        # FCC packing of 0.35 cm arils in 4.5 cm fruit gives ~1573 arils
        assert 200 < result["aril_count"] < 3000

    def test_voronoi_volume_positive(self, model):
        result = model.compute({})
        assert result["voronoi_volume"] > 0.0

    def test_larger_fruit_more_arils(self, model):
        r_small = model.compute({"fruit_radius_cm": 3.0})
        r_large = model.compute({"fruit_radius_cm": 6.0})
        assert r_large["aril_count"] > r_small["aril_count"]

    def test_fruit_volume_formula(self, model):
        R = 4.5
        expected = (4 / 3) * math.pi * R ** 3
        result = model.compute({"fruit_radius_cm": R})
        assert abs(result["fruit_volume_cm3"] - expected) < 1e-6

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

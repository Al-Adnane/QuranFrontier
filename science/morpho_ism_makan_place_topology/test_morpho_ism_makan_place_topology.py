#!/usr/bin/env python3
"""Tests for MorphoIsmMakanPlaceTopology (QSM-772)."""
import pytest
from science.morpho_ism_makan_place_topology.morpho_ism_makan_place_topology import (
    MorphoIsmMakanPlaceTopology,
)


class TestMorphoIsmMakanPlaceTopology:

    @pytest.fixture
    def model(self):
        return MorphoIsmMakanPlaceTopology()

    def test_initialization(self, model):
        assert model.model_id == "QSM-772"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"root": "s-j-d", "location_type": "ritual", "access": False})
        for key in ("place_name", "wazn", "sacredness_level", "topological_openness"):
            assert key in result

    def test_ritual_sacredness(self, model):
        result = model.compute({"root": "s-j-d", "location_type": "ritual", "access": False})
        assert result["sacredness_level"] == 1.0

    def test_judicial_sacredness(self, model):
        result = model.compute({"root": "q-d-y", "location_type": "judicial", "access": True})
        assert result["sacredness_level"] == 0.7

    def test_natural_sacredness(self, model):
        result = model.compute({"root": "w-r-d", "location_type": "natural", "access": True})
        assert result["sacredness_level"] == 0.3

    def test_access_reflected(self, model):
        r_open = model.compute({"root": "s-j-d", "location_type": "natural", "access": True})
        r_closed = model.compute({"root": "s-j-d", "location_type": "ritual", "access": False})
        assert r_open["topological_openness"] is True
        assert r_closed["topological_openness"] is False

    def test_ritual_wazn(self, model):
        result = model.compute({"root": "s-j-d", "location_type": "ritual", "access": True})
        assert result["wazn"] == "maf'il"

    def test_invalid_location_type_defaults(self, model):
        result = model.compute({"root": "x", "location_type": "unknown", "access": True})
        assert result["sacredness_level"] == 0.3

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

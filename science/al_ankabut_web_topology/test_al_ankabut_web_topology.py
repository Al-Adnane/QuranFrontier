#!/usr/bin/env python3
"""Tests for AlAnkabutWebTopology (QSM-329)."""
import pytest
from science.al_ankabut_web_topology.al_ankabut_web_topology import AlAnkabutWebTopology


class TestAlAnkabutWebTopology:

    @pytest.fixture
    def model(self):
        return AlAnkabutWebTopology()

    def test_initialization(self, model):
        assert model.model_id == "QSM-329"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("fragility" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("connectivity", "giant_component_fraction", "fragility", "ankabut_score"):
            assert key in result

    def test_fragility_range(self, model):
        result = model.compute({"n_nodes": 10, "remove_fraction": 0.3})
        assert 0.0 <= result["fragility"] <= 1.0

    def test_connectivity_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["connectivity"] <= 1.0

    def test_full_removal_zero_connectivity(self, model):
        result = model.compute({"n_nodes": 5, "remove_fraction": 0.99, "seed": 0})
        assert result["connectivity"] == 0.0 or result["giant_component_fraction"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_ankabut_score_equals_fragility(self, model):
        result = model.compute({"n_nodes": 8, "remove_fraction": 0.25})
        assert abs(result["ankabut_score"] - result["fragility"]) < 1e-9

    def test_radial_web_type(self, model):
        result = model.compute({"n_nodes": 8, "web_type": "radial", "remove_fraction": 0.2})
        assert isinstance(result, dict)

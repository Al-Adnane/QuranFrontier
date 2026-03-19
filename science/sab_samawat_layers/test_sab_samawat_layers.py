#!/usr/bin/env python3
"""Tests for SabSamawatLayers (QSM-445)."""
import pytest
from science.sab_samawat_layers.sab_samawat_layers import SabSamawatLayers


class TestSabSamawatLayers:

    @pytest.fixture
    def model(self):
        return SabSamawatLayers()

    def test_initialization(self, model):
        assert model.model_id == "QSM-445"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("strat" in s.lower() or "layer" in s.lower() or "density" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_layers": 7, "layer_properties": [1.0, 0.8, 0.6, 0.5, 0.4, 0.3, 0.2]})
        for key in ("layer_densities", "stratification_index", "interface_tensions", "samawat_score"):
            assert key in result

    def test_seven_layers(self, model):
        result = model.compute({"n_layers": 7})
        assert len(result["layer_densities"]) == 7

    def test_uniform_layers_zero_stratification(self, model):
        result = model.compute({"n_layers": 7, "layer_properties": [1.0]*7})
        assert result["stratification_index"] < 1e-9

    def test_interface_tensions_length(self, model):
        result = model.compute({"n_layers": 7})
        assert len(result["interface_tensions"]) == 6  # n-1 interfaces

    def test_samawat_score_range(self, model):
        result = model.compute({"n_layers": 7})
        assert 0.0 <= result["samawat_score"] <= 1.0

    def test_varied_layers_positive_stratification(self, model):
        result = model.compute({"n_layers": 7,
                                 "layer_properties": [1.0, 0.5, 2.0, 0.3, 1.5, 0.8, 1.2]})
        assert result["stratification_index"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-445"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

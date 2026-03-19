#!/usr/bin/env python3
"""Tests for AlHijrGeologicalStrata (QSM-315)."""
import pytest
from science.al_hijr_geological_strata.al_hijr_geological_strata import AlHijrGeologicalStrata


class TestAlHijrGeologicalStrata:

    @pytest.fixture
    def model(self):
        return AlHijrGeologicalStrata()

    def test_initialization(self, model):
        assert model.model_id == "QSM-315"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("layer" in s.lower() or "strat" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_layers": 5})
        for key in ("layer_thicknesses", "total_depth", "compression_ratio", "age_estimate", "hijr_score"):
            assert key in result

    def test_layer_count(self, model):
        result = model.compute({"n_layers": 7})
        assert len(result["layer_thicknesses"]) == 7

    def test_compression_ratio(self, model):
        result = model.compute({
            "n_layers": 3,
            "compaction_factors": [2.0, 2.0, 2.0],
        })
        assert abs(result["compression_ratio"] - 2.0) < 1e-9

    def test_age_estimate_positive(self, model):
        result = model.compute({"n_layers": 5, "deposition_rates": [0.1] * 5})
        assert result["age_estimate"] > 0

    def test_total_depth_positive(self, model):
        result = model.compute({})
        assert result["total_depth"] > 0

    def test_hijr_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["hijr_score"] <= 1.0

    def test_faster_deposition_younger(self, model):
        r_fast = model.compute({"n_layers": 1, "deposition_rates": [10.0]})
        r_slow = model.compute({"n_layers": 1, "deposition_rates": [0.01]})
        assert r_fast["age_estimate"] < r_slow["age_estimate"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-315"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_single_layer(self, model):
        result = model.compute({"n_layers": 1})
        assert len(result["layer_thicknesses"]) == 1

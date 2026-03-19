#!/usr/bin/env python3
"""Tests for AlHajjCrowdDynamics (QSM-322)."""
import pytest
from science.al_hajj_crowd_dynamics.al_hajj_crowd_dynamics import AlHajjCrowdDynamics


class TestAlHajjCrowdDynamics:

    @pytest.fixture
    def model(self):
        return AlHajjCrowdDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-322"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("q" in e for e in eqs)

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"n_pilgrims": 100, "area_m2": 100.0, "velocity": 1.2})
        for key in ("density", "flow_rate", "jam_density", "is_overcrowded", "hajj_score"):
            assert key in result

    def test_density_formula(self, model):
        result = model.compute({"n_pilgrims": 100, "area_m2": 50.0, "velocity": 1.0})
        assert abs(result["density"] - 2.0) < 1e-9

    def test_overcrowd_detection(self, model):
        result = model.compute({"n_pilgrims": 10000, "area_m2": 100.0})
        assert result["is_overcrowded"] is True

    def test_low_density_not_overcrowded(self, model):
        result = model.compute({"n_pilgrims": 10, "area_m2": 1000.0})
        assert result["is_overcrowded"] is False

    def test_flow_rate_non_negative(self, model):
        result = model.compute({})
        assert result["flow_rate"] >= 0.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_hajj_score_range(self, model):
        result = model.compute({"n_pilgrims": 500, "area_m2": 1000.0, "velocity": 1.2})
        assert 0.0 <= result["hajj_score"] <= 1.0

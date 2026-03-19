#!/usr/bin/env python3
"""Tests for YunusEscapeDynamics (QSM-310)."""
import pytest
from science.yunus_escape_dynamics.yunus_escape_dynamics import YunusEscapeDynamics


class TestYunusEscapeDynamics:

    @pytest.fixture
    def model(self):
        return YunusEscapeDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-310"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Langevin" in s or "passage" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"x0": 0.0, "domain": [-1.0, 1.0]})
        for key in ("escape_time", "escape_side", "probability_left", "yunus_score"):
            assert key in result

    def test_escape_side_valid(self, model):
        result = model.compute({"x0": 0.0, "domain": [-1.0, 1.0], "diffusion": 1.0})
        assert result["escape_side"] in ("left", "right", "trapped")

    def test_probability_left_range(self, model):
        result = model.compute({"x0": 0.0, "domain": [-1.0, 1.0]})
        assert 0.0 <= result["probability_left"] <= 1.0

    def test_yunus_score_range(self, model):
        result = model.compute({})
        assert 0.0 < result["yunus_score"] <= 1.0

    def test_strong_right_drift_escapes_right(self, model):
        result = model.compute({
            "x0": 0.0, "domain": [-1.0, 1.0], "drift": 100.0,
            "diffusion": 0.01, "n_steps": 100000, "dt": 0.001
        })
        assert result["escape_side"] == "right"

    def test_strong_left_drift_escapes_left(self, model):
        result = model.compute({
            "x0": 0.0, "domain": [-1.0, 1.0], "drift": -100.0,
            "diffusion": 0.01, "n_steps": 100000, "dt": 0.001
        })
        assert result["escape_side"] == "left"

    def test_escape_time_positive(self, model):
        result = model.compute({"diffusion": 2.0, "n_steps": 1000})
        assert result["escape_time"] >= 1

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-310"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_deterministic_seed(self, model):
        r1 = model.compute({"seed": 99, "n_steps": 500})
        r2 = model.compute({"seed": 99, "n_steps": 500})
        assert r1["escape_time"] == r2["escape_time"]
        assert r1["escape_side"] == r2["escape_side"]

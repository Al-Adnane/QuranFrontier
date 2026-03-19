#!/usr/bin/env python3
"""Tests for KibrArroganceInstability (QSM-442)."""
import math
import pytest
from science.kibr_arrogance_instability.kibr_arrogance_instability import KibrArroganceInstability


class TestKibrArroganceInstability:

    @pytest.fixture
    def model(self):
        return KibrArroganceInstability()

    def test_initialization(self, model):
        assert model.model_id == "QSM-442"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("pendulum" in s.lower() or "unstable" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"initial_angle": 0.1, "damping": 0.1, "n_steps": 30})
        for key in ("trajectory", "is_unstable", "divergence_time", "kibr_score"):
            assert key in result

    def test_undamped_unstable(self, model):
        result = model.compute({"initial_angle": 0.1, "damping": 0.0, "n_steps": 200})
        assert result["is_unstable"] is True

    def test_kibr_score_range(self, model):
        result = model.compute({"initial_angle": 0.2, "damping": 0.3, "n_steps": 50})
        assert 0.0 <= result["kibr_score"] <= 1.0

    def test_larger_angle_higher_score(self, model):
        r1 = model.compute({"initial_angle": 0.1, "damping": 0.5, "n_steps": 30})
        r2 = model.compute({"initial_angle": 0.8, "damping": 0.5, "n_steps": 30})
        assert r2["kibr_score"] >= r1["kibr_score"]

    def test_trajectory_length(self, model):
        result = model.compute({"initial_angle": 0.1, "damping": 0.0, "n_steps": 20})
        assert len(result["trajectory"]) == 21  # initial + 20 steps

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-442"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_default_compute(self, model):
        result = model.compute({})
        assert isinstance(result["kibr_score"], float)

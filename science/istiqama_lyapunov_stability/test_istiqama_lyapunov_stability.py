#!/usr/bin/env python3
"""Tests for IstiqamaLyapunovStability (QSM-440)."""
import pytest
from science.istiqama_lyapunov_stability.istiqama_lyapunov_stability import IstiqamaLyapunovStability


class TestIstiqamaLyapunovStability:

    @pytest.fixture
    def model(self):
        return IstiqamaLyapunovStability()

    def test_initialization(self, model):
        assert model.model_id == "QSM-440"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Lyapunov" in s or "eigenvalue" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"system_matrix": [[0.5, 0.0], [0.0, 0.5]],
                                 "initial_state": [1.0, 1.0], "n_steps": 5})
        for key in ("trajectory", "is_stable", "lyapunov_value", "istiqama_score"):
            assert key in result

    def test_stable_system(self, model):
        result = model.compute({"system_matrix": [[0.5, 0.0], [0.0, 0.5]],
                                 "initial_state": [1.0, 1.0], "n_steps": 5})
        assert result["is_stable"] is True

    def test_unstable_system(self, model):
        result = model.compute({"system_matrix": [[1.5, 0.0], [0.0, 1.5]],
                                 "initial_state": [1.0, 1.0], "n_steps": 5})
        assert result["is_stable"] is False

    def test_trajectory_length(self, model):
        result = model.compute({"system_matrix": [[0.5, 0.0], [0.0, 0.5]],
                                 "initial_state": [1.0, 0.5], "n_steps": 10})
        assert len(result["trajectory"]) == 11  # initial + 10 steps

    def test_istiqama_score_range(self, model):
        result = model.compute({"system_matrix": [[0.8, 0.1], [-0.1, 0.8]],
                                 "initial_state": [1.0, 0.5], "n_steps": 5})
        assert 0.0 <= result["istiqama_score"] <= 1.0

    def test_stable_gives_high_score(self, model):
        result = model.compute({"system_matrix": [[0.1, 0.0], [0.0, 0.1]],
                                 "initial_state": [1.0, 1.0], "n_steps": 20})
        assert result["istiqama_score"] > 0.5

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-440"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

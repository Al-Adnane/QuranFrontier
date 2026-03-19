#!/usr/bin/env python3
"""Tests for AlHayyLivingSystem (QSM-609)."""
import pytest
from science.al_hayy_living_system.al_hayy_living_system import AlHayyLivingSystem


class TestAlHayyLivingSystem:

    @pytest.fixture
    def model(self):
        return AlHayyLivingSystem()

    def test_initialization(self, model):
        assert model.model_id == "QSM-609"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("entropy" in s.lower() or "Entropy" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("H_state", "mutual_info", "negentropy", "living_score", "is_living"):
            assert key in result

    def test_mutual_info_nonneg(self, model):
        result = model.compute({})
        assert result["mutual_info"] >= 0.0

    def test_negentropy_nonneg(self, model):
        result = model.compute({})
        assert result["negentropy"] >= 0.0

    def test_uniform_zero_negentropy(self, model):
        result = model.compute({"state_probs": [0.25, 0.25, 0.25, 0.25]})
        assert result["negentropy"] < 1e-9

    def test_is_living_bool(self, model):
        result = model.compute({})
        assert isinstance(result["is_living"], bool)

    def test_life_score_range(self, model):
        result = model.compute({
            "state_probs": [0.5, 0.3, 0.2],
            "env_probs": [0.6, 0.4],
            "joint_probs": [0.3, 0.2, 0.2, 0.1, 0.1, 0.1],
            "conditional_H": 0.2,
        })
        assert 0.0 <= result["life_score"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

#!/usr/bin/env python3
"""Tests for KhushooAttentionDynamics (QSM-441)."""
import pytest
from science.khushoo_attention_dynamics.khushoo_attention_dynamics import KhushooAttentionDynamics


class TestKhushooAttentionDynamics:

    @pytest.fixture
    def model(self):
        return KhushooAttentionDynamics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-441"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("A*" in s or "equilibrium" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"prayer_segments": 4, "distraction_rate": 0.3,
                                 "recovery_rate": 0.7, "n_steps": 20})
        for key in ("attention_history", "equilibrium", "focus_quality", "khushoo_score"):
            assert key in result

    def test_equilibrium_formula(self, model):
        d, r = 0.3, 0.7
        result = model.compute({"distraction_rate": d, "recovery_rate": r})
        expected = r / (d + r)
        assert abs(result["equilibrium"] - expected) < 1e-9

    def test_high_recovery_high_equilibrium(self, model):
        result = model.compute({"distraction_rate": 0.1, "recovery_rate": 0.9})
        assert result["equilibrium"] > 0.8

    def test_attention_history_length(self, model):
        result = model.compute({"prayer_segments": 2, "n_steps": 10})
        assert len(result["attention_history"]) == 20  # 2 * 10

    def test_khushoo_score_range(self, model):
        result = model.compute({"distraction_rate": 0.4, "recovery_rate": 0.6})
        assert 0.0 <= result["khushoo_score"] <= 1.0

    def test_attention_values_bounded(self, model):
        result = model.compute({"distraction_rate": 0.2, "recovery_rate": 0.8, "n_steps": 50})
        assert all(0.0 <= a <= 1.0 for a in result["attention_history"])

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-441"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

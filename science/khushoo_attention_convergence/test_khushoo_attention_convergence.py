#!/usr/bin/env python3
"""Tests for KhushooAttentionConvergence (QSM-561)."""
import pytest
from science.khushoo_attention_convergence.khushoo_attention_convergence import KhushooAttentionConvergence


class TestKhushooAttentionConvergence:

    @pytest.fixture
    def model(self):
        return KhushooAttentionConvergence()

    def test_initialization(self, model):
        assert model.model_id == "QSM-561"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("softmax" in s.lower() or "Softmax" in s for s in structs)

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        r = model.compute({})
        for k in ("attention_weights", "entropy_bits", "khushoo_score",
                  "max_attention", "focus_index"):
            assert k in r

    def test_attention_sums_one(self, model):
        r = model.compute({"scores": [1.0, 2.0, 3.0]})
        assert abs(sum(r["attention_weights"]) - 1.0) < 1e-9

    def test_peaked_scores_high_khushoo(self, model):
        r = model.compute({"scores": [100.0, 0.0, 0.0]})
        assert r["khushoo_score"] > 0.9

    def test_uniform_scores_low_khushoo(self, model):
        r = model.compute({"scores": [1.0, 1.0, 1.0, 1.0]})
        assert r["khushoo_score"] < 0.01

    def test_khushoo_range(self, model):
        r = model.compute({"scores": [3.0, 1.0, 0.5]})
        assert 0.0 <= r["khushoo_score"] <= 1.0

    def test_focus_index(self, model):
        r = model.compute({"scores": [0.0, 10.0, 0.0]})
        assert r["focus_index"] == 1

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

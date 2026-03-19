#!/usr/bin/env python3
"""Tests for BalaghaTafsilIjmalZoom (QSM-793)."""
import pytest
from science.balagha_tafsil_ijmal_zoom.balagha_tafsil_ijmal_zoom import BalaghaTafsilIjmalZoom


class TestBalaghaTafsilIjmalZoom:

    @pytest.fixture
    def model(self):
        return BalaghaTafsilIjmalZoom()

    def test_initialization(self, model):
        assert model.model_id == "QSM-793"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source_present(self, model):
        assert "الإجمال" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"tafsil_items": ["a", "b"]})
        for key in ("compression_ratio", "information_gain", "clarity_score", "pedagogical_effectiveness"):
            assert key in result

    def test_ijmal_first_clarity_higher(self, model):
        r1 = model.compute({"tafsil_items": ["a", "b"], "order": "ijmal_first"})
        r2 = model.compute({"tafsil_items": ["a", "b"], "order": "tafsil_first"})
        assert r1["clarity_score"] > r2["clarity_score"]

    def test_clarity_score_values(self, model):
        assert model.compute({"order": "ijmal_first"})["clarity_score"] == 0.9
        assert model.compute({"order": "tafsil_first"})["clarity_score"] == 0.7

    def test_information_gain_increases_with_items(self, model):
        r_few = model.compute({"tafsil_items": ["a", "b"]})
        r_many = model.compute({"tafsil_items": ["a", "b", "c", "d", "e"]})
        assert r_many["information_gain"] > r_few["information_gain"]

    def test_single_item_zero_information_gain(self, model):
        result = model.compute({"tafsil_items": ["one"]})
        assert result["information_gain"] == 0.0

    def test_compression_ratio_equals_inverse_n(self, model):
        result = model.compute({"tafsil_items": ["a", "b", "c", "d"]})
        assert abs(result["compression_ratio"] - 0.25) < 1e-6

    def test_pedagogical_effectiveness_range(self, model):
        result = model.compute({"tafsil_items": ["a", "b", "c"]})
        assert 0.0 <= result["pedagogical_effectiveness"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

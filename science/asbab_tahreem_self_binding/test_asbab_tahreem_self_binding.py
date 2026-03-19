#!/usr/bin/env python3
"""Tests for AsbabTahreemSelfBinding (QSM-752)."""
import pytest
from science.asbab_tahreem_self_binding.asbab_tahreem_self_binding import (
    AsbabTahreemSelfBinding,
)


class TestAsbabTahreemSelfBinding:

    @pytest.fixture
    def model(self):
        return AsbabTahreemSelfBinding()

    def test_initialization(self, model):
        assert model.model_id == "QSM-752"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "التحريم" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"self_imposed_restriction": True, "divine_correction": True})
        for key in ("vow_validity", "kaffarah_required", "restriction_lifted", "divine_override"):
            assert key in result

    def test_divine_correction_lifts_restriction(self, model):
        result = model.compute({"self_imposed_restriction": True, "divine_correction": True})
        assert result["restriction_lifted"] is True

    def test_divine_override_true(self, model):
        result = model.compute({"self_imposed_restriction": True, "divine_correction": True})
        assert result["divine_override"] is True

    def test_kaffarah_required_with_divine(self, model):
        result = model.compute({"self_imposed_restriction": True, "divine_correction": True})
        assert result["kaffarah_required"] is True

    def test_no_restriction_valid_vow(self, model):
        result = model.compute({"self_imposed_restriction": False, "divine_correction": False})
        assert result["vow_validity"] == "valid"

    def test_no_restriction_no_kaffarah(self, model):
        result = model.compute({"self_imposed_restriction": False, "divine_correction": False})
        assert result["kaffarah_required"] is False

    def test_self_imposed_no_divine_invalid(self, model):
        result = model.compute({"self_imposed_restriction": True, "divine_correction": False})
        assert result["vow_validity"] == "invalid_if_haram"

    def test_vow_validity_string(self, model):
        result = model.compute({})
        assert isinstance(result["vow_validity"], str)

    def test_verify(self, model):
        assert model.verify()["valid"] is True

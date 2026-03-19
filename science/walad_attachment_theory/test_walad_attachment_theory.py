#!/usr/bin/env python3
"""Tests for WaladAttachmentTheory (QSM-693)."""
import pytest
from science.walad_attachment_theory.walad_attachment_theory import WaladAttachmentTheory


class TestWaladAttachmentTheory:

    @pytest.fixture
    def model(self):
        return WaladAttachmentTheory()

    def test_initialization(self, model):
        assert model.model_id == "QSM-693"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        assert len(model.get_mathematical_structures()) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("attachment_score", "attachment_style", "iwm_updated"):
            assert key in result

    def test_secure_attachment(self, model):
        result = model.compute({"responsiveness": 0.9, "consistency": 0.9})
        assert result["attachment_style"] == "secure"

    def test_attachment_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["attachment_score"] <= 1.0

    def test_p_secure_baseline(self, model):
        result = model.compute({})
        assert abs(result["p_secure_baseline"] - 0.65) < 1e-9

    def test_iwm_updated_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["iwm_updated"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0

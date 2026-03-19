#!/usr/bin/env python3
"""Tests for ShahidaTestimonyVerification (QSM-610)."""
import pytest
from science.shahida_testimony_verification.shahida_testimony_verification import ShahidaTestimonyVerification


class TestShahidaTestimonyVerification:

    @pytest.fixture
    def model(self):
        return ShahidaTestimonyVerification()

    def test_initialization(self, model):
        assert model.model_id == "QSM-610"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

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
        result = model.compute({})
        for key in ("witness1_valid", "witness2_valid", "testimony_valid", "message_hash"):
            assert key in result

    def test_valid_testimony(self, model):
        result = model.compute({"message": "test_claim"})
        assert result["testimony_valid"] is True
        assert result["witness1_valid"] is True
        assert result["witness2_valid"] is True

    def test_tampered_sig_fails(self, model):
        result = model.compute({
            "message": "original",
            "sig1": "aa" * 32,
            "sig2": "bb" * 32,
        })
        assert result["testimony_valid"] is False

    def test_message_hash_length(self, model):
        result = model.compute({})
        assert len(result["message_hash"]) == 64

    def test_one_bad_witness_fails(self, model):
        from science.shahida_testimony_verification.shahida_testimony_verification import ShahidaTestimonyVerification as S
        m = S()
        good_sig2 = m._sign("witness_two_secret", "msg")
        result = m.compute({"message": "msg", "sig1": "bad" * 20, "sig2": good_sig2})
        assert result["testimony_valid"] is False

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

#!/usr/bin/env python3
"""Tests for BayahCryptographicPledge (QSM-246)."""
import pytest
from science.bayah_cryptographic_pledge.bayah_cryptographic_pledge import BayahCryptographicPledge


class TestBayahCryptographicPledge:

    @pytest.fixture
    def model(self):
        return BayahCryptographicPledge()

    def test_initialization(self, model):
        assert model.model_id == "QSM-246"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("SHA" in s or "hash" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"pledge_message": "I pledge", "salt": "abc"})
        for key in ("commitment_hash", "hash_length", "binding_strength",
                    "hiding_strength", "bayah_score"):
            assert key in result

    def test_sha256_hash_length(self, model):
        result = model.compute({"pledge_message": "test pledge", "salt": "salt1"})
        assert len(result["commitment_hash"]) == 64

    def test_binding_strength_one(self, model):
        result = model.compute({"pledge_message": "test", "salt": "s"})
        assert result["binding_strength"] == 1.0

    def test_bayah_score_one(self, model):
        result = model.compute({"pledge_message": "test", "salt": "s"})
        assert result["bayah_score"] == 1.0

    def test_different_messages_different_hashes(self, model):
        r1 = model.compute({"pledge_message": "pledge A", "salt": "same_salt"})
        r2 = model.compute({"pledge_message": "pledge B", "salt": "same_salt"})
        assert r1["commitment_hash"] != r2["commitment_hash"]

    def test_different_salts_different_hashes(self, model):
        r1 = model.compute({"pledge_message": "same pledge", "salt": "salt_1"})
        r2 = model.compute({"pledge_message": "same pledge", "salt": "salt_2"})
        assert r1["commitment_hash"] != r2["commitment_hash"]

    def test_deterministic(self, model):
        r1 = model.compute({"pledge_message": "pledge", "salt": "mysalt"})
        r2 = model.compute({"pledge_message": "pledge", "salt": "mysalt"})
        assert r1["commitment_hash"] == r2["commitment_hash"]

    def test_islamic_source(self, model):
        assert "48:10" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)

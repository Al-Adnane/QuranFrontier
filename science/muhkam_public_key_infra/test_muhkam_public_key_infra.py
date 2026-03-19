#!/usr/bin/env python3
"""Tests for MuhkamPublicKeyInfra (QSM-684)."""
import pytest
from science.muhkam_public_key_infra.muhkam_public_key_infra import MuhkamPublicKeyInfra


class TestMuhkamPublicKeyInfra:

    @pytest.fixture
    def model(self):
        return MuhkamPublicKeyInfra()

    def test_initialization(self, model):
        assert model.model_id == "QSM-684"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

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
        for key in ("n", "public_key_e", "private_key_d", "encryption_valid"):
            assert key in result

    def test_rsa_decrypt_correct(self, model):
        result = model.compute({"p": 61, "q": 53, "e": 17, "message": 42})
        assert result["encryption_valid"] is True
        assert result["decrypted"] == 42

    def test_n_is_product(self, model):
        result = model.compute({"p": 61, "q": 53})
        assert result["n"] == 61 * 53

    def test_different_message_different_cipher(self, model):
        r1 = model.compute({"p": 61, "q": 53, "e": 17, "message": 42})
        r2 = model.compute({"p": 61, "q": 53, "e": 17, "message": 100})
        assert r1["ciphertext"] != r2["ciphertext"]

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0

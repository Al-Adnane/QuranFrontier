#!/usr/bin/env python3
"""Tests for SijillBlockchainLedger (QSM-686)."""
import pytest
from science.sijill_blockchain_ledger.sijill_blockchain_ledger import SijillBlockchainLedger


class TestSijillBlockchainLedger:

    @pytest.fixture
    def model(self):
        return SijillBlockchainLedger()

    def test_initialization(self, model):
        assert model.model_id == "QSM-686"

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
        for key in ("chain_hashes", "chain_valid", "chain_length", "forgery_prob"):
            assert key in result

    def test_valid_chain(self, model):
        result = model.compute({"deeds": ["a", "b", "c"]})
        assert result["chain_valid"] is True

    def test_tamper_detected(self, model):
        result = model.compute({"deeds": ["a", "b", "c"], "tamper_idx": 1})
        assert result["chain_valid"] is False

    def test_chain_length(self, model):
        result = model.compute({"deeds": ["x", "y"]})
        assert result["chain_length"] == 2

    def test_forgery_prob_tiny(self, model):
        result = model.compute({})
        assert result["forgery_prob"] < 1e-70

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0

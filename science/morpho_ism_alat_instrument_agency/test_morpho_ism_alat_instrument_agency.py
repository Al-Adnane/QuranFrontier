#!/usr/bin/env python3
"""Tests for MorphoIsmAlatInstrumentAgency (QSM-774)."""
import pytest
from science.morpho_ism_alat_instrument_agency.morpho_ism_alat_instrument_agency import (
    MorphoIsmAlatInstrumentAgency,
)


class TestMorphoIsmAlatInstrumentAgency:

    @pytest.fixture
    def model(self):
        return MorphoIsmAlatInstrumentAgency()

    def test_initialization(self, model):
        assert model.model_id == "QSM-774"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "سيبويه" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"root": "k-t-b", "instrument_wazn": "mifal", "action": "write"})
        for key in ("instrument_name", "causal_position", "ergonomic_efficiency", "agent_required"):
            assert key in result

    def test_causal_position_always_two(self, model):
        for wazn in ("mifal", "mifala", "mifaal"):
            result = model.compute({"root": "k-t-b", "instrument_wazn": wazn, "action": "write"})
            assert result["causal_position"] == 2

    def test_agent_always_required(self, model):
        for wazn in ("mifal", "mifala", "mifaal"):
            result = model.compute({"root": "k-t-b", "instrument_wazn": wazn, "action": "cut"})
            assert result["agent_required"] is True

    def test_mifaal_efficiency(self, model):
        result = model.compute({"root": "k-t-b", "instrument_wazn": "mifaal", "action": "write"})
        assert result["ergonomic_efficiency"] == 0.9

    def test_mifala_efficiency(self, model):
        result = model.compute({"root": "k-t-b", "instrument_wazn": "mifala", "action": "write"})
        assert result["ergonomic_efficiency"] == 0.7

    def test_mifal_efficiency(self, model):
        result = model.compute({"root": "k-t-b", "instrument_wazn": "mifal", "action": "write"})
        assert result["ergonomic_efficiency"] == 0.5

    def test_efficiency_ordering(self, model):
        mifal = model.compute({"root": "x", "instrument_wazn": "mifal", "action": "x"})["ergonomic_efficiency"]
        mifala = model.compute({"root": "x", "instrument_wazn": "mifala", "action": "x"})["ergonomic_efficiency"]
        mifaal = model.compute({"root": "x", "instrument_wazn": "mifaal", "action": "x"})["ergonomic_efficiency"]
        assert mifal < mifala < mifaal

    def test_invalid_wazn_defaults(self, model):
        result = model.compute({"root": "x", "instrument_wazn": "invalid", "action": "x"})
        assert result["ergonomic_efficiency"] == 0.5

    def test_verify(self, model):
        assert model.verify()["valid"] is True

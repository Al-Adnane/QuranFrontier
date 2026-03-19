#!/usr/bin/env python3
"""Tests for SafwPurificationFilter (QSM-555)."""
import pytest
from science.safw_purification_filter.safw_purification_filter import SafwPurificationFilter


class TestSafwPurificationFilter:

    @pytest.fixture
    def model(self):
        return SafwPurificationFilter()

    def test_initialization(self, model):
        assert model.model_id == "QSM-555"
        assert model.name is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        assert len(model.get_key_equations()) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        r = model.compute({})
        for k in ("snr_in", "snr_out", "purity_ratio", "safw_score", "bandwidth_efficiency"):
            assert k in r

    def test_snr_improves_with_narrow_filter(self, model):
        r = model.compute({
            "signal_power": 1.0, "noise_power": 1.0,
            "f_signal": 1.0, "f_noise": 10.0, "f_cutoff": 1.0
        })
        assert r["snr_out"] >= r["snr_in"]

    def test_purity_ratio_range(self, model):
        r = model.compute({})
        assert 0.0 <= r["purity_ratio"] <= 1.0

    def test_safw_score_range(self, model):
        r = model.compute({})
        assert 0.0 <= r["safw_score"] <= 1.0

    def test_bandwidth_efficiency(self, model):
        r = model.compute({"f_signal": 2.0, "f_cutoff": 1.0})
        assert r["bandwidth_efficiency"] == pytest.approx(0.5)

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

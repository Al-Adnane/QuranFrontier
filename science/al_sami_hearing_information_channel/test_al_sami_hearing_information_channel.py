#!/usr/bin/env python3
"""Tests for AlSamiHearingInformationChannel (QSM-533)."""
import math
import pytest
from science.al_sami_hearing_information_channel.al_sami_hearing_information_channel import (
    AlSamiHearingInformationChannel,
)


class TestAlSamiHearingInformationChannel:

    @pytest.fixture
    def model(self):
        return AlSamiHearingInformationChannel()

    def test_initialization(self, model):
        assert model.model_id == "QSM-533"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures_count(self, model):
        assert len(model.get_mathematical_structures()) >= 3

    def test_key_equations_count(self, model):
        assert len(model.get_key_equations()) >= 2

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"bandwidth_hz": 1e6, "signal_power": 1.0, "noise_density": 1e-6})
        for key in ("capacity_bits_per_s", "capacity_infinite_bw", "snr", "capacity_ratio"):
            assert key in result

    def test_capacity_positive(self, model):
        result = model.compute({"bandwidth_hz": 1e6, "signal_power": 1.0, "noise_density": 1e-6})
        assert result["capacity_bits_per_s"] > 0

    def test_wider_bandwidth_higher_capacity(self, model):
        r1 = model.compute({"bandwidth_hz": 1e3, "signal_power": 1.0, "noise_density": 1e-6})
        r2 = model.compute({"bandwidth_hz": 1e6, "signal_power": 1.0, "noise_density": 1e-6})
        assert r2["capacity_bits_per_s"] > r1["capacity_bits_per_s"]

    def test_infinite_bw_limit_formula(self, model):
        result = model.compute({"bandwidth_hz": 1e6, "signal_power": 2.0, "noise_density": 1e-6})
        expected = (2.0 / 1e-6) * math.log2(math.e)
        assert abs(result["capacity_infinite_bw"] - expected) < 1.0

    def test_snr_positive(self, model):
        result = model.compute({"bandwidth_hz": 1e4, "signal_power": 5.0, "noise_density": 1e-4})
        assert result["snr"] > 0

    def test_higher_signal_higher_capacity(self, model):
        r1 = model.compute({"bandwidth_hz": 1e6, "signal_power": 1.0, "noise_density": 1e-6})
        r2 = model.compute({"bandwidth_hz": 1e6, "signal_power": 10.0, "noise_density": 1e-6})
        assert r2["capacity_bits_per_s"] > r1["capacity_bits_per_s"]

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["capacity_bits_per_s"] > 0

    def test_verify_passes(self, model):
        assert model.verify()["valid"] is True

    def test_verify_model_id(self, model):
        assert model.verify()["model_id"] == "QSM-533"

    def test_verify_checks_non_empty(self, model):
        assert len(model.verify()["checks"]) > 0

#!/usr/bin/env python3
"""Tests for Wahi Revelation Information Channel (QSM-076)."""

import pytest
import math
from science.wahi_revelation_information_channel.wahi_revelation_information_channel import WahiRevelationInformationChannel


class TestWahiRevelationInformationChannel:

    @pytest.fixture
    def model(self):
        return WahiRevelationInformationChannel()

    def test_initialization(self, model):
        assert model.model_id == "QSM-076"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert isinstance(structures, list)
        assert len(structures) > 0

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert isinstance(equations, list)
        assert len(equations) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"signal_power": 1.0, "noise_power": 0.1, "bandwidth": 1.0})
        assert "channel_capacity" in result
        assert "transmission_rate" in result
        assert "error_probability" in result
        assert "divine_fidelity" in result

    def test_shannon_hartley_formula(self, model):
        # C = B*log2(1+SNR); SNR=1, B=1 -> C = 1.0 bits/s
        result = model.compute({"signal_power": 1.0, "noise_power": 1.0, "bandwidth": 1.0})
        assert abs(result["channel_capacity"] - 1.0) < 1e-4

    def test_higher_snr_higher_capacity(self, model):
        r_low = model.compute({"signal_power": 1.0, "noise_power": 1.0, "bandwidth": 1.0})
        r_high = model.compute({"signal_power": 100.0, "noise_power": 1.0, "bandwidth": 1.0})
        assert r_high["channel_capacity"] > r_low["channel_capacity"]

    def test_near_zero_noise_divine_fidelity(self, model):
        result = model.compute({"signal_power": 1.0, "noise_power": 1e-9, "bandwidth": 1.0})
        assert result["divine_fidelity"] > 0.9999

    def test_error_probability_range(self, model):
        result = model.compute({"signal_power": 1.0, "noise_power": 0.1, "bandwidth": 1.0})
        assert 0.0 <= result["error_probability"] <= 1.0

    def test_divine_fidelity_range(self, model):
        result = model.compute({"signal_power": 2.0, "noise_power": 0.5, "bandwidth": 2.0})
        assert 0.0 <= result["divine_fidelity"] <= 1.0

    def test_verse_reference(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "42:51" in result["verse_reference"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert len(result["checks"]) > 0

    def test_compute_empty_inputs(self, model):
        result = model.compute({})
        assert "channel_capacity" in result

    def test_bandwidth_scales_capacity(self, model):
        r1 = model.compute({"signal_power": 1.0, "noise_power": 1.0, "bandwidth": 1.0})
        r2 = model.compute({"signal_power": 1.0, "noise_power": 1.0, "bandwidth": 2.0})
        assert abs(r2["channel_capacity"] - 2 * r1["channel_capacity"]) < 1e-4

    def test_islamic_source_present(self, model):
        result = model.compute({})
        assert "islamic_source" in result
        assert "42:51" in result["islamic_source"]

    def test_transmission_rate_le_capacity(self, model):
        result = model.compute({"signal_power": 5.0, "noise_power": 0.5, "bandwidth": 3.0})
        assert result["transmission_rate"] <= result["channel_capacity"] + 1e-6

#!/usr/bin/env python3
"""Tests for JibreeelRevelationChannel (QSM-649)."""
import pytest
from science.jibreel_revelation_channel.jibreel_revelation_channel import JibreeelRevelationChannel


class TestJibreeelRevelationChannel:

    @pytest.fixture
    def model(self):
        return JibreeelRevelationChannel()

    def test_initialization(self, model):
        assert model.model_id == "QSM-649"
        assert model.name is not None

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
        for key in ("capacity_bits_per_use", "zero_error_capacity", "is_perfect_channel"):
            assert key in result

    def test_perfect_channel_capacity_1(self, model):
        C = model.bsc_capacity(0.0)
        assert abs(C - 1.0) < 1e-10

    def test_capacity_decreases_with_noise(self, model):
        C1 = model.bsc_capacity(0.01)
        C2 = model.bsc_capacity(0.1)
        assert C1 > C2

    def test_binary_entropy_range(self, model):
        H = model.binary_entropy(0.3)
        assert 0 <= H <= 1.0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

#!/usr/bin/env python3
"""Tests for AlMuakhkhirDelayOperator (QSM-605)."""
import math
import pytest
from science.al_muakhkhir_delay_operator.al_muakhkhir_delay_operator import AlMuakhkhirDelayOperator


class TestAlMuakhkhirDelayOperator:

    @pytest.fixture
    def model(self):
        return AlMuakhkhirDelayOperator()

    def test_initialization(self, model):
        assert model.model_id == "QSM-605"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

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
        result = model.compute({"tau": 1.0, "omega": 1.0})
        for key in ("tau", "magnitude", "phase_shift", "group_delay", "delayed_signal"):
            assert key in result

    def test_unit_magnitude(self, model):
        result = model.compute({"tau": 3.0, "omega": 5.0})
        assert abs(result["magnitude"] - 1.0) < 1e-10

    def test_phase_shift_formula(self, model):
        result = model.compute({"tau": 2.0, "omega": 3.0})
        assert abs(result["phase_shift"] - (-6.0)) < 1e-10

    def test_group_delay_equals_tau(self, model):
        result = model.compute({"tau": 4.0})
        assert abs(result["group_delay"] - 4.0) < 1e-10

    def test_signal_delay_by_1(self, model):
        result = model.compute({"tau": 1.0, "signal": [1.0, 2.0, 3.0, 4.0, 5.0], "dt": 1.0})
        assert result["delayed_signal"][0] == 0.0
        assert result["delayed_signal"][1] == 1.0

    def test_zero_delay_no_shift(self, model):
        result = model.compute({"tau": 0.0, "signal": [1.0, 2.0, 3.0], "dt": 1.0})
        assert result["delayed_signal"][0] == 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

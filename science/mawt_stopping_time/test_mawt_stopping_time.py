#!/usr/bin/env python3
"""Tests for MawtStoppingTime (QSM-575)."""
import math
import pytest
from science.mawt_stopping_time.mawt_stopping_time import MawtStoppingTime


class TestMawtStoppingTime:

    @pytest.fixture
    def model(self):
        return MawtStoppingTime()

    def test_initialization(self, model):
        assert model.model_id == "QSM-575"
        assert model.name is not None
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("tau" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("expected_ajal", "survival_prob", "tau_star", "snell_value", "hazard_rate"):
            assert key in result

    def test_expected_ajal_positive(self, model):
        result = model.compute({"lambda_rate": 0.1})
        assert result["expected_ajal"] > 0

    def test_expected_ajal_formula(self, model):
        result = model.compute({"lambda_rate": 0.2})
        assert abs(result["expected_ajal"] - 5.0) < 1e-9

    def test_survival_in_range(self, model):
        result = model.compute({"lambda_rate": 0.1, "t_eval": 5.0})
        assert 0.0 <= result["survival_prob"] <= 1.0

    def test_higher_hazard_lower_expected(self, model):
        r1 = model.compute({"lambda_rate": 0.1})
        r2 = model.compute({"lambda_rate": 0.5})
        assert r2["expected_ajal"] < r1["expected_ajal"]

    def test_tau_star_correct(self, model):
        path = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
        result = model.compute({"threshold": 0.8, "value_path": path})
        assert result["tau_star"] == 4

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

#!/usr/bin/env python3
"""Tests for AsbabQitalHaramMonthException (QSM-757)."""
import pytest
from science.asbab_qital_haram_month_exception.asbab_qital_haram_month_exception import (
    AsbabQitalHaramMonthException,
)


class TestAsbabQitalHaramMonthException:

    @pytest.fixture
    def model(self):
        return AsbabQitalHaramMonthException()

    def test_initialization(self, model):
        assert model.model_id == "QSM-757"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "البقرة" in model.islamic_source

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_required_keys(self, model):
        result = model.compute({"month": "rajab", "attack_type": "offensive"})
        for key in ("permitted", "deontic_status", "severity_sin", "greater_evil"):
            assert key in result

    def test_offensive_haram_month_forbidden(self, model):
        result = model.compute({"month": "rajab", "attack_type": "offensive",
                                "prior_aggression": False})
        assert result["permitted"] is False
        assert result["deontic_status"] == "FORB"

    def test_deontic_status_valid_values(self, model):
        result = model.compute({"month": "rajab", "attack_type": "offensive"})
        assert result["deontic_status"] in ("OBL", "PERM", "FORB")

    def test_prior_aggression_permits_response(self, model):
        result = model.compute({"month": "rajab", "attack_type": "offensive",
                                "prior_aggression": True})
        assert result["permitted"] is True

    def test_normal_month_permitted(self, model):
        result = model.compute({"month": "ramadan", "attack_type": "offensive",
                                "prior_aggression": False})
        assert result["permitted"] is True

    def test_rajab_is_haram_month(self, model):
        result = model.compute({"month": "rajab", "attack_type": "offensive",
                                "prior_aggression": False})
        assert result["severity_sin"] == 0.8

    def test_fitna_greater_evil_with_aggression(self, model):
        r_aggression = model.compute({"month": "rajab", "attack_type": "offensive",
                                      "prior_aggression": True})
        r_no_aggression = model.compute({"month": "rajab", "attack_type": "offensive",
                                         "prior_aggression": False})
        assert r_aggression["greater_evil"] > r_no_aggression["greater_evil"]

    def test_severity_sin_range(self, model):
        result = model.compute({"month": "rajab", "attack_type": "defensive"})
        assert 0.0 <= result["severity_sin"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

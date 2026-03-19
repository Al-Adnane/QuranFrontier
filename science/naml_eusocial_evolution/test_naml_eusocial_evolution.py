#!/usr/bin/env python3
"""Tests for NamlEusocialEvolution (QSM-672)."""
import pytest
from science.naml_eusocial_evolution.naml_eusocial_evolution import NamlEusocialEvolution


class TestNamlEusocialEvolution:

    @pytest.fixture
    def model(self):
        return NamlEusocialEvolution()

    def test_initialization(self, model):
        assert model.model_id == "QSM-672"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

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
        for key in ("hamiltons_condition", "net_benefit", "altruism_favoured"):
            assert key in result

    def test_hamilton_satisfied(self, model):
        result = model.compute({"relatedness": 0.75, "benefit": 2.0, "cost": 1.0})
        assert result["hamiltons_condition"] is True

    def test_hamilton_not_satisfied(self, model):
        result = model.compute({"relatedness": 0.1, "benefit": 1.0, "cost": 2.0})
        assert result["hamiltons_condition"] is False

    def test_net_benefit_sign(self, model):
        result = model.compute({"relatedness": 0.75, "benefit": 2.0, "cost": 1.0})
        assert result["net_benefit"] > 0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0

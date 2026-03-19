#!/usr/bin/env python3
"""Tests for AlTalaqContractTermination (QSM-365)."""
import pytest
from science.al_talaq_contract_termination.al_talaq_contract_termination import AlTalaqContractTermination


class TestAlTalaqContractTermination:

    @pytest.fixture
    def model(self):
        return AlTalaqContractTermination()

    def test_initialization(self, model):
        assert model.model_id == "QSM-365"
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert any("reconciliation" in e for e in eqs)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("expected_value", "reconciliation_prob", "optimal_waiting", "talaq_score"):
            assert key in result

    def test_zero_waiting_no_reconciliation(self, model):
        result = model.compute({
            "contract_value": 100.0,
            "termination_cost": 30.0,
            "waiting_periods": 0,
            "reconsideration_prob": 0.5,
        })
        assert result["reconciliation_prob"] == 0.0

    def test_more_periods_higher_reconciliation(self, model):
        r1 = model.compute({"waiting_periods": 1, "reconsideration_prob": 0.3})
        r5 = model.compute({"waiting_periods": 5, "reconsideration_prob": 0.3})
        assert r5["reconciliation_prob"] > r1["reconciliation_prob"]

    def test_talaq_score_positive(self, model):
        result = model.compute({"contract_value": 100.0, "termination_cost": 10.0})
        assert result["talaq_score"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-365"

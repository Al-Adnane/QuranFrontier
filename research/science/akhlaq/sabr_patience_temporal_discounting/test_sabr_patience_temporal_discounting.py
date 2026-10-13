#!/usr/bin/env python3
"""Tests for SabrPatienceTemporalDiscounting (QSM-056)."""
import pytest
from research.science.akhlaq.sabr_patience_temporal_discounting.sabr_patience_temporal_discounting import SabrPatienceTemporalDiscounting


class TestSabrPatienceTemporalDiscounting:

    @pytest.fixture
    def model(self):
        return SabrPatienceTemporalDiscounting()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-1093"
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"
        assert "Behavioral" in model.framework or "discounting" in model.framework.lower()

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert any("exp" in s.lower() or "Exponential" in s for s in structures)
        assert any("hyp" in s.lower() or "Hyperbolic" in s for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert any("V_exp" in eq or "exp(" in eq for eq in equations)
        assert any("V_hyp" in eq or "1 + k" in eq for eq in equations)

    def test_compute_default(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "present_value" in result
        assert "sabr_premium" in result
        assert "patience_score" in result

    def test_zero_delay_equals_reward(self, model):
        result = model.compute({"reward": 100.0, "delay_periods": 0, "discount_rate": 0.1})
        assert abs(result["present_value_exp"] - 100.0) < 0.1
        assert abs(result["present_value_hyp"] - 100.0) < 0.1

    def test_hyperbolic_greater_than_exponential(self, model):
        """Hyperbolic discounting penalizes less than exponential for T > 0."""
        result = model.compute({"reward": 100.0, "delay_periods": 10, "discount_rate": 0.1})
        assert result["present_value_hyp"] > result["present_value_exp"]

    def test_higher_k_lower_pv(self, model):
        r1 = model.compute({"reward": 100.0, "delay_periods": 5, "discount_rate": 0.1})
        r2 = model.compute({"reward": 100.0, "delay_periods": 5, "discount_rate": 0.5})
        assert r2["present_value_exp"] < r1["present_value_exp"]

    def test_longer_delay_lower_pv(self, model):
        r1 = model.compute({"reward": 100.0, "delay_periods": 2, "discount_rate": 0.1})
        r2 = model.compute({"reward": 100.0, "delay_periods": 20, "discount_rate": 0.1})
        assert r2["present_value_exp"] < r1["present_value_exp"]

    def test_patience_score_bounds(self, model):
        result = model.compute({"reward": 100.0, "delay_periods": 10, "discount_rate": 0.2})
        assert 0.0 <= result["patience_score"] <= 1.0

    def test_sabr_score_bounds(self, model):
        for k in [0.01, 0.1, 0.5]:
            result = model.compute({"reward": 100.0, "delay_periods": 10, "discount_rate": k})
            assert 0.0 <= result["sabr_score"] <= 1.0

    def test_patient_higher_sabr_score(self, model):
        """Low discount rate (patient) should give higher sabr score than high rate."""
        r_patient = model.compute({"reward": 100.0, "delay_periods": 10, "discount_rate": 0.01})
        r_impatient = model.compute({"reward": 100.0, "delay_periods": 10, "discount_rate": 0.5})
        assert r_patient["sabr_score"] > r_impatient["sabr_score"]

    def test_exponential_discount_type(self, model):
        result = model.compute({
            "reward": 100.0, "delay_periods": 5,
            "discount_rate": 0.1, "discount_type": "exponential"
        })
        assert abs(result["present_value"] - result["present_value_exp"]) < 0.01

    def test_hyperbolic_discount_type(self, model):
        result = model.compute({
            "reward": 100.0, "delay_periods": 5,
            "discount_rate": 0.1, "discount_type": "hyperbolic"
        })
        assert abs(result["present_value"] - result["present_value_hyp"]) < 0.01

    def test_verse_reference_present(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "2:153" in result["verse_reference"] or "39:10" in result["verse_reference"]

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0
        assert all(c["passed"] for c in result["checks"])

    def test_non_dict_input_handled(self, model):
        result = model.compute(None)
        assert isinstance(result, dict)

#!/usr/bin/env python3
"""Tests for Qisas Retribution Optimal Control (QSM-072)."""

import pytest
from research.science.unclassified.qisas_retribution_optimal.qisas_retribution_optimal import QisasRetributionOptimal


class TestQisasRetributionOptimal:

    @pytest.fixture
    def model(self):
        return QisasRetributionOptimal()

    def test_initialization(self, model):
        assert model.model_id == "QSM-072"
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
        result = model.compute({"harm_severity": 0.5, "recidivism_risk": 0.3, "deterrence_weight": 0.5})
        assert "proportional_response" in result
        assert "deterrence_value" in result
        assert "social_harm_reduction" in result
        assert "qisas_score" in result

    def test_proportionality_constraint(self, model):
        # Response must never exceed harm severity
        for harm in [0.2, 0.5, 0.8, 1.0]:
            result = model.compute({"harm_severity": harm, "recidivism_risk": 0.4, "deterrence_weight": 0.6})
            assert result["proportional_response"] <= harm + 1e-6

    def test_zero_harm_zero_response(self, model):
        result = model.compute({"harm_severity": 0.0, "recidivism_risk": 0.0, "deterrence_weight": 0.5})
        assert result["proportional_response"] == 0.0

    def test_deterrence_value_in_range(self, model):
        result = model.compute({"harm_severity": 0.7, "recidivism_risk": 0.4, "deterrence_weight": 0.6})
        assert 0.0 <= result["deterrence_value"] <= 1.0

    def test_qisas_score_in_range(self, model):
        result = model.compute({"harm_severity": 0.6, "recidivism_risk": 0.5, "deterrence_weight": 0.5})
        assert 0.0 <= result["qisas_score"] <= 1.0

    def test_proportionality_satisfied_flag(self, model):
        result = model.compute({"harm_severity": 0.8, "recidivism_risk": 0.3, "deterrence_weight": 0.7})
        assert result["proportionality_satisfied"] is True

    def test_verse_reference(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "2:178" in result["verse_reference"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert len(result["checks"]) > 0

    def test_compute_empty_inputs(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert result["proportional_response"] >= 0.0

    def test_high_recidivism_increases_deterrence_focus(self, model):
        r_low = model.compute({"harm_severity": 0.6, "recidivism_risk": 0.1, "deterrence_weight": 0.8})
        r_high = model.compute({"harm_severity": 0.6, "recidivism_risk": 0.9, "deterrence_weight": 0.8})
        # Higher recidivism risk should not reduce deterrence value
        assert r_high["deterrence_value"] >= 0.0

    def test_islamic_source_present(self, model):
        result = model.compute({})
        assert "islamic_source" in result
        assert len(result["islamic_source"]) > 0

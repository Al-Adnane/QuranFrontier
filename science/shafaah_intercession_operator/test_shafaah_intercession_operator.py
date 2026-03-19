#!/usr/bin/env python3
"""Tests for Shafa'ah Intercession Operator (QSM-073)."""

import pytest
from science.shafaah_intercession_operator.shafaah_intercession_operator import ShafaahIntercessionOperator


class TestShafaahIntercessionOperator:

    @pytest.fixture
    def model(self):
        return ShafaahIntercessionOperator()

    def test_initialization(self, model):
        assert model.model_id == "QSM-073"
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
        result = model.compute({"initial_state": [0.5, 0.3, 0.2],
                                "intercession_strength": 0.5, "permission_granted": True})
        assert "transformed_state" in result
        assert "intercession_effect" in result
        assert "net_change" in result

    def test_no_permission_identity(self, model):
        # Without divine permission, operator is identity
        result = model.compute({"initial_state": [0.6, 0.3, 0.1],
                                "intercession_strength": 0.9, "permission_granted": False})
        assert result["net_change"] == 0.0
        init = result["initial_state"]
        trans = result["transformed_state"]
        for a, b in zip(init, trans):
            assert abs(a - b) < 1e-9

    def test_permission_enables_change(self, model):
        result = model.compute({"initial_state": [0.6, 0.3, 0.1],
                                "intercession_strength": 0.8, "permission_granted": True})
        assert result["net_change"] > 0.0

    def test_output_is_probability_vector(self, model):
        result = model.compute({"initial_state": [0.5, 0.3, 0.2],
                                "intercession_strength": 0.6, "permission_granted": True})
        ts = result["transformed_state"]
        assert abs(sum(ts) - 1.0) < 1e-4
        assert all(x >= 0 for x in ts)

    def test_boundedness_satisfied(self, model):
        result = model.compute({"initial_state": [0.4, 0.4, 0.2],
                                "intercession_strength": 0.7, "permission_granted": True})
        assert result["boundedness_satisfied"] is True

    def test_zero_strength_no_change(self, model):
        result = model.compute({"initial_state": [0.5, 0.3, 0.2],
                                "intercession_strength": 0.0, "permission_granted": True})
        assert result["net_change"] == 0.0

    def test_verse_reference(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "2:255" in result["verse_reference"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert len(result["checks"]) > 0

    def test_compute_empty_inputs(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "transformed_state" in result

    def test_intercession_effect_in_range(self, model):
        result = model.compute({"initial_state": [0.7, 0.2, 0.1],
                                "intercession_strength": 0.5, "permission_granted": True})
        assert result["intercession_effect"] >= 0.0

    def test_islamic_source_present(self, model):
        result = model.compute({})
        assert "islamic_source" in result
        assert "2:255" in result["islamic_source"]

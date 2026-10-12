#!/usr/bin/env python3
"""Tests for MithaqCovenantHomotopy (QSM-074)."""
import sys
import os
import pytest
sys.path.insert(0, os.path.dirname(__file__))
from research.science.unclassified.mithaq_covenant_homotopy.mithaq_covenant_homotopy import MithaqCovenantHomotopy


class TestMithaqCovenantHomotopy:

    @pytest.fixture
    def model(self):
        return MithaqCovenantHomotopy()

    def test_initialization(self, model):
        assert model.model_id == "QSM-074"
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
        result = model.compute({"initial_state": [1.0, 0.0], "final_state": [0.0, 1.0],
                                "deformation_steps": 20})
        assert "homotopy_path" in result
        assert "contractibility_score" in result
        assert "covenant_strength" in result
        assert "path_length" in result

    def test_path_endpoints(self, model):
        result = model.compute({"initial_state": [1.0, 0.0], "final_state": [0.0, 1.0],
                                "deformation_steps": 10})
        assert abs(result["path"][0][0] - 1.0) < 1e-9
        assert abs(result["path"][-1][1] - 1.0) < 1e-9

    def test_identical_endpoints_zero_path_length(self, model):
        result = model.compute({"initial_state": [1.0, 1.0], "final_state": [1.0, 1.0],
                                "deformation_steps": 5})
        assert result["path_length"] < 1e-9

    def test_different_states_positive_path_length(self, model):
        result = model.compute({"initial_state": [1.0, 0.0], "final_state": [0.0, 1.0],
                                "deformation_steps": 10})
        assert result["path_length"] > 0

    def test_contractibility_score_range(self, model):
        result = model.compute({"initial_state": [1.0, 0.0], "final_state": [0.0, 1.0],
                                "deformation_steps": 20})
        assert 0 < result["contractibility_score"] <= 1.0

    def test_covenant_strength_range(self, model):
        result = model.compute({"initial_state": [1.0, 0.5], "final_state": [0.8, 0.4],
                                "deformation_steps": 15})
        assert 0.0 <= result["covenant_strength"] <= 1.0

    def test_verify(self, model):
        v = model.verify()
        assert v["valid"] is True
        assert len(v["checks"]) > 0

    def test_verse_reference(self, model):
        result = model.compute({})
        assert "verse_reference" in result
        assert "7:172" in result["verse_reference"]

    def test_legacy_keys_still_work(self, model):
        result = model.compute({"initial": [1.0, 0.0], "final": [0.0, 1.0], "steps": 10})
        assert result["path_length"] > 0
        assert len(result["path"]) == 10

    def test_compute_empty_inputs(self, model):
        result = model.compute({})
        assert "homotopy_path" in result

    def test_islamic_source_present(self, model):
        result = model.compute({})
        assert "islamic_source" in result
        assert "7:172" in result["islamic_source"]


# Legacy standalone functions (preserved for backward compat)
def test_default_compute():
    model = MithaqCovenantHomotopy()
    result = model.compute({"initial": [1.0, 0.0], "final": [0.0, 1.0], "steps": 10})
    assert "path" in result
    assert len(result["path"]) == 10
    assert result["path_length"] > 0
    assert 0.0 <= result["covenant_strength"] <= 1


def test_path_endpoints():
    model = MithaqCovenantHomotopy()
    result = model.compute({"initial": [1.0, 0.0], "final": [0.0, 1.0], "steps": 10})
    assert abs(result["path"][0][0] - 1.0) < 1e-9
    assert abs(result["path"][-1][1] - 1.0) < 1e-9


def test_identical_endpoints():
    model = MithaqCovenantHomotopy()
    result = model.compute({"initial": [1.0, 1.0], "final": [1.0, 1.0], "steps": 5})
    assert result["path_length"] < 1e-9


def test_verify():
    model = MithaqCovenantHomotopy()
    v = model.verify()
    assert v["valid"] is True


def test_mathematical_structures():
    model = MithaqCovenantHomotopy()
    assert len(model.get_mathematical_structures()) >= 3


def test_key_equations():
    model = MithaqCovenantHomotopy()
    assert len(model.get_key_equations()) >= 3


if __name__ == "__main__":
    test_default_compute()
    test_path_endpoints()
    test_identical_endpoints()
    test_verify()
    test_mathematical_structures()
    test_key_equations()
    print("All tests passed for MithaqCovenantHomotopy")

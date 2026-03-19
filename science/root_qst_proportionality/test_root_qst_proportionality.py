#!/usr/bin/env python3
"""Tests for RootQstProportionality (QSM-940)."""
import math
import pytest
from science.root_qst_proportionality.root_qst_proportionality import RootQstProportionality


class TestRootQstProportionality:

    @pytest.fixture
    def model(self):
        return RootQstProportionality()

    # Basic contract
    def test_initialization(self, model):
        assert model.model_id == "QSM-940"
        assert model.name is not None
        assert model.framework is not None

    def test_root_code_set(self, model):
        assert model.root_code is not None
        assert len(model.root_code) in [2, 3, 4]

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("semantic" in s.lower() or "root" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"intensity": 0.5})
        required_keys = ["semantic_density", "root_vitality_score"]
        for key in required_keys:
            assert key in result

    def test_semantic_density_range(self, model):
        result = model.compute({"intensity": 0.5})
        assert 0.0 <= result["semantic_density"] <= 1.0

    def test_root_vitality_score_range(self, model):
        result = model.compute({"intensity": 0.5})
        assert 0.0 <= result["root_vitality_score"] <= 1.0

    def test_intensity_parameter_range(self, model):
        result_low = model.compute({"intensity": 0.0})
        result_high = model.compute({"intensity": 1.0})
        assert isinstance(result_low, dict)
        assert isinstance(result_high, dict)

    def test_occurrence_count_matches(self, model):
        result = model.compute({})
        assert result["occurrences"] == 18

    def test_framework_in_result(self, model):
        result = model.compute({})
        assert "framework" in result
        assert "Cooperative Game Theory" in result["framework"]

    def test_morphological_index_non_negative(self, model):
        result = model.compute({"intensity": 0.7})
        assert result["morphological_index"] >= 0.0

    def test_thematic_strength_range(self, model):
        result = model.compute({"intensity": 0.5})
        assert -1.0 <= result["thematic_strength"] <= 1.0

    # verify()
    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_ROOT_ANALYSIS"

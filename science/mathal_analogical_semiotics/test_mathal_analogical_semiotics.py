#!/usr/bin/env python3
"""Tests for MathalAnalogicalSemiotics (QSM-663)."""
import pytest
from science.mathal_analogical_semiotics.mathal_analogical_semiotics import MathalAnalogicalSemiotics


class TestMathalAnalogicalSemiotics:

    @pytest.fixture
    def model(self):
        return MathalAnalogicalSemiotics()

    def test_initialization(self, model):
        assert model.model_id == "QSM-663"
        assert model.name is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        assert isinstance(model.compute({}), dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"aligned_relations": 4, "total_relations": 6})
        for key in ("analogical_score", "systematicity", "structural_sim"):
            assert key in result

    def test_perfect_analogy(self, model):
        result = model.compute({"aligned_relations": 5, "total_relations": 5, "n_objects": 3})
        assert abs(result["analogical_score"] - 1.0) < 1e-9

    def test_zero_analogy(self, model):
        result = model.compute({"aligned_relations": 0, "total_relations": 5, "n_objects": 3})
        assert abs(result["analogical_distance"] - 1.0) < 1e-9

    def test_analogical_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["analogical_score"] <= 1.0

    def test_structural_sim_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["structural_sim"] <= 1.0

    def test_verify(self, model):
        assert model.verify()["valid"] is True

    def test_verify_checks(self, model):
        assert len(model.verify()["checks"]) > 0

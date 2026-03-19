#!/usr/bin/env python3
"""Tests for UluwTranscendenceDimension (QSM-066)."""
import math
import pytest
from science.uluw_transcendence_dimension.uluw_transcendence_dimension import UluwTranscendenceDimension


class TestUluwTranscendenceDimension:

    @pytest.fixture
    def model(self):
        return UluwTranscendenceDimension()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-066"
        assert model.name == "Uluw Transcendence Dimension"
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert isinstance(structs, list)
        assert len(structs) > 0
        assert any("Hausdorff" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert isinstance(eqs, list)
        assert len(eqs) > 0
        assert any("hausdorff" in eq.lower() or "Hausdorff" in eq for eq in eqs)

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "hausdorff_dimension" in result
        assert "transcendence_gap" in result
        assert "incomparability_score" in result
        assert "uluw_ratio" in result

    def test_hausdorff_positive(self, model):
        result = model.compute({
            "measure_sequence": [1.0, 4.0, 16.0],
            "scales": [1.0, 0.5, 0.25],
        })
        assert result["hausdorff_dimension"] > 0

    def test_2d_set_dimension(self, model):
        result = model.compute({
            "measure_sequence": [1.0, 4.0, 16.0, 64.0],
            "scales": [1.0, 0.5, 0.25, 0.125],
        })
        assert abs(result["hausdorff_dimension"] - 2.0) < 0.05

    def test_1d_set_dimension(self, model):
        result = model.compute({
            "measure_sequence": [1.0, 2.0, 4.0, 8.0],
            "scales": [1.0, 0.5, 0.25, 0.125],
        })
        assert abs(result["hausdorff_dimension"] - 1.0) < 0.05

    def test_infinite_transcendence_gap_default(self, model):
        result = model.compute({})
        assert math.isinf(result["transcendence_gap"])

    def test_incomparability_score_one_default(self, model):
        result = model.compute({})
        assert result["incomparability_score"] == 1.0

    def test_uluw_ratio_infinite_default(self, model):
        result = model.compute({})
        assert math.isinf(result["uluw_ratio"])

    def test_finite_transcendent_dimension(self):
        m = UluwTranscendenceDimension(config={"transcendent_dimension": 10.0})
        result = m.compute({
            "measure_sequence": [1.0, 4.0, 16.0],
            "scales": [1.0, 0.5, 0.25],
        })
        assert result["uluw_ratio"] > 1.0
        assert math.isfinite(result["transcendence_gap"])
        assert 0.0 <= result["incomparability_score"] <= 1.0

    def test_default_input(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True

    def test_verify_checks(self, model):
        result = model.verify()
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source
        assert "2:255" in model.islamic_source or "42" in model.islamic_source

#!/usr/bin/env python3
"""Tests for QiraatAssimilationProgressive (QSM-713)."""
import pytest
from science.qiraat_assimilation_progressive.qiraat_assimilation_progressive import (
    QiraatAssimilationProgressive,
)


class TestQiraatAssimilationProgressive:

    @pytest.fixture
    def model(self):
        return QiraatAssimilationProgressive()

    def test_initialization(self, model):
        assert model.model_id == "QSM-713"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "الإدغام" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("assimilation" in s.lower() for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"segment_1": "t", "segment_2": "d", "assimilation_type": "total"})
        for key in ("output_form", "feature_shared", "assimilation_direction", "phonological_distance"):
            assert key in result

    def test_total_assimilation_geminate(self, model):
        result = model.compute({"segment_1": "t", "segment_2": "d", "assimilation_type": "total"})
        assert result["output_form"] == "dd"

    def test_kabir_assimilation_geminate(self, model):
        result = model.compute({"segment_1": "s", "segment_2": "z", "assimilation_type": "kabir"})
        assert result["output_form"] == "zz"

    def test_identical_segments_distance_zero(self, model):
        result = model.compute({"segment_1": "s", "segment_2": "s", "assimilation_type": "total"})
        assert result["phonological_distance"] == 0.0

    def test_distant_segments_distance_two(self, model):
        result = model.compute({"segment_1": "b", "segment_2": "q", "assimilation_type": "partial"})
        assert result["phonological_distance"] == 2.0

    def test_same_group_distance_one(self, model):
        # b and m are both labial
        result = model.compute({"segment_1": "b", "segment_2": "m", "assimilation_type": "partial"})
        assert result["phonological_distance"] == 1.0

    def test_phonological_distance_non_negative(self, model):
        result = model.compute({"segment_1": "k", "segment_2": "g", "assimilation_type": "saghir"})
        assert result["phonological_distance"] >= 0.0

    def test_output_form_string(self, model):
        result = model.compute({"segment_1": "n", "segment_2": "m", "assimilation_type": "total"})
        assert isinstance(result["output_form"], str)
        assert len(result["output_form"]) > 0

    def test_feature_shared_string(self, model):
        result = model.compute({"segment_1": "t", "segment_2": "d", "assimilation_type": "total"})
        assert isinstance(result["feature_shared"], str)

    def test_assimilation_direction_string(self, model):
        result = model.compute({"segment_1": "t", "segment_2": "d", "assimilation_type": "total"})
        assert isinstance(result["assimilation_direction"], str)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

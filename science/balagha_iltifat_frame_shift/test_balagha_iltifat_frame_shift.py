#!/usr/bin/env python3
"""Tests for BalaghaIltifatFrameShift (QSM-781)."""
import pytest
from science.balagha_iltifat_frame_shift.balagha_iltifat_frame_shift import (
    BalaghaIltifatFrameShift,
)


class TestBalaghaIltifatFrameShift:

    @pytest.fixture
    def model(self):
        return BalaghaIltifatFrameShift()

    def test_initialization(self, model):
        assert model.model_id == "QSM-781"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source_present(self, model):
        assert "الالتفات" in model.islamic_source

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"from_person": "3rd", "to_person": "2nd"})
        for key in ("shift_type", "rhetorical_effect", "intimacy_delta", "cognitive_distance"):
            assert key in result

    def test_third_to_second_positive_intimacy(self, model):
        result = model.compute({"from_person": "3rd", "to_person": "2nd"})
        assert result["intimacy_delta"] > 0

    def test_second_to_third_negative_intimacy(self, model):
        result = model.compute({"from_person": "2nd", "to_person": "3rd"})
        assert result["intimacy_delta"] < 0

    def test_cognitive_distance_range(self, model):
        for person in ("1st", "2nd", "3rd"):
            result = model.compute({"from_person": "3rd", "to_person": person})
            assert 0.0 <= result["cognitive_distance"] <= 1.0

    def test_shift_type_contains_persons(self, model):
        result = model.compute({"from_person": "1st", "to_person": "3rd"})
        assert "1st" in result["shift_type"] or "3rd" in result["shift_type"]

    def test_rhetorical_effect_nonempty(self, model):
        result = model.compute({"from_person": "3rd", "to_person": "2nd"})
        assert bool(result["rhetorical_effect"])

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_invalid_person_defaults(self, model):
        result = model.compute({"from_person": "4th", "to_person": "2nd"})
        assert isinstance(result, dict)

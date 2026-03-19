#!/usr/bin/env python3
"""Tests for the SujoodProstrationGesture module (QSM-081)."""
import pytest
import math
from science.sujood_prostration_gesture.sujood_prostration_gesture import SujoodProstrationGesture


class TestSujoodProstrationGesture:

    @pytest.fixture
    def model(self):
        return SujoodProstrationGesture()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-081"
        assert model.islamic_source is not None
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert isinstance(structs, list)
        assert len(structs) > 0
        assert all(isinstance(s, str) for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert isinstance(eqs, list)
        assert len(eqs) > 0
        assert all(isinstance(e, str) for e in eqs)

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"body_config": {"head_angle": 45.0, "spine_angle": 45.0, "knee_angle": 45.0}})
        assert "geodesic_distance_to_sujood" in result
        assert "joint_angles" in result
        assert "prostration_completeness" in result
        assert "alignment_score" in result

    def test_compute_perfect_sujood(self, model):
        perfect = {"body_config": {"head_angle": 90.0, "spine_angle": 90.0, "knee_angle": 90.0}}
        result = model.compute(perfect)
        assert result["geodesic_distance_to_sujood"] < 1e-9
        assert abs(result["prostration_completeness"] - 1.0) < 1e-6
        assert abs(result["alignment_score"] - 1.0) < 1e-9

    def test_compute_standing_position(self, model):
        standing = {"body_config": {"head_angle": 0.0, "spine_angle": 0.0, "knee_angle": 0.0}}
        result = model.compute(standing)
        assert result["geodesic_distance_to_sujood"] > 0
        assert result["prostration_completeness"] < 1.0
        assert result["alignment_score"] == 0.0

    def test_compute_empty_inputs(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert result["geodesic_distance_to_sujood"] >= 0

    def test_compute_partial_sujood(self, model):
        partial = {"body_config": {"head_angle": 45.0, "spine_angle": 45.0, "knee_angle": 45.0}}
        result = model.compute(partial)
        assert 0.0 < result["alignment_score"] < 1.0
        assert 0.0 < result["prostration_completeness"] < 1.0

    def test_alignment_score_range(self, model):
        for ha, sa, ka in [(0, 0, 0), (45, 45, 45), (90, 90, 90), (120, 120, 120)]:
            result = model.compute({"body_config": {"head_angle": ha, "spine_angle": sa, "knee_angle": ka}})
            assert 0.0 <= result["alignment_score"] <= 1.0

    def test_prostration_completeness_range(self, model):
        for ha, sa, ka in [(0, 0, 0), (45, 45, 45), (90, 90, 90)]:
            result = model.compute({"body_config": {"head_angle": ha, "spine_angle": sa, "knee_angle": ka}})
            assert 0.0 < result["prostration_completeness"] <= 1.0

    def test_geodesic_monotone(self, model):
        """Farther from ideal sujood => larger geodesic distance."""
        near = {"body_config": {"head_angle": 80.0, "spine_angle": 80.0, "knee_angle": 80.0}}
        far = {"body_config": {"head_angle": 10.0, "spine_angle": 10.0, "knee_angle": 10.0}}
        r_near = model.compute(near)
        r_far = model.compute(far)
        assert r_near["geodesic_distance_to_sujood"] < r_far["geodesic_distance_to_sujood"]

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0

    def test_custom_config(self):
        custom = SujoodProstrationGesture(config={"sigma_sq": 1000.0})
        result = custom.compute({"body_config": {"head_angle": 90.0, "spine_angle": 90.0, "knee_angle": 90.0}})
        assert result["prostration_completeness"] > 0.99

    def test_joint_angles_in_output(self, model):
        inputs = {"body_config": {"head_angle": 60.0, "spine_angle": 70.0, "knee_angle": 80.0}}
        result = model.compute(inputs)
        assert result["joint_angles"]["head_angle"] == pytest.approx(60.0)
        assert result["joint_angles"]["spine_angle"] == pytest.approx(70.0)
        assert result["joint_angles"]["knee_angle"] == pytest.approx(80.0)

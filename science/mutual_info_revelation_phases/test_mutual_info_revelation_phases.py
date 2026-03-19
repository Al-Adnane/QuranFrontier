#!/usr/bin/env python3
"""Tests for MutualInfoRevelationPhases (QSM-514)."""
import math
import pytest
from science.mutual_info_revelation_phases.mutual_info_revelation_phases import (
    MutualInfoRevelationPhases,
)


MECCAN = {"covenant": 45, "creation": 67, "judgment": 89, "ethics": 52, "community": 18}
MEDINAN = {"covenant": 123, "creation": 34, "judgment": 56, "ethics": 98, "community": 200}


class TestMutualInfoRevelationPhases:

    @pytest.fixture
    def model(self):
        return MutualInfoRevelationPhases()

    # Initialisation
    def test_model_id(self, model):
        assert model.model_id == "QSM-514"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_name_framework(self, model):
        assert model.name is not None
        assert model.framework is not None

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    def test_topics_count(self, model):
        assert len(model.TOPICS) == 5

    # Descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 4
        assert any("mutual" in s.lower() or "I(X" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 4
        assert any("I(X;Y)" in e for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({"meccan_topics": MECCAN, "medinan_topics": MEDINAN})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"meccan_topics": MECCAN, "medinan_topics": MEDINAN})
        for key in ("meccan_entropy", "medinan_entropy", "joint_entropy",
                    "mutual_information", "nmi", "channel_capacity",
                    "variation_of_info"):
            assert key in result, f"Missing key: {key}"

    def test_mutual_info_nonnegative(self, model):
        result = model.compute({"meccan_topics": MECCAN, "medinan_topics": MEDINAN})
        assert result["mutual_information"] >= 0.0

    def test_mi_bounded_by_entropy(self, model):
        result = model.compute({"meccan_topics": MECCAN, "medinan_topics": MEDINAN})
        h_min = min(result["meccan_entropy"], result["medinan_entropy"])
        assert result["mutual_information"] <= h_min + 1e-6

    def test_nmi_range(self, model):
        result = model.compute({"meccan_topics": MECCAN, "medinan_topics": MEDINAN})
        assert 0.0 <= result["nmi"] <= 1.0 + 1e-6

    def test_entropy_range(self, model):
        result = model.compute({"meccan_topics": MECCAN, "medinan_topics": MEDINAN})
        max_h = math.log2(5)
        assert 0.0 <= result["meccan_entropy"] <= max_h + 0.01
        assert 0.0 <= result["medinan_entropy"] <= max_h + 0.01

    def test_uniform_entropy_maximum(self, model):
        uniform = {t: 100.0 for t in model.TOPICS}
        result = model.compute({"meccan_topics": uniform, "medinan_topics": uniform})
        assert abs(result["meccan_entropy"] - math.log2(5)) < 0.01

    def test_identical_high_correlation_nmi(self, model):
        same = {t: 100.0 for t in model.TOPICS}
        result = model.compute({"meccan_topics": same, "medinan_topics": same,
                                "correlation": 1.0})
        assert result["nmi"] >= 0.99

    def test_variation_of_info_nonneg(self, model):
        result = model.compute({"meccan_topics": MECCAN, "medinan_topics": MEDINAN})
        assert result["variation_of_info"] >= 0.0

    def test_probs_keys(self, model):
        result = model.compute({"meccan_topics": MECCAN, "medinan_topics": MEDINAN})
        for topic in model.TOPICS:
            assert topic in result["meccan_probs"]
            assert topic in result["medinan_probs"]

    def test_probs_sum_to_one(self, model):
        result = model.compute({"meccan_topics": MECCAN, "medinan_topics": MEDINAN})
        assert abs(sum(result["meccan_probs"].values()) - 1.0) < 1e-9
        assert abs(sum(result["medinan_probs"].values()) - 1.0) < 1e-9

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["mutual_information"] >= 0.0

    # verify()
    def test_verify_valid(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-514"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 5

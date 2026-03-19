#!/usr/bin/env python3
"""Tests for MorphoAgencyVerbForms (QSM-512)."""
import math
import pytest
from science.morpho_agency_verb_forms.morpho_agency_verb_forms import MorphoAgencyVerbForms


MECCAN = [450, 120, 35, 180, 55, 20, 40, 80, 5, 30]
MEDINAN = [380, 95, 50, 210, 70, 35, 45, 90, 3, 55]


class TestMorphoAgencyVerbForms:

    @pytest.fixture
    def model(self):
        return MorphoAgencyVerbForms()

    # Initialisation
    def test_model_id(self, model):
        assert model.model_id == "QSM-512"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_name_framework(self, model):
        assert model.name is not None
        assert model.framework is not None

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    # Descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 4
        assert any("entropy" in s.lower() or "H(" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 4
        assert any("KL" in e or "D_KL" in e for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({"meccan_form_counts": MECCAN,
                                "medinan_form_counts": MEDINAN})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"meccan_form_counts": MECCAN,
                                "medinan_form_counts": MEDINAN})
        for key in ("meccan_entropy", "medinan_entropy", "meccan_agency_ratio",
                    "medinan_agency_ratio", "kl_meccan_medinan", "jsd",
                    "dominant_form_meccan", "dominant_form_medinan"):
            assert key in result, f"Missing key: {key}"

    def test_entropy_range(self, model):
        result = model.compute({"meccan_form_counts": MECCAN,
                                "medinan_form_counts": MEDINAN})
        assert 0.0 <= result["meccan_entropy"] <= math.log2(10) + 0.01
        assert 0.0 <= result["medinan_entropy"] <= math.log2(10) + 0.01

    def test_uniform_max_entropy(self, model):
        uniform = [100] * 10
        result = model.compute({"meccan_form_counts": uniform,
                                "medinan_form_counts": uniform})
        assert abs(result["meccan_entropy"] - math.log2(10)) < 0.01

    def test_kl_nonnegative(self, model):
        result = model.compute({"meccan_form_counts": MECCAN,
                                "medinan_form_counts": MEDINAN})
        assert result["kl_meccan_medinan"] >= 0.0

    def test_jsd_range(self, model):
        result = model.compute({"meccan_form_counts": MECCAN,
                                "medinan_form_counts": MEDINAN})
        assert 0.0 <= result["jsd"] <= 1.0

    def test_identical_distributions_zero_kl(self, model):
        counts = [100, 80, 40, 60, 30, 20, 25, 50, 5, 15]
        result = model.compute({"meccan_form_counts": counts,
                                "medinan_form_counts": counts})
        assert result["kl_meccan_medinan"] < 0.01

    def test_agency_ratio_positive(self, model):
        result = model.compute({"meccan_form_counts": MECCAN,
                                "medinan_form_counts": MEDINAN})
        assert result["meccan_agency_ratio"] > 0
        assert result["medinan_agency_ratio"] > 0

    def test_dominant_form_is_string(self, model):
        result = model.compute({"meccan_form_counts": MECCAN,
                                "medinan_form_counts": MEDINAN})
        assert isinstance(result["dominant_form_meccan"], str)
        assert isinstance(result["dominant_form_medinan"], str)

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["meccan_entropy"] > 0

    def test_probs_sum_to_one(self, model):
        result = model.compute({"meccan_form_counts": MECCAN,
                                "medinan_form_counts": MEDINAN})
        assert abs(sum(result["meccan_probs"]) - 1.0) < 1e-9
        assert abs(sum(result["medinan_probs"]) - 1.0) < 1e-9

    # verify()
    def test_verify_valid(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-512"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 5

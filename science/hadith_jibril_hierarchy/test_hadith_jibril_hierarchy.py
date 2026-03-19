#!/usr/bin/env python3
"""Tests for HadithJibrilHierarchy (QSM-449)."""
import pytest
from science.hadith_jibril_hierarchy.hadith_jibril_hierarchy import (
    HadithJibrilHierarchy, ISLAM_PILLARS, IMAN_PILLARS, IHSAN_ASPECTS
)


class TestHadithJibrilHierarchy:

    @pytest.fixture
    def model(self):
        return HadithJibrilHierarchy()

    def test_initialization(self, model):
        assert model.model_id == "QSM-449"
        assert model.name is not None
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("Islam" in s or "Iman" in s or "Ihsan" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"compliance": {k: 0.8 for k in
                                 ISLAM_PILLARS + IMAN_PILLARS + IHSAN_ASPECTS}})
        for key in ("islam_score", "iman_score", "ihsan_score", "overall_level", "jibril_score"):
            assert key in result

    def test_perfect_compliance_level3(self, model):
        perfect = {k: 1.0 for k in ISLAM_PILLARS + IMAN_PILLARS + IHSAN_ASPECTS}
        result = model.compute({"compliance": perfect})
        assert result["overall_level"] == 3
        assert abs(result["jibril_score"] - 1.0) < 1e-9

    def test_zero_compliance_level0(self, model):
        zero = {k: 0.0 for k in ISLAM_PILLARS + IMAN_PILLARS + IHSAN_ASPECTS}
        result = model.compute({"compliance": zero})
        assert result["overall_level"] == 0
        assert result["jibril_score"] == 0.0

    def test_jibril_score_weakest_link(self, model):
        compliance = {k: 1.0 for k in ISLAM_PILLARS + IMAN_PILLARS}
        compliance.update({k: 0.2 for k in IHSAN_ASPECTS})
        result = model.compute({"compliance": compliance})
        assert abs(result["jibril_score"] - result["ihsan_score"]) < 1e-9

    def test_score_ranges(self, model):
        result = model.compute({})
        for key in ("islam_score", "iman_score", "ihsan_score", "jibril_score"):
            assert 0.0 <= result[key] <= 1.0

    def test_five_islam_pillars(self):
        assert len(ISLAM_PILLARS) == 5

    def test_six_iman_pillars(self):
        assert len(IMAN_PILLARS) == 6

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert result["model_id"] == "QSM-449"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

    def test_islamic_source(self, model):
        assert "Jibril" in model.islamic_source or "Muslim" in model.islamic_source

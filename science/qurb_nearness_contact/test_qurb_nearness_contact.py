#!/usr/bin/env python3
"""Tests for QurbNearnessContact (QSM-217)."""
import math
import pytest
from science.qurb_nearness_contact.qurb_nearness_contact import QurbNearnessContact


class TestQurbNearnessContact:

    @pytest.fixture
    def model(self):
        return QurbNearnessContact()

    def test_initialization(self, model):
        assert model.model_id == "QSM-217"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("contact" in s.lower() or "Reeb" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"positions": [[1.0, 0.0, 0.0]], "target": [0.0, 0.0, 0.0]})
        for key in ("min_distance", "mean_distance", "contact_measure", "reeb_flow_rate", "qurb_score"):
            assert key in result

    def test_at_target_contact_is_one(self, model):
        result = model.compute({"positions": [[0.0, 0.0, 0.0]], "target": [0.0, 0.0, 0.0]})
        assert abs(result["contact_measure"] - 1.0) < 1e-9

    def test_qurb_score_range(self, model):
        result = model.compute({})
        assert 0.0 < result["qurb_score"] < 1.0

    def test_near_higher_contact(self, model):
        r_near = model.compute({"positions": [[0.1, 0.0, 0.0]], "target": [0.0, 0.0, 0.0]})
        r_far = model.compute({"positions": [[10.0, 0.0, 0.0]], "target": [0.0, 0.0, 0.0]})
        assert r_near["contact_measure"] > r_far["contact_measure"]

    def test_distances_nonneg(self, model):
        result = model.compute({})
        assert result["min_distance"] >= 0.0
        assert result["mean_distance"] >= 0.0

    def test_min_leq_mean(self, model):
        result = model.compute({})
        assert result["min_distance"] <= result["mean_distance"] + 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True
        assert isinstance(result["checks"], list)

    def test_islamic_source(self, model):
        assert "56:85" in model.islamic_source or "qurb" in model.islamic_source.lower()

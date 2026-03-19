#!/usr/bin/env python3
"""Tests for AlKhafidSubmissionField (QSM-591)."""
import pytest
from science.al_khafid_submission_field.al_khafid_submission_field import AlKhafidSubmissionField


class TestAlKhafidSubmissionField:

    @pytest.fixture
    def model(self):
        return AlKhafidSubmissionField()

    def test_initialization(self, model):
        assert model.model_id == "QSM-591"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_THEORETICAL"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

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
        result = model.compute({"G": 1.0, "M": 1.0, "r": 1.0})
        for key in ("potential", "force", "binding_energy", "field_strength", "r"):
            assert key in result

    def test_potential_negative(self, model):
        result = model.compute({"G": 1.0, "M": 1.0, "r": 1.0})
        assert result["potential"] < 0

    def test_force_positive(self, model):
        result = model.compute({"G": 1.0, "M": 1.0, "r": 1.0})
        assert result["force"] > 0

    def test_inverse_square_law(self, model):
        r1 = model.compute({"r": 1.0})
        r2 = model.compute({"r": 2.0})
        assert abs(r1["force"] / r2["force"] - 4.0) < 1e-10

    def test_potential_increases_with_r(self, model):
        r1 = model.compute({"r": 1.0})
        r2 = model.compute({"r": 2.0})
        assert r2["potential"] > r1["potential"]

    def test_binding_energy_positive(self, model):
        result = model.compute({"r": 1.0})
        assert result["binding_energy"] > 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

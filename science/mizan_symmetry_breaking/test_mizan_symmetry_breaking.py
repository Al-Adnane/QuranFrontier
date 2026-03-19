#!/usr/bin/env python3
"""Tests for MizanSymmetryBreaking (QSM-510)."""
import math
import pytest
from science.mizan_symmetry_breaking.mizan_symmetry_breaking import MizanSymmetryBreaking


class TestMizanSymmetryBreaking:

    @pytest.fixture
    def model(self):
        return MizanSymmetryBreaking()

    # Initialisation
    def test_initialization(self, model):
        assert model.model_id == "QSM-510"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_3_EXPLORATORY"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    # Structural descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({})
        for key in ("vev", "order_parameter", "balance_score",
                    "symmetry_breaking", "mean_field"):
            assert key in result

    def test_vev_positive_default_ssb(self, model):
        # Default a=-1.0, b=0.5 → SSB → v > 0
        result = model.compute({})
        assert result["vev"] > 0

    def test_vev_zero_no_ssb(self, model):
        # a > 0 → no SSB → v = 0
        result = model.compute({"potential_coeff_a": 1.0, "potential_coeff_b": 0.5})
        assert result["vev"] == pytest.approx(0.0)

    def test_vev_formula(self, model):
        a, b = -2.0, 1.0
        expected_vev = math.sqrt(-a / (2.0 * b))
        result = model.compute({"potential_coeff_a": a, "potential_coeff_b": b})
        assert result["vev"] == pytest.approx(expected_vev, rel=1e-9)

    def test_balance_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["balance_score"] <= 1.0

    def test_symmetry_breaking_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["symmetry_breaking"] <= 1.0

    def test_order_parameter_nonneg(self, model):
        result = model.compute({})
        assert result["order_parameter"] >= 0

    def test_mean_field_default(self, model):
        phi = [0.5, 0.8, 1.0, 0.9, 0.7]
        result = model.compute({"phi_field": phi})
        assert result["mean_field"] == pytest.approx(sum(phi) / len(phi), rel=1e-9)

    def test_balance_score_maximum_at_vev(self, model):
        # If field is exactly at VEV, order_parameter = 0, balance_score = 1-tanh(0)=1
        a, b = -1.0, 0.5
        v = math.sqrt(-a / (2.0 * b))
        result = model.compute({
            "phi_field": [v, v, v],
            "potential_coeff_a": a,
            "potential_coeff_b": b,
        })
        assert result["balance_score"] == pytest.approx(1.0, rel=1e-9)

    def test_symmetry_breaking_fraction(self, model):
        result = model.compute({"potential_coeff_a": -3.0, "potential_coeff_b": 1.0})
        expected = 3.0 / (3.0 + 1.0)
        assert result["symmetry_breaking"] == pytest.approx(expected, rel=1e-9)

    # verify()
    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

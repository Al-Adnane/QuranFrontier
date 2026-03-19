#!/usr/bin/env python3
"""Tests for DahrTimeContinuum (QSM-509)."""
import pytest
from science.dahr_time_continuum.dahr_time_continuum import DahrTimeContinuum


class TestDahrTimeContinuum:

    @pytest.fixture
    def model(self):
        return DahrTimeContinuum()

    # Initialisation
    def test_initialization(self, model):
        assert model.model_id == "QSM-509"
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
        for key in ("hausdorff_ratio", "p_adic_measure", "causal_density",
                    "limit_indicator", "dahr_score"):
            assert key in result

    def test_hausdorff_ratio_gt_1_non_constant(self, model):
        result = model.compute({"time_steps": [1.0, 0.5, 0.25, 0.125]})
        assert result["hausdorff_ratio"] > 1.0

    def test_hausdorff_ratio_equal_constant(self, model):
        result = model.compute({"time_steps": [1.0, 1.0, 1.0]})
        assert result["hausdorff_ratio"] == pytest.approx(1.0)

    def test_p_adic_measure_positive(self, model):
        result = model.compute({})
        assert result["p_adic_measure"] > 0

    def test_dahr_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["dahr_score"] < 1.0

    def test_limit_indicator_range(self, model):
        result = model.compute({})
        assert 0.0 < result["limit_indicator"] <= 1.0

    def test_causal_density_positive(self, model):
        result = model.compute({})
        assert result["causal_density"] > 0

    def test_custom_prime(self, model):
        r3 = model.compute({"time_steps": [1.0, 0.5], "p_adic_prime": 3})
        r5 = model.compute({"time_steps": [1.0, 0.5], "p_adic_prime": 5})
        # Higher prime gives smaller p-adic measure (p^0=1 always; p^-1 smaller for larger p)
        assert r3["p_adic_measure"] > r5["p_adic_measure"]

    def test_finer_steps_increase_limit_indicator(self, model):
        r_coarse = model.compute({"time_steps": [1.0, 0.5]})
        r_fine = model.compute({"time_steps": [0.01, 0.001]})
        assert r_fine["limit_indicator"] > r_coarse["limit_indicator"]

    # verify()
    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

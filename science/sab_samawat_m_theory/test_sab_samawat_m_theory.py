#!/usr/bin/env python3
"""Tests for SabSamawatMTheory (QSM-506)."""
import pytest
from science.sab_samawat_m_theory.sab_samawat_m_theory import SabSamawatMTheory


class TestSabSamawatMTheory:

    @pytest.fixture
    def model(self):
        return SabSamawatMTheory()

    # Initialisation
    def test_initialization(self, model):
        assert model.model_id == "QSM-506"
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
        for key in ("n_dimensions", "compactification_volume", "kk_mass_gap",
                    "hierarchy_ratio", "samawat_score"):
            assert key in result

    def test_n_dimensions_eleven(self, model):
        result = model.compute({})
        assert result["n_dimensions"] == 11

    def test_compactification_volume_positive(self, model):
        result = model.compute({})
        assert result["compactification_volume"] > 0

    def test_kk_mass_gap_positive(self, model):
        result = model.compute({})
        assert result["kk_mass_gap"] > 0

    def test_samawat_score_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["samawat_score"] < 1.0

    def test_custom_radii(self, model):
        result = model.compute({"heaven_radii": [2.0, 1.5, 1.0, 0.8, 0.5, 0.3, 0.1]})
        assert result["n_dimensions"] == 11
        assert result["compactification_volume"] > 0

    def test_radii_padded_to_seven(self, model):
        # Fewer than 7 radii should be padded
        result = model.compute({"heaven_radii": [1.0, 0.5]})
        assert result["n_dimensions"] == 11

    def test_radii_truncated_to_seven(self, model):
        # More than 7 radii should be truncated
        result = model.compute({"heaven_radii": [1.0] * 10})
        assert result["n_dimensions"] == 11

    def test_hierarchy_ratio_equal_radii(self, model):
        result = model.compute({"heaven_radii": [1.0] * 7})
        assert result["hierarchy_ratio"] == pytest.approx(1.0)

    # verify()
    def test_verify_passes(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

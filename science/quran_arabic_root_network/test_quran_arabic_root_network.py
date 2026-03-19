#!/usr/bin/env python3
"""Tests for QuranArabicRootNetwork (QSM-511)."""
import pytest
from science.quran_arabic_root_network.quran_arabic_root_network import QuranArabicRootNetwork


SAMPLE_ROOTS = [
    {"root": "ktb", "forms": 10, "occurrences": 81},
    {"root": "nzl", "forms": 9,  "occurrences": 293},
    {"root": "amn", "forms": 8,  "occurrences": 879},
    {"root": "qwl", "forms": 7,  "occurrences": 1722},
    {"root": "slm", "forms": 8,  "occurrences": 140},
]


class TestQuranArabicRootNetwork:

    @pytest.fixture
    def model(self):
        return QuranArabicRootNetwork()

    # Initialisation
    def test_model_id(self, model):
        assert model.model_id == "QSM-511"

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_name_and_framework(self, model):
        assert model.name is not None
        assert model.framework is not None

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    # Descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) >= 4
        assert any("degree" in s.lower() or "P(k)" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) >= 3
        assert any("γ" in e or "gamma" in e.lower() for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model):
        result = model.compute({"roots": SAMPLE_ROOTS})
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model):
        result = model.compute({"roots": SAMPLE_ROOTS})
        for key in ("num_roots", "num_edges", "mean_degree",
                    "power_law_gamma", "mean_clustering",
                    "hub_betweenness", "network_density"):
            assert key in result, f"Missing key: {key}"

    def test_num_roots_correct(self, model):
        result = model.compute({"roots": SAMPLE_ROOTS})
        assert result["num_roots"] == len(SAMPLE_ROOTS)

    def test_mean_degree_positive(self, model):
        result = model.compute({"roots": SAMPLE_ROOTS})
        assert result["mean_degree"] > 0

    def test_network_density_range(self, model):
        result = model.compute({"roots": SAMPLE_ROOTS})
        assert 0.0 <= result["network_density"] <= 1.0

    def test_mean_clustering_range(self, model):
        result = model.compute({"roots": SAMPLE_ROOTS})
        assert 0.0 <= result["mean_clustering"] <= 1.0

    def test_power_law_gamma_plausible(self, model):
        result = model.compute({"roots": SAMPLE_ROOTS})
        assert 0.5 <= result["power_law_gamma"] <= 10.0

    def test_hub_betweenness_is_dict(self, model):
        result = model.compute({"roots": SAMPLE_ROOTS})
        assert isinstance(result["hub_betweenness"], dict)

    def test_default_inputs(self, model):
        result = model.compute({})
        assert result["num_roots"] > 0

    def test_strength_distribution_length(self, model):
        result = model.compute({"roots": SAMPLE_ROOTS})
        assert len(result["strength_distribution"]) == len(SAMPLE_ROOTS)

    def test_more_roots_more_edges(self, model):
        small = model.compute({"roots": SAMPLE_ROOTS[:2]})
        large = model.compute({"roots": SAMPLE_ROOTS})
        assert large["num_edges"] >= small["num_edges"]

    # verify()
    def test_verify_valid(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-511"

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) >= 4

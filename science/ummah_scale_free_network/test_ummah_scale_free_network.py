#!/usr/bin/env python3
"""Tests for UmmahScaleFreeNetwork (QSM-521)."""
import pytest
from science.ummah_scale_free_network.ummah_scale_free_network import UmmahScaleFreeNetwork


class TestUmmahScaleFreeNetwork:

    @pytest.fixture
    def model(self):
        return UmmahScaleFreeNetwork()

    @pytest.fixture
    def default_inputs(self):
        return {
            "n_nodes": 50,
            "m": 2,
            "seed_nodes": 3,
            "hub_names": ["ibrahim", "musa", "isa", "muhammad"],
            "seed": 42,
        }

    # Initialization
    def test_initialization(self, model):
        assert model.model_id == "QSM-521"
        assert model.name is not None
        assert model.framework is not None

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_1_APPLIED"

    def test_islamic_source(self, model):
        assert "Quran" in model.islamic_source

    # Structural descriptors
    def test_mathematical_structures(self, model):
        structs = model.get_mathematical_structures()
        assert len(structs) > 0
        assert any("power" in s.lower() or "k^" in s or "P(k)" in s for s in structs)

    def test_key_equations(self, model):
        eqs = model.get_key_equations()
        assert len(eqs) > 0
        assert any("gamma" in e or "γ" in e for e in eqs)

    # compute() contract
    def test_compute_returns_dict(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert isinstance(result, dict)

    def test_compute_required_keys(self, model, default_inputs):
        result = model.compute(default_inputs)
        for key in ("n_nodes", "n_edges", "power_law_exponent", "mean_degree",
                    "max_degree", "hub_betweenness", "hub_degrees"):
            assert key in result, f"Missing key: {key}"

    def test_n_nodes_correct(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["n_nodes"] == 50

    def test_n_edges_positive(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["n_edges"] > 0

    def test_power_law_exponent_plausible(self, model, default_inputs):
        result = model.compute(default_inputs)
        gamma = result["power_law_exponent"]
        assert 2.0 <= gamma <= 6.0, f"Expected gamma in [2,6], got {gamma}"

    def test_mean_degree_positive(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["mean_degree"] > 0

    def test_max_degree_exceeds_mean(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["max_degree"] >= result["mean_degree"]

    def test_hub_names_in_output(self, model, default_inputs):
        result = model.compute(default_inputs)
        for name in default_inputs["hub_names"]:
            assert name in result["hub_betweenness"]
            assert name in result["hub_degrees"]

    def test_hub_betweenness_non_negative(self, model, default_inputs):
        result = model.compute(default_inputs)
        for name, val in result["hub_betweenness"].items():
            assert val >= 0.0, f"Negative betweenness for {name}: {val}"

    def test_hub_degrees_non_negative(self, model, default_inputs):
        result = model.compute(default_inputs)
        for name, deg in result["hub_degrees"].items():
            assert deg >= 0

    def test_small_world_path_length(self, model, default_inputs):
        result = model.compute(default_inputs)
        assert result["small_world_path_length_approx"] > 0

    def test_degree_distribution_sample(self, model, default_inputs):
        result = model.compute(default_inputs)
        sample = result["degree_distribution_sample"]
        assert isinstance(sample, list)
        assert len(sample) > 0

    def test_larger_network_more_edges(self, model):
        r_small = model.compute({"n_nodes": 30, "m": 2, "seed_nodes": 3, "seed": 1})
        r_large = model.compute({"n_nodes": 80, "m": 2, "seed_nodes": 3, "seed": 1})
        assert r_large["n_edges"] > r_small["n_edges"]

    # verify()
    def test_verify(self, model):
        result = model.verify()
        assert result["valid"] is True

    def test_verify_checks_list(self, model):
        result = model.verify()
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_verify_model_id(self, model):
        result = model.verify()
        assert result["model_id"] == "QSM-521"

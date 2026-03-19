#!/usr/bin/env python3
"""Tests for LawhMahfuzPreservedMemory (QSM-061)."""
import pytest
from science.lawh_mahfuz_preserved_memory.lawh_mahfuz_preserved_memory import LawhMahfuzPreservedMemory


class TestLawhMahfuzPreservedMemory:
    @pytest.fixture
    def model(self):
        return LawhMahfuzPreservedMemory()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-061"
        assert model.name == "Lawh al-Mahfuz Preserved Memory"
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert isinstance(structures, list)
        assert len(structures) > 0
        assert all(isinstance(s, str) for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert isinstance(equations, list)
        assert len(equations) > 0
        assert any("Shannon" in eq for eq in equations)
        assert any("Hamming" in eq or "d_H" in eq for eq in equations)

    def test_compute_basic(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "encoded_message" in result
        assert "error_correction_capacity" in result
        assert "preservation_fidelity" in result
        assert "entropy" in result

    def test_compute_with_message(self, model):
        result = model.compute({"message": [65, 76, 76, 65, 72], "redundancy_level": 4})
        assert isinstance(result["encoded_message"], list)
        assert len(result["encoded_message"]) == 5 + 4  # k + r
        assert result["error_correction_capacity"] >= 1

    def test_compute_empty_dict(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_preservation_fidelity_range(self, model):
        result = model.compute({"message": [1, 2, 3, 4, 5], "redundancy_level": 3})
        fidelity = result["preservation_fidelity"]
        assert 0.0 <= fidelity <= 1.0

    def test_error_correction_capacity_positive(self, model):
        result = model.compute({"message": [10, 20], "redundancy_level": 5})
        assert result["error_correction_capacity"] >= 1

    def test_entropy_non_negative(self, model):
        result = model.compute({"message": [1, 2, 3], "redundancy_level": 2})
        assert result["entropy"] >= 0.0

    def test_entropy_uniform_is_max(self, model):
        # Uniform distribution has higher entropy than peaked distribution
        result_uniform = model.compute({"message": [0, 1, 2, 3, 4, 5, 6, 7], "redundancy_level": 2})
        result_peaked = model.compute({"message": [0, 0, 0, 0, 0, 0, 0, 1], "redundancy_level": 2})
        assert result_uniform["entropy"] > result_peaked["entropy"]

    def test_singleton_bound_in_code_params(self, model):
        result = model.compute({"message": [1, 2, 3, 4], "redundancy_level": 4})
        params = result["code_parameters"]
        # MDS: d_min = n - k + 1
        assert params["d_min"] == params["n"] - params["k"] + 1

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert "valid" in result
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0

    def test_custom_config(self):
        model = LawhMahfuzPreservedMemory(config={"field_size": 16, "symbol_error_rate": 1e-4})
        result = model.compute({"message": [3, 7, 11], "redundancy_level": 2})
        assert isinstance(result, dict)
        assert result["preservation_fidelity"] <= 1.0

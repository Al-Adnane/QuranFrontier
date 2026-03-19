#!/usr/bin/env python3
"""Tests for NoorPropheticLightSheaf (QSM-064)."""
import pytest
from science.noor_prophetic_light_sheaf.noor_prophetic_light_sheaf import NoorPropheticLightSheaf


class TestNoorPropheticLightSheaf:
    @pytest.fixture
    def model(self):
        return NoorPropheticLightSheaf()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-064"
        assert model.name == "Noor Prophetic Light Sheaf"
        assert model.framework is not None

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert isinstance(structures, list)
        assert len(structures) > 0
        assert any("sheaf" in s.lower() or "Sheaf" in s for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert isinstance(equations, list)
        assert len(equations) > 0
        assert any("gluing" in eq.lower() for eq in equations)

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "global_section" in result
        assert "coherence_score" in result
        assert "noor_intensity" in result
        assert "coverage" in result

    def test_global_section_is_dict(self, model):
        result = model.compute({})
        assert isinstance(result["global_section"], dict)
        assert len(result["global_section"]) > 0

    def test_noor_intensity_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["noor_intensity"] <= 1.0

    def test_coverage_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["coverage"] <= 1.0

    def test_coherence_range(self, model):
        result = model.compute({})
        assert 0.0 <= result["coherence_score"] <= 1.0

    def test_uniform_light_gives_max_coherence(self, model):
        uniform_space = [{"point": f"p{i}", "local_light": 0.8} for i in range(5)]
        result = model.compute({"base_space": uniform_space, "gluing_strength": 1.0})
        assert abs(result["coherence_score"] - 1.0) < 1e-9

    def test_full_gluing_preserves_local_light(self, model):
        result = model.compute({
            "base_space": [{"point": "heaven", "local_light": 0.9}],
            "gluing_strength": 1.0
        })
        assert abs(result["global_section"]["heaven"] - 0.9) < 1e-9

    def test_empty_base_space(self, model):
        result = model.compute({"base_space": []})
        assert result["noor_intensity"] == 0.0
        assert result["coverage"] == 0.0
        assert result["global_section"] == {}

    def test_custom_base_space(self, model):
        space = [
            {"point": "east", "local_light": 0.6},
            {"point": "west", "local_light": 0.7},
            {"point": "north", "local_light": 0.8},
        ]
        result = model.compute({"base_space": space, "gluing_strength": 1.0})
        assert "east" in result["global_section"]
        assert "west" in result["global_section"]
        assert "north" in result["global_section"]

    def test_gluing_strength_effect(self, model):
        space = [{"point": "a", "local_light": 1.0}]
        r_high = model.compute({"base_space": space, "gluing_strength": 1.0})
        r_low = model.compute({"base_space": space, "gluing_strength": 0.0})
        # High gluing → closer to local light; low gluing → pulled toward 0.5
        assert r_high["global_section"]["a"] > r_low["global_section"]["a"]

    def test_verify(self, model):
        result = model.verify()
        assert isinstance(result, dict)
        assert "valid" in result
        assert result["valid"] is True
        assert "checks" in result
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert "24:35" in model.islamic_source or "24" in model.islamic_source

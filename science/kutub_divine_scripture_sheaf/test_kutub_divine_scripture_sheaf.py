import pytest
from science.kutub_divine_scripture_sheaf.kutub_divine_scripture_sheaf import KutubDivineScriptureSheaf


class TestKutubDivineScriptureSheaf:
    @pytest.fixture
    def model(self):
        return KutubDivineScriptureSheaf()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-103"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_1_CLASSICAL"

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert all(isinstance(s, str) for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert all(isinstance(e, str) for e in equations)

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "global_coherence" in result
        assert "preservation_score" in result
        assert "confirmation_coefficient" in result
        assert "canonical_section" in result

    def test_global_coherence_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["global_coherence"] <= 1.0

    def test_preservation_score_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["preservation_score"] <= 1.0

    def test_confirmation_coefficient_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["confirmation_coefficient"] <= 1.0

    def test_canonical_section_is_quran(self, model):
        result = model.compute({})
        assert "Quran" in result["canonical_section"]["scripture"]

    def test_all_preserved_coherence(self, model):
        scriptures = [
            {"name": "A", "era": 1.0, "preserved_fraction": 1.0},
            {"name": "B", "era": 2.0, "preserved_fraction": 1.0},
        ]
        result = model.compute({"scriptures": scriptures})
        assert abs(result["global_coherence"] - 1.0) < 1e-5

    def test_h1_obstruction(self, model):
        result = model.compute({})
        expected = round(1.0 - result["global_coherence"], 6)
        assert abs(result["canonical_section"]["h1_obstruction"] - expected) < 1e-5

    def test_restriction_maps_present(self, model):
        result = model.compute({})
        assert isinstance(result["restriction_maps"], list)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 0

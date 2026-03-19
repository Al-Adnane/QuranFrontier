import pytest
from science.rijal_narrator_credibility_network.rijal_narrator_credibility_network import RijalNarratorCredibilityNetwork


class TestRijalNarratorCredibilityNetwork:
    @pytest.fixture
    def model(self):
        return RijalNarratorCredibilityNetwork()

    @pytest.fixture
    def sample_narrators(self):
        return [
            {"id": "n1", "grade": "thiqah", "transmits_to": ["n2"]},
            {"id": "n2", "grade": "thiqah", "transmits_to": ["n3"]},
            {"id": "n3", "grade": "thiqah", "transmits_to": []},
        ]

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-125"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_3_APPLIED"

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert isinstance(structures, list)
        assert any("PageRank" in s or "pagerank" in s.lower() for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert isinstance(equations, list)
        assert any("PageRank" in eq or "π" in eq for eq in equations)

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_with_narrators(self, model, sample_narrators):
        result = model.compute({
            "narrators": sample_narrators,
            "chain": ["n1", "n2", "n3"],
        })
        assert "chain_credibility" in result
        assert "weakest_link" in result
        assert "network_centrality" in result
        assert "hadith_grade_estimate" in result

    def test_all_thiqah_chain_is_sahih(self, model, sample_narrators):
        result = model.compute({
            "narrators": sample_narrators,
            "chain": ["n1", "n2", "n3"],
        })
        assert "Sahih" in result["hadith_grade_estimate"]

    def test_daif_narrator_weakens_chain(self, model):
        thiqah_result = model.compute({
            "narrators": [
                {"id": "a", "grade": "thiqah", "transmits_to": ["b"]},
                {"id": "b", "grade": "thiqah", "transmits_to": []},
            ],
            "chain": ["a", "b"],
        })
        daif_result = model.compute({
            "narrators": [
                {"id": "a", "grade": "thiqah", "transmits_to": ["b"]},
                {"id": "b", "grade": "da'if", "transmits_to": []},
            ],
            "chain": ["a", "b"],
        })
        assert daif_result["chain_credibility"] < thiqah_result["chain_credibility"]

    def test_grade_map_contains_standard_grades(self, model):
        assert "thiqah" in model.GRADE_MAP
        assert "sadduq" in model.GRADE_MAP
        assert "da'if" in model.GRADE_MAP
        assert "mawdu'" in model.GRADE_MAP

    def test_thiqah_credibility_is_one(self, model):
        assert model._get_credibility("thiqah") == 1.0

    def test_mawdu_credibility_is_zero(self, model):
        assert model._get_credibility("mawdu'") == 0.0

    def test_pagerank_scores_sum_to_one(self, model, sample_narrators):
        result = model.compute({
            "narrators": sample_narrators,
            "chain": ["n1", "n2", "n3"],
        })
        pr_sum = sum(result["pagerank_scores"].values())
        assert abs(pr_sum - 1.0) < 0.05

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert "checks" in result
        assert all(c["passed"] for c in result["checks"])

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert "Ibn Hajar" in model.islamic_source or "jarh" in model.islamic_source.lower()

    def test_chain_credibility_range(self, model, sample_narrators):
        result = model.compute({
            "narrators": sample_narrators,
            "chain": ["n1", "n2", "n3"],
        })
        assert 0.0 <= result["chain_credibility"] <= 1.0

    def test_empty_narrators(self, model):
        result = model.compute({"narrators": [], "chain": []})
        assert result["chain_credibility"] == 0.0

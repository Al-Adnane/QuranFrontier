import pytest
from science.qiyas_analogical_reasoning.qiyas_analogical_reasoning import QiyasAnalogicalReasoning


class TestQiyasAnalogicalReasoning:
    @pytest.fixture
    def model(self):
        return QiyasAnalogicalReasoning()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-113"
        assert model.name is not None
        assert model.framework is not None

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
        assert "illah_match" in result
        assert "analogical_confidence" in result
        assert "derived_ruling" in result
        assert "qiyas_strength" in result

    def test_identical_features_jaccard_one(self, model):
        features = ["liquid", "intoxicating", "fermented"]
        result = model.compute({
            "asl": {"case": "khamr", "ruling": "haram", "illah": "intoxicating", "features": features},
            "far_case": {"case": "nabidh", "features": features},
        })
        assert abs(result["jaccard_similarity"] - 1.0) < 1e-9

    def test_disjoint_features_jaccard_zero(self, model):
        result = model.compute({
            "asl": {"case": "A", "ruling": "haram", "illah": "illah_x", "features": ["a", "b"]},
            "far_case": {"case": "B", "features": ["c", "d"]},
        })
        assert abs(result["jaccard_similarity"]) < 1e-9

    def test_qiyas_strength_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["qiyas_strength"] <= 1.0

    def test_illah_present_in_far_case(self, model):
        result = model.compute({
            "asl": {"case": "wine", "ruling": "haram", "illah": "intoxicating",
                    "features": ["liquid", "intoxicating"]},
            "far_case": {"case": "beer", "features": ["liquid", "intoxicating", "bitter"]},
        })
        assert result["illah_match"] > 0.5

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 0

    def test_derived_ruling_contains_base_ruling(self, model):
        result = model.compute({
            "asl": {"case": "wine", "ruling": "haram", "illah": "intoxicating",
                    "features": ["liquid", "intoxicating"]},
            "far_case": {"case": "beer", "features": ["liquid", "intoxicating"]},
        })
        assert "haram" in result["derived_ruling"]

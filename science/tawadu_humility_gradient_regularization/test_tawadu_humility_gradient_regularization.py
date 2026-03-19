import pytest
from science.tawadu_humility_gradient_regularization.tawadu_humility_gradient_regularization import TawaduHumilityGradientRegularization


class TestTawaduHumilityGradientRegularization:
    @pytest.fixture
    def model(self):
        return TawaduHumilityGradientRegularization()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-118"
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
        assert "regularized_update" in result
        assert "humility_penalty" in result
        assert "overconfidence_reduction" in result
        assert "tawadu_score" in result
        assert "learning_stability" in result

    def test_tawadu_score_zero_confidence(self, model):
        result = model.compute({"model_confidence": 0.0, "gradient_norms": [1.0], "tawadu_coefficient": 0.1})
        assert abs(result["tawadu_score"] - 1.0) < 1e-9

    def test_tawadu_score_full_confidence(self, model):
        result = model.compute({"model_confidence": 1.0, "gradient_norms": [1.0], "tawadu_coefficient": 0.1})
        assert abs(result["tawadu_score"] - 0.5) < 1e-9

    def test_tawadu_score_decreases_with_confidence(self, model):
        r_low = model.compute({"model_confidence": 0.2, "gradient_norms": [1.0], "tawadu_coefficient": 0.1})
        r_high = model.compute({"model_confidence": 0.9, "gradient_norms": [1.0], "tawadu_coefficient": 0.1})
        assert r_low["tawadu_score"] > r_high["tawadu_score"]

    def test_learning_stability_bounds(self, model):
        result = model.compute({})
        assert 0.0 < result["learning_stability"] <= 1.0

    def test_humility_penalty_non_negative(self, model):
        result = model.compute({})
        assert result["humility_penalty"] >= 0.0

    def test_overconfidence_reduction_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["overconfidence_reduction"] <= 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 0

    def test_higher_confidence_higher_penalty(self, model):
        r_low = model.compute({"model_confidence": 0.1, "gradient_norms": [1.0, 1.0], "tawadu_coefficient": 1.0})
        r_high = model.compute({"model_confidence": 0.9, "gradient_norms": [1.0, 1.0], "tawadu_coefficient": 1.0})
        assert r_high["overconfidence_reduction"] > r_low["overconfidence_reduction"]

import pytest
from science.haya_modesty_information_filter.haya_modesty_information_filter import HayaModestyInformationFilter


class TestHayaModestyInformationFilter:
    @pytest.fixture
    def model(self):
        return HayaModestyInformationFilter(config={"seed": 42})

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-122"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_3_APPLIED"

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert isinstance(structures, list)
        assert any("differential privacy" in s.lower() or "ε" in s or "epsilon" in s.lower()
                   for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert isinstance(equations, list)
        assert any("laplace" in eq.lower() or "Lap" in eq for eq in equations)

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_with_stream(self, model):
        inputs = {
            "information_stream": [1.0, 2.0, 3.0, 4.0, 5.0],
            "privacy_budget": 1.0,
            "haya_threshold": 10.0,
        }
        result = model.compute(inputs)
        assert "filtered_output" in result
        assert "privacy_loss" in result
        assert "haya_score" in result
        assert "information_preserved" in result
        assert len(result["filtered_output"]) == 5

    def test_haya_score_range(self, model):
        result = model.compute({
            "information_stream": [1.0, 2.0, 3.0],
            "privacy_budget": 1.0,
            "haya_threshold": 5.0,
        })
        assert 0.0 <= result["haya_score"] <= 1.0

    def test_low_epsilon_high_haya(self, model):
        low_eps = model.compute({
            "information_stream": [1.0, 2.0, 3.0],
            "privacy_budget": 0.01,
            "haya_threshold": 100.0,
        })
        high_eps = model.compute({
            "information_stream": [1.0, 2.0, 3.0],
            "privacy_budget": 10.0,
            "haya_threshold": 100.0,
        })
        assert low_eps["haya_score"] > high_eps["haya_score"]

    def test_privacy_loss_equals_epsilon(self, model):
        epsilon = 2.5
        result = model.compute({
            "information_stream": [1.0, 2.0],
            "privacy_budget": epsilon,
            "haya_threshold": 10.0,
        })
        assert abs(result["privacy_loss"] - epsilon) < 1e-6

    def test_threshold_clips_values(self, model):
        result = model.compute({
            "information_stream": [100.0, 200.0, 300.0],
            "privacy_budget": 0.5,
            "haya_threshold": 5.0,
        })
        assert result["threshold_clipped_count"] == 3

    def test_empty_stream(self, model):
        result = model.compute({"information_stream": [], "privacy_budget": 1.0})
        assert result["filtered_output"] == []
        assert result["haya_score"] == 1.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert "checks" in result
        assert all(c["passed"] for c in result["checks"])

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert "haya" in model.islamic_source.lower()
        assert "Bukhari" in model.islamic_source

    def test_information_preserved_range(self, model):
        result = model.compute({
            "information_stream": [1.0, 2.0, 3.0, 4.0],
            "privacy_budget": 1.0,
            "haya_threshold": 10.0,
        })
        assert 0.0 <= result["information_preserved"] <= 1.0

    def test_noise_scale_inversely_proportional_to_epsilon(self, model):
        low = model.compute({
            "information_stream": [1.0, 2.0],
            "privacy_budget": 0.1,
            "haya_threshold": 10.0,
        })
        high = model.compute({
            "information_stream": [1.0, 2.0],
            "privacy_budget": 5.0,
            "haya_threshold": 10.0,
        })
        assert low["noise_scale"] > high["noise_scale"]

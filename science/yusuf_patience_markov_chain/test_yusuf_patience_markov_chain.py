import pytest
from science.yusuf_patience_markov_chain.yusuf_patience_markov_chain import YusufPatienceMarkovChain


class TestYusufPatienceMarkovChain:
    @pytest.fixture
    def model(self):
        return YusufPatienceMarkovChain()

    @pytest.fixture
    def yusuf_trials(self):
        return [
            {"name": "al_jubb", "difficulty": 0.7, "sabr_level": 0.95},
            {"name": "slavery", "difficulty": 0.6, "sabr_level": 0.9},
            {"name": "prison", "difficulty": 0.8, "sabr_level": 0.95},
            {"name": "court", "difficulty": 0.4, "sabr_level": 0.9},
        ]

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-128"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_3_APPLIED"

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert isinstance(structures, list)
        assert any("Markov" in s or "absorb" in s.lower() for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert isinstance(equations, list)
        assert any("fundamental" in eq.lower() or "N = " in eq or "Neumann" in eq for eq in equations)

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_with_trials(self, model, yusuf_trials):
        result = model.compute({
            "trials": yusuf_trials,
            "patience_coefficient": 1.5,
        })
        assert "expected_victory_time" in result
        assert "absorption_probability" in result
        assert "triumph_probability" in result
        assert "yusuf_resilience_score" in result

    def test_expected_victory_time_positive(self, model, yusuf_trials):
        result = model.compute({"trials": yusuf_trials, "patience_coefficient": 1.0})
        assert result["expected_victory_time"] > 0

    def test_absorption_probability_range(self, model, yusuf_trials):
        result = model.compute({"trials": yusuf_trials, "patience_coefficient": 1.0})
        assert 0.0 <= result["absorption_probability"] <= 1.0

    def test_triumph_probability_range(self, model, yusuf_trials):
        result = model.compute({"trials": yusuf_trials, "patience_coefficient": 1.0})
        assert 0.0 <= result["triumph_probability"] <= 1.0

    def test_yusuf_resilience_range(self, model, yusuf_trials):
        result = model.compute({"trials": yusuf_trials, "patience_coefficient": 1.0})
        assert 0.0 <= result["yusuf_resilience_score"] <= 1.0

    def test_high_sabr_shorter_or_equal_expected_time(self, model):
        high_sabr = model.compute({
            "trials": [
                {"name": "t1", "difficulty": 0.6, "sabr_level": 0.95},
                {"name": "t2", "difficulty": 0.7, "sabr_level": 0.95},
            ],
            "patience_coefficient": 1.5,
        })
        low_sabr = model.compute({
            "trials": [
                {"name": "t1", "difficulty": 0.6, "sabr_level": 0.1},
                {"name": "t2", "difficulty": 0.7, "sabr_level": 0.1},
            ],
            "patience_coefficient": 1.5,
        })
        assert high_sabr["expected_victory_time"] <= low_sabr["expected_victory_time"]

    def test_high_sabr_higher_triumph_probability(self, model):
        high_sabr = model.compute({
            "trials": [{"name": "t", "difficulty": 0.5, "sabr_level": 0.95}],
            "patience_coefficient": 1.5,
        })
        low_sabr = model.compute({
            "trials": [{"name": "t", "difficulty": 0.5, "sabr_level": 0.05}],
            "patience_coefficient": 1.5,
        })
        assert high_sabr["triumph_probability"] >= low_sabr["triumph_probability"]

    def test_identity_matrix(self, model):
        I = model._identity(3)
        assert I[0][0] == 1.0
        assert I[0][1] == 0.0
        assert I[1][1] == 1.0
        assert I[2][2] == 1.0

    def test_matrix_multiply(self, model):
        A = [[1.0, 0.0], [0.0, 1.0]]
        B = [[2.0, 3.0], [4.0, 5.0]]
        C = model._matrix_multiply(A, B)
        assert C[0][0] == 2.0
        assert C[0][1] == 3.0
        assert C[1][0] == 4.0

    def test_trial_analysis_present(self, model, yusuf_trials):
        result = model.compute({"trials": yusuf_trials, "patience_coefficient": 1.0})
        assert "trial_analysis" in result
        assert len(result["trial_analysis"]) == len(yusuf_trials)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert "checks" in result
        assert all(c["passed"] for c in result["checks"])

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert "12" in model.islamic_source  # Surah Yusuf is chapter 12

    def test_resilience_grade_assigned(self, model, yusuf_trials):
        result = model.compute({"trials": yusuf_trials, "patience_coefficient": 1.5})
        assert "resilience_grade" in result
        assert len(result["resilience_grade"]) > 0

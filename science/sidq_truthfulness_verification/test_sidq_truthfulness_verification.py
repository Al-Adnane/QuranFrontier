import pytest
from science.sidq_truthfulness_verification.sidq_truthfulness_verification import SidqTruthfulnessVerification


class TestSidqTruthfulnessVerification:
    @pytest.fixture
    def model(self):
        return SidqTruthfulnessVerification()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-121"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_3_APPLIED"

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert isinstance(structures, list)
        assert all(isinstance(s, str) for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert isinstance(equations, list)
        assert any("sidq" in eq.lower() or "score" in eq.lower() for eq in equations)

    def test_compute_basic(self, model):
        result = model.compute({})
        assert isinstance(result, dict)
        assert "verification_results" in result
        assert "sidq_score" in result
        assert "consistency_index" in result
        assert "truth_coherence" in result

    def test_compute_with_statements(self, model):
        inputs = {
            "statements": [
                {"claim": "The sky is blue", "evidence": ["observation"], "consistency": 0.9},
                {"claim": "Water is wet", "evidence": ["experiment", "observation"], "consistency": 0.95},
            ],
            "verification_depth": 3,
        }
        result = model.compute(inputs)
        assert isinstance(result, dict)
        assert result["sidq_score"] >= 0.0
        assert result["sidq_score"] <= 1.0
        assert result["total_statements"] == 2

    def test_compute_high_consistency(self, model):
        inputs = {
            "statements": [
                {"claim": "claim1", "evidence": ["e1", "e2", "e3"], "consistency": 1.0},
                {"claim": "claim2", "evidence": ["e1", "e2", "e3"], "consistency": 1.0},
            ],
            "verification_depth": 1,
        }
        result = model.compute(inputs)
        assert result["sidq_score"] > 0.5
        assert result["consistency_index"] == 1.0

    def test_compute_low_consistency(self, model):
        inputs = {
            "statements": [
                {"claim": "contradictory1", "evidence": [], "consistency": 0.1},
                {"claim": "contradictory2", "evidence": [], "consistency": 0.1},
            ],
            "verification_depth": 3,
        }
        result = model.compute(inputs)
        high_result = model.compute({
            "statements": [
                {"claim": "c1", "evidence": ["e1", "e2"], "consistency": 0.95},
                {"claim": "c2", "evidence": ["e1", "e2"], "consistency": 0.95},
            ],
            "verification_depth": 3,
        })
        assert result["sidq_score"] < high_result["sidq_score"]

    def test_compute_empty_statements(self, model):
        result = model.compute({"statements": [], "verification_depth": 3})
        assert result["sidq_score"] == 0.0
        assert result["total_statements"] == 0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert "checks" in result
        assert len(result["checks"]) > 0
        assert all(c["passed"] for c in result["checks"])

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 10
        assert "33:23" in model.islamic_source or "9:119" in model.islamic_source

    def test_sidq_dimensions(self, model):
        assert len(model.SIDQ_DIMENSIONS) >= 5
        assert "sidq_al_qalb" in model.SIDQ_DIMENSIONS
        assert "sidq_al_lisan" in model.SIDQ_DIMENSIONS

    def test_verification_depth_effect(self, model):
        base_inputs = {
            "statements": [
                {"claim": "c1", "evidence": ["e1"], "consistency": 0.8},
                {"claim": "c2", "evidence": ["e1"], "consistency": 0.8},
            ],
        }
        shallow = model.compute({**base_inputs, "verification_depth": 1})
        deep = model.compute({**base_inputs, "verification_depth": 5})
        # Deep verification with depth penalty should yield <= shallow score
        assert deep["sidq_score"] <= shallow["sidq_score"] + 0.1

    def test_islamic_grade_assigned(self, model):
        result = model.compute({
            "statements": [{"claim": "c", "evidence": ["e1", "e2"], "consistency": 1.0}],
            "verification_depth": 1,
        })
        assert "islamic_grade" in result
        assert len(result["islamic_grade"]) > 0

import pytest
from science.muhasaba_self_accountability_control.muhasaba_self_accountability_control import MuhasabaSelfAccountabilityControl


class TestMuhasabaSelfAccountabilityControl:
    @pytest.fixture
    def model(self):
        return MuhasabaSelfAccountabilityControl()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-123"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_3_APPLIED"

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert isinstance(structures, list)
        assert any("PID" in s or "pid" in s.lower() or "Lyapunov" in s for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert isinstance(equations, list)
        assert any("Kp" in eq or "kp" in eq.lower() for eq in equations)

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_with_inputs(self, model):
        inputs = {
            "target_behavior": 1.0,
            "actual_behavior": [0.3, 0.5, 0.7, 0.8, 0.9],
            "kp": 1.0,
            "ki": 0.1,
            "kd": 0.05,
        }
        result = model.compute(inputs)
        assert "control_output" in result
        assert "error_integral" in result
        assert "moral_stability" in result
        assert "muhasaba_effectiveness" in result

    def test_perfect_behavior_zero_error(self, model):
        result = model.compute({
            "target_behavior": 0.8,
            "actual_behavior": [0.8, 0.8, 0.8, 0.8, 0.8],
            "kp": 1.0,
            "ki": 0.1,
            "kd": 0.05,
        })
        assert result["rms_error"] < 1e-6

    def test_converging_behavior_high_stability(self, model):
        result = model.compute({
            "target_behavior": 1.0,
            "actual_behavior": [0.2, 0.4, 0.6, 0.8, 0.9, 0.95],
            "kp": 1.0,
            "ki": 0.1,
            "kd": 0.05,
        })
        assert result["moral_stability"] > 0.5

    def test_moral_stability_range(self, model):
        result = model.compute({
            "target_behavior": 0.9,
            "actual_behavior": [0.5, 0.6, 0.7],
            "kp": 1.0,
            "ki": 0.1,
            "kd": 0.05,
        })
        assert 0.0 <= result["moral_stability"] <= 1.0

    def test_muhasaba_effectiveness_range(self, model):
        result = model.compute({
            "target_behavior": 1.0,
            "actual_behavior": [0.7, 0.8, 0.9],
            "kp": 1.5,
            "ki": 0.2,
            "kd": 0.1,
        })
        assert 0.0 <= result["muhasaba_effectiveness"] <= 1.0

    def test_lyapunov_analysis_present(self, model):
        result = model.compute({
            "target_behavior": 1.0,
            "actual_behavior": [0.5, 0.6, 0.7, 0.8, 0.9],
            "kp": 1.0,
            "ki": 0.1,
            "kd": 0.05,
        })
        assert "lyapunov_analysis" in result
        lyapunov = result["lyapunov_analysis"]
        assert "stable" in lyapunov

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert "checks" in result
        assert all(c["passed"] for c in result["checks"])

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert "Hasibu" in model.islamic_source or "hasibu" in model.islamic_source.lower()

    def test_pid_gains_recorded(self, model):
        result = model.compute({
            "target_behavior": 0.8,
            "actual_behavior": [0.5, 0.6, 0.7],
            "kp": 2.0,
            "ki": 0.5,
            "kd": 0.1,
        })
        assert "pid_gains" in result
        assert result["pid_gains"]["kp"] == 2.0

    def test_muhasaba_grade_assigned(self, model):
        result = model.compute({
            "target_behavior": 1.0,
            "actual_behavior": [0.95, 0.97, 0.99],
            "kp": 1.0,
            "ki": 0.1,
            "kd": 0.05,
        })
        assert "muhasaba_grade" in result
        assert len(result["muhasaba_grade"]) > 0

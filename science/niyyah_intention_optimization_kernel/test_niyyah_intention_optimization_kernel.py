import pytest
from science.niyyah_intention_optimization_kernel.niyyah_intention_optimization_kernel import NiyyahIntentionOptimizationKernel


class TestNiyyahIntentionOptimizationKernel:
    @pytest.fixture
    def model(self):
        return NiyyahIntentionOptimizationKernel()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-105"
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
        assert "true_value" in result
        assert "reward_multiplier" in result
        assert "niyyah_purity" in result
        assert "action_kernel_output" in result

    def test_pure_ikhlas_kernel_equals_one(self, model):
        result = model.compute({"intention_clarity": 1.0, "sincerity_level": 1.0,
                                 "action": {"type": "salah", "effort": 1.0}})
        assert abs(result["kernel_value"] - 1.0) < 1e-9

    def test_mixed_intention_kernel_less_than_one(self, model):
        result = model.compute({"intention_clarity": 0.5, "sincerity_level": 0.5})
        assert result["kernel_value"] < 1.0

    def test_higher_sincerity_higher_value(self, model):
        r_lo = model.compute({"intention_clarity": 0.3, "sincerity_level": 0.3,
                               "action": {"type": "salah", "effort": 1.0}})
        r_hi = model.compute({"intention_clarity": 0.9, "sincerity_level": 0.9,
                               "action": {"type": "salah", "effort": 1.0}})
        assert r_hi["true_value"] > r_lo["true_value"]

    def test_reward_multiplier_at_least_one(self, model):
        result = model.compute({"intention_clarity": 0.0, "sincerity_level": 0.0})
        assert result["reward_multiplier"] >= 1.0

    def test_niyyah_purity_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["niyyah_purity"] <= 1.0

    def test_is_ikhlas_flag(self, model):
        r_pure = model.compute({"intention_clarity": 1.0, "sincerity_level": 1.0})
        r_impure = model.compute({"intention_clarity": 0.1, "sincerity_level": 0.1})
        assert r_pure["is_ikhlas"] is True
        assert r_impure["is_ikhlas"] is False

    def test_action_types(self, model):
        for action_type in ["salah", "sadaqah", "dhikr", "fasting", "knowledge", "service"]:
            result = model.compute({"action": {"type": action_type, "effort": 1.0},
                                    "intention_clarity": 1.0, "sincerity_level": 1.0})
            assert result["true_value"] > 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 0
        assert "niyyat" in model.islamic_source or "Bukhari" in model.islamic_source

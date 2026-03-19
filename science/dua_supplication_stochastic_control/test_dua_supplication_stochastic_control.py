import pytest
from science.dua_supplication_stochastic_control.dua_supplication_stochastic_control import DuaSupplicationStochasticControl


class TestDuaSupplicationStochasticControl:
    @pytest.fixture
    def model(self):
        return DuaSupplicationStochasticControl()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-106"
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
        assert "response_probability" in result
        assert "expected_response_time" in result
        assert "optimal_persistence" in result
        assert "dua_strength" in result
        assert "tawakkul_amplifier" in result

    def test_divine_promise_minimum_probability(self, model):
        # Quran 40:60 guarantee: always non-zero response probability
        result = model.compute({"sincerity": 0.0, "tawakkul": 0.0, "persistence": 1})
        assert result["response_probability"] >= model.P_MIN

    def test_higher_sincerity_higher_probability(self, model):
        r_lo = model.compute({"sincerity": 0.1, "tawakkul": 0.5, "persistence": 3})
        r_hi = model.compute({"sincerity": 0.9, "tawakkul": 0.5, "persistence": 3})
        assert r_hi["response_probability"] > r_lo["response_probability"]

    def test_response_probability_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["response_probability"] <= 1.0

    def test_expected_response_time_positive(self, model):
        result = model.compute({})
        assert result["expected_response_time"] > 0.0

    def test_tawakkul_amplifier_bounds(self, model):
        r_lo = model.compute({"tawakkul": 0.0})
        r_hi = model.compute({"tawakkul": 1.0})
        assert r_lo["tawakkul_amplifier"] >= 1.0
        assert r_hi["tawakkul_amplifier"] <= model.TAWAKKUL_AMPLIFIER_MAX + 0.001

    def test_more_persistence_higher_dua_strength(self, model):
        r1 = model.compute({"persistence": 1, "sincerity": 0.7, "tawakkul": 0.7})
        r2 = model.compute({"persistence": 10, "sincerity": 0.7, "tawakkul": 0.7})
        assert r2["dua_strength"] > r1["dua_strength"]

    def test_optimal_persistence_positive(self, model):
        result = model.compute({})
        assert result["optimal_persistence"] >= 1

    def test_bellman_value_positive(self, model):
        result = model.compute({"need_urgency": 0.8})
        assert result["bellman_value"] > 0.0

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 0
        assert "40:60" in model.islamic_source or "astajib" in model.islamic_source

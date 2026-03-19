import pytest
from science.sawm_fasting_metabolic_switch.sawm_fasting_metabolic_switch import SawmFastingMetabolicSwitch


class TestSawmFastingMetabolicSwitch:
    @pytest.fixture
    def model(self):
        return SawmFastingMetabolicSwitch()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-101"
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
        assert "energy_source" in result
        assert "switching_probability" in result
        assert "metabolic_efficiency" in result
        assert "spiritual_clarity_index" in result
        assert "circadian_phase" in result

    def test_compute_with_inputs(self, model):
        result = model.compute({"fasting_hours": 20.0, "glucose_level": 3.5})
        assert result["energy_source"] in ("glucose", "ketones")
        assert 0.0 <= result["switching_probability"] <= 1.0
        assert result["metabolic_efficiency"] >= 1.0
        assert result["autophagy_active"] is True

    def test_compute_fed_state(self, model):
        result = model.compute({"fasting_hours": 4.0, "glucose_level": 6.0, "metabolic_state": "fed"})
        assert result["energy_source"] == "glucose"

    def test_compute_fasted_state(self, model):
        result = model.compute({"fasting_hours": 18.0, "glucose_level": 3.8, "metabolic_state": "fasted"})
        assert result["energy_source"] == "ketones"

    def test_switching_probability_at_threshold(self, model):
        result = model.compute({"glucose_level": model.GLUCOSE_THRESHOLD, "fasting_hours": 16.0})
        assert abs(result["switching_probability"] - 0.5) < 0.01

    def test_metabolic_efficiency_bounds(self, model):
        for hours in [0, 8, 16, 24, 48]:
            result = model.compute({"fasting_hours": float(hours)})
            assert 1.0 <= result["metabolic_efficiency"] <= 1.28

    def test_circadian_phase_bounds(self, model):
        import math
        result = model.compute({"fasting_hours": 12.0})
        assert 0.0 <= result["circadian_phase"] <= 2 * math.pi + 0.001

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert isinstance(result["checks"], list)
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 0
        assert "Quran" in model.islamic_source or "Hadith" in model.islamic_source

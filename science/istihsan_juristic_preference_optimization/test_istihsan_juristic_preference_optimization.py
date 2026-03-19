import pytest
from science.istihsan_juristic_preference_optimization.istihsan_juristic_preference_optimization import IstihsanJuristicPreferenceOptimization


class TestIstihsanJuristicPreferenceOptimization:
    @pytest.fixture
    def model(self):
        return IstihsanJuristicPreferenceOptimization()

    @pytest.fixture
    def sample_inputs(self):
        return {
            "qiyas_ruling": {"ruling": "strict_qiyas", "criteria_scores": [0.5, 0.5, 0.5, 0.5, 0.5]},
            "alternative_rulings": [
                {"ruling": "istihsan_option_a", "criteria_scores": [0.8, 0.9, 0.7, 0.8, 0.9]},
                {"ruling": "istihsan_option_b", "criteria_scores": [0.6, 0.7, 0.8, 0.6, 0.7]},
            ],
            "maslaha_weights": [0.3, 0.25, 0.2, 0.15, 0.1],
        }

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-126"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_3_APPLIED"

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert isinstance(structures, list)
        assert any("Pareto" in s or "welfare" in s.lower() for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert isinstance(equations, list)
        assert any("welfare" in eq.lower() or "W(" in eq for eq in equations)

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_with_inputs(self, model, sample_inputs):
        result = model.compute(sample_inputs)
        assert "preferred_ruling" in result
        assert "istihsan_score" in result
        assert "welfare_gain" in result
        assert "deviation_justification" in result

    def test_better_alternative_preferred(self, model):
        result = model.compute({
            "qiyas_ruling": {"ruling": "qiyas", "criteria_scores": [0.4, 0.4, 0.4, 0.4, 0.4]},
            "alternative_rulings": [
                {"ruling": "better_ruling", "criteria_scores": [0.9, 0.9, 0.9, 0.9, 0.9]},
            ],
            "maslaha_weights": [0.2, 0.2, 0.2, 0.2, 0.2],
        })
        assert result["preferred_ruling"] == "better_ruling"
        assert result["welfare_gain"] > 0

    def test_qiyas_preferred_when_best(self, model):
        result = model.compute({
            "qiyas_ruling": {"ruling": "best_qiyas", "criteria_scores": [0.95, 0.95, 0.95, 0.95, 0.95]},
            "alternative_rulings": [
                {"ruling": "inferior", "criteria_scores": [0.4, 0.4, 0.4, 0.4, 0.4]},
            ],
            "maslaha_weights": [0.2, 0.2, 0.2, 0.2, 0.2],
        })
        assert result["preferred_ruling"] == "best_qiyas"
        assert result["welfare_gain"] <= 0

    def test_istihsan_score_range(self, model, sample_inputs):
        result = model.compute(sample_inputs)
        assert 0.0 <= result["istihsan_score"] <= 1.0

    def test_pareto_dominance_detected(self, model):
        result = model.compute({
            "qiyas_ruling": {"ruling": "qiyas", "criteria_scores": [0.5, 0.5, 0.5, 0.5, 0.5]},
            "alternative_rulings": [
                {"ruling": "dominant", "criteria_scores": [0.8, 0.8, 0.8, 0.8, 0.8]},
            ],
            "maslaha_weights": [0.2, 0.2, 0.2, 0.2, 0.2],
        })
        assert result["pareto_dominates_qiyas"]

    def test_equal_rulings_zero_welfare_gain(self, model):
        result = model.compute({
            "qiyas_ruling": {"ruling": "q", "criteria_scores": [0.7, 0.7, 0.7, 0.7, 0.7]},
            "alternative_rulings": [
                {"ruling": "alt", "criteria_scores": [0.7, 0.7, 0.7, 0.7, 0.7]},
            ],
            "maslaha_weights": [0.2, 0.2, 0.2, 0.2, 0.2],
        })
        assert abs(result["welfare_gain"]) < 1e-6

    def test_maqasid_dimensions_defined(self, model):
        assert len(model.MAQASID_DIMENSIONS) == 5
        assert "hifz_al_din" in model.MAQASID_DIMENSIONS
        assert "hifz_al_nafs" in model.MAQASID_DIMENSIONS

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert "checks" in result
        assert all(c["passed"] for c in result["checks"])

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert "istihsan" in model.islamic_source.lower() or "Hanafi" in model.islamic_source

    def test_scholarly_opinion_assigned(self, model, sample_inputs):
        result = model.compute(sample_inputs)
        assert "scholarly_opinion" in result
        assert len(result["scholarly_opinion"]) > 0

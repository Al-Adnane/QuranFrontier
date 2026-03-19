import pytest
from science.ikhlas_sincerity_pure_state.ikhlas_sincerity_pure_state import IkhlasSincerityPureState


class TestIkhlasSincerityPureState:
    @pytest.fixture
    def model(self):
        return IkhlasSincerityPureState()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-112"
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
        assert "purity" in result
        assert "density_matrix_trace" in result
        assert "decoherence_measure" in result
        assert "ikhlas_score" in result
        assert "riya_contamination" in result

    def test_pure_state(self, model):
        result = model.compute({"intentions": [{"motivation": "Allah", "weight": 1.0}]})
        assert abs(result["purity"] - 1.0) < 1e-6
        assert result["is_pure_state"] is True
        assert abs(result["density_matrix_trace"] - 1.0) < 1e-6

    def test_mixed_state_purity_bounds(self, model):
        n = 5
        result = model.compute({
            "intentions": [{"motivation": f"motive_{i}", "weight": 1.0} for i in range(n)]
        })
        assert result["purity"] >= 1.0 / n - 1e-6
        assert result["purity"] <= 1.0 + 1e-6

    def test_ikhlas_riya_sum_to_one(self, model):
        result = model.compute({})
        assert abs(result["ikhlas_score"] + result["riya_contamination"] - 1.0) < 1e-9

    def test_decoherence_complement(self, model):
        result = model.compute({})
        assert abs(result["decoherence_measure"] - (1.0 - result["purity"])) < 1e-9

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 0

    def test_purity_increases_with_sincerity(self, model):
        pure = model.compute({"intentions": [{"motivation": "Allah", "weight": 1.0}]})
        mixed = model.compute({"intentions": [
            {"motivation": "Allah", "weight": 0.5},
            {"motivation": "show", "weight": 0.5},
        ]})
        assert pure["purity"] > mixed["purity"]

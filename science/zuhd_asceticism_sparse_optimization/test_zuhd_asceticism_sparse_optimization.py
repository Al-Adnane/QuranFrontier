import pytest
from science.zuhd_asceticism_sparse_optimization.zuhd_asceticism_sparse_optimization import ZuhdAsceticismSparseOptimization


class TestZuhdAsceticismSparseOptimization:
    @pytest.fixture
    def model(self):
        return ZuhdAsceticismSparseOptimization()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-115"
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
        assert "active_desires" in result
        assert "sparse_solution" in result
        assert "zuhd_index" in result
        assert "spiritual_clarity" in result
        assert "dunya_attachment" in result

    def test_soft_threshold_zeroes_small_desires(self, model):
        result = model.compute({"desires": [0.1, 0.2, 0.3], "lambda_zuhd": 10.0})
        assert result["n_desires_active"] == 0
        assert all(v == 0.0 for v in result["sparse_solution"])

    def test_soft_threshold_preserves_large_desires(self, model):
        result = model.compute({"desires": [5.0, 6.0], "lambda_zuhd": 0.1})
        assert result["n_desires_active"] == 2

    def test_zuhd_index_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["zuhd_index"] <= 1.0 + 1e-9

    def test_spiritual_clarity_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["spiritual_clarity"] <= 1.0 + 1e-9

    def test_dunya_attachment_bounds(self, model):
        result = model.compute({})
        assert 0.0 <= result["dunya_attachment"] <= 1.0 + 1e-9

    def test_higher_lambda_more_sparsity(self, model):
        desires = [1.0, 2.0, 0.5, 1.5, 0.8]
        r_low = model.compute({"desires": desires, "lambda_zuhd": 0.1})
        r_high = model.compute({"desires": desires, "lambda_zuhd": 2.0})
        assert r_high["n_desires_active"] <= r_low["n_desires_active"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 0

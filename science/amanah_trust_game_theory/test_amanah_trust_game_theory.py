import pytest
from science.amanah_trust_game_theory.amanah_trust_game_theory import AmanahTrustGameTheory


class TestAmanahTrustGameTheory:
    @pytest.fixture
    def model(self):
        return AmanahTrustGameTheory()

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-111"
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
        assert "reputation_vector" in result
        assert "optimal_contract" in result
        assert "amanah_equilibrium" in result
        assert "trust_network_value" in result

    def test_compute_with_agents(self, model):
        inputs = {
            "agents": [
                {"trust_score": 0.9, "cooperate_history": 9, "defect_history": 1},
                {"trust_score": 0.5, "cooperate_history": 5, "defect_history": 5},
            ],
            "stakes": 10.0,
        }
        result = model.compute(inputs)
        rep = result["reputation_vector"]
        assert len(rep) == 2
        assert all(0.0 <= r <= 1.0 for r in rep)
        assert result["trust_network_value"] > 0

    def test_reputation_bounds(self, model):
        inputs = {
            "agents": [
                {"cooperate_history": 100, "defect_history": 0},
                {"cooperate_history": 0, "defect_history": 100},
            ],
            "stakes": 1.0,
        }
        result = model.compute(inputs)
        rep = result["reputation_vector"]
        assert rep[0] > rep[1]
        assert all(0.0 < r < 1.0 for r in rep)

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert len(result["checks"]) > 0

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert len(model.islamic_source) > 0

    def test_scholarly_tier(self, model):
        assert model.SCHOLARLY_TIER == "TIER_2_APPLIED"

    def test_network_value_scales_with_stakes(self, model):
        r1 = model.compute({"stakes": 1.0})
        r10 = model.compute({"stakes": 10.0})
        assert r10["trust_network_value"] > r1["trust_network_value"]

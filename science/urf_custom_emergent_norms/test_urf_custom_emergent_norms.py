import pytest
from science.urf_custom_emergent_norms.urf_custom_emergent_norms import UrfCustomEmergentNorms


class TestUrfCustomEmergentNorms:
    @pytest.fixture
    def model(self):
        return UrfCustomEmergentNorms(config={"seed": 42})

    @pytest.fixture
    def uniform_agents(self):
        return [{"id": str(i), "behavior": 0.9} for i in range(10)]

    @pytest.fixture
    def divided_agents(self):
        return (
            [{"id": str(i), "behavior": 0.1} for i in range(5)]
            + [{"id": str(i + 5), "behavior": 0.9} for i in range(5)]
        )

    def test_initialization(self, model):
        assert model.model_id is not None
        assert model.model_id == "QSM-127"
        assert model.name is not None
        assert model.framework is not None
        assert model.SCHOLARLY_TIER == "TIER_3_APPLIED"

    def test_mathematical_structures(self, model):
        structures = model.get_mathematical_structures()
        assert len(structures) > 0
        assert isinstance(structures, list)
        assert any("sigmoid" in s.lower() or "Nash" in s or "ESS" in s for s in structures)

    def test_key_equations(self, model):
        equations = model.get_key_equations()
        assert len(equations) > 0
        assert isinstance(equations, list)
        assert any("sigmoid" in eq.lower() or "adoption" in eq.lower() for eq in equations)

    def test_compute(self, model):
        result = model.compute({})
        assert isinstance(result, dict)

    def test_compute_with_agents(self, model, uniform_agents):
        result = model.compute({
            "agents": uniform_agents,
            "interaction_rounds": 10,
            "adoption_threshold": 0.5,
        })
        assert "emergent_norm" in result
        assert "consensus_strength" in result
        assert "urf_stability" in result
        assert "legitimacy_score" in result

    def test_emergent_norm_range(self, model, uniform_agents):
        result = model.compute({
            "agents": uniform_agents,
            "interaction_rounds": 10,
            "adoption_threshold": 0.5,
        })
        assert 0.0 <= result["emergent_norm"] <= 1.0

    def test_consensus_strength_range(self, model, uniform_agents):
        result = model.compute({
            "agents": uniform_agents,
            "interaction_rounds": 10,
            "adoption_threshold": 0.5,
        })
        assert 0.0 <= result["consensus_strength"] <= 1.0

    def test_urf_stability_range(self, model, uniform_agents):
        result = model.compute({
            "agents": uniform_agents,
            "interaction_rounds": 10,
            "adoption_threshold": 0.5,
        })
        assert 0.0 <= result["urf_stability"] <= 1.0

    def test_legitimacy_score_range(self, model, uniform_agents):
        result = model.compute({
            "agents": uniform_agents,
            "interaction_rounds": 10,
            "adoption_threshold": 0.5,
        })
        assert 0.0 <= result["legitimacy_score"] <= 1.0

    def test_unanimous_agents_high_consensus(self, model, uniform_agents):
        result = model.compute({
            "agents": uniform_agents,
            "interaction_rounds": 10,
            "adoption_threshold": 0.5,
        })
        assert result["consensus_strength"] > 0.7

    def test_empty_agents_handled(self, model):
        result = model.compute({"agents": [], "interaction_rounds": 5, "adoption_threshold": 0.5})
        assert result["emergent_norm"] == 0.0
        assert result["legitimacy_score"] == 0.0

    def test_sigmoid_range(self, model):
        for x in [-10.0, -1.0, 0.0, 1.0, 10.0]:
            s = model._sigmoid(x)
            assert 0.0 <= s <= 1.0

    def test_urf_conditions_present(self, model, uniform_agents):
        result = model.compute({
            "agents": uniform_agents,
            "interaction_rounds": 10,
            "adoption_threshold": 0.5,
        })
        assert "urf_conditions" in result
        assert "mutawatir_widespread" in result["urf_conditions"]
        assert "mustamirr_stable" in result["urf_conditions"]

    def test_verify(self, model):
        result = model.verify()
        assert result["valid"]
        assert "checks" in result
        assert all(c["passed"] for c in result["checks"])

    def test_islamic_source(self, model):
        assert model.islamic_source is not None
        assert "muhakkamah" in model.islamic_source or "'adah" in model.islamic_source.lower()

    def test_urf_grade_assigned(self, model, uniform_agents):
        result = model.compute({
            "agents": uniform_agents,
            "interaction_rounds": 10,
            "adoption_threshold": 0.5,
        })
        assert "urf_grade" in result
        assert len(result["urf_grade"]) > 0

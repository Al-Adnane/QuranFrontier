"""Test suite for causal_inference_sunnah module."""

import pytest

from research.science.hadith.causal_inference_sunnah.causal_inference_sunnah import (
    CausalDAG, BackdoorCriterion, SunnahSCM, SUNNAH_VARIABLES, SUNNAH_DAG
)


class TestCausalInferenceSunnah:
    """Test causal_inference_sunnah functionality."""

    def test_causal_dag_instantiates(self):
        dag = CausalDAG(variables=list(SUNNAH_VARIABLES.keys()), edges=SUNNAH_DAG)
        assert dag is not None

    def test_causal_dag_ancestors_of_ruling(self):
        dag = CausalDAG(variables=list(SUNNAH_VARIABLES.keys()), edges=SUNNAH_DAG)
        ancestors_R = dag.ancestors("R")
        # R depends on A, C, N, T, X — at least one ancestor
        assert len(ancestors_R) > 0

    def test_sunnah_scm_observational_data_returns_dict(self):
        scm = SunnahSCM(seed=42)
        data = scm.generate_observational_data()
        assert isinstance(data, dict)
        assert len(data) > 0

    def test_sunnah_scm_data_has_expected_keys(self):
        scm = SunnahSCM(seed=42)
        data = scm.generate_observational_data()
        for key in ("C", "A", "N", "R"):
            assert key in data

    def test_backdoor_adjusted_effect_has_ate(self):
        scm = SunnahSCM(seed=42)
        data = scm.generate_observational_data()
        result = scm.backdoor_adjusted_effect(data)
        assert isinstance(result, dict)
        assert "ATE" in result
        # ATE should be a float in a sensible range
        assert -1.0 <= result["ATE"] <= 1.0

    def test_asbab_al_wurud_analysis_returns_dict(self):
        scm = SunnahSCM(seed=42)
        result = scm.asbab_al_wurud_analysis()
        assert isinstance(result, dict)
        assert "causal_effect" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

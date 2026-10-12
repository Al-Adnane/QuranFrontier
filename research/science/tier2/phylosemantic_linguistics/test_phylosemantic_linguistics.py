"""Test suite for phylosemantic_linguistics module."""

import pytest
import numpy as np

from research.science.tier2.phylosemantic_linguistics.phylosemantic_linguistics import (
    PhylosemanticAnalyzer, MorphologicalGroupAction,
    CorpusSample, ARABIC_FORMS, FORM_SEMANTICS
)


class TestPhylosemanticLinguistics:
    """Test phylosemantic_linguistics functionality."""

    def test_morphological_group_action_instantiates(self):
        ga = MorphologicalGroupAction()
        assert ga is not None

    def test_apply_returns_surface_form(self):
        ga = MorphologicalGroupAction()
        result = ga.apply(('k', 't', 'b'), "I")
        assert isinstance(result, dict)
        assert "surface" in result
        assert result["surface"] == "ktba"

    def test_fisher_rao_distance_is_non_negative(self):
        ga = MorphologicalGroupAction()
        d = ga.fisher_rao_distance("I", "X")
        assert d >= 0.0

    def test_phylosemantic_analyzer_instantiates(self):
        analyzer = PhylosemanticAnalyzer()
        assert analyzer is not None

    def test_analyze_root_returns_dict(self):
        analyzer = PhylosemanticAnalyzer()
        corpus = [
            CorpusSample(century=1, narrator_chain_entropy=1.2,
                         form_distribution={"I": 0.6, "II": 0.2, "IV": 0.2}),
            CorpusSample(century=2, narrator_chain_entropy=1.8,
                         form_distribution={"I": 0.4, "II": 0.3, "IV": 0.2, "X": 0.1}),
        ]
        result = analyzer.analyze_root(('k', 't', 'b'), corpus)
        assert isinstance(result, dict)
        assert len(result) > 0

    def test_analyze_root_has_drift_entropies(self):
        analyzer = PhylosemanticAnalyzer()
        corpus = [
            CorpusSample(century=1, narrator_chain_entropy=1.2,
                         form_distribution={"I": 0.6, "II": 0.2, "IV": 0.2}),
            CorpusSample(century=2, narrator_chain_entropy=1.8,
                         form_distribution={"I": 0.4, "II": 0.3, "IV": 0.3}),
        ]
        result = analyzer.analyze_root(('k', 't', 'b'), corpus)
        assert "drift_entropies" in result
        assert len(result["drift_entropies"]) == 2
        # Entropy values should be non-negative
        for h in result["drift_entropies"]:
            assert h >= 0.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

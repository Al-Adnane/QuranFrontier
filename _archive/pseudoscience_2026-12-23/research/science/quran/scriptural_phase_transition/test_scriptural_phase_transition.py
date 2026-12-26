"""Test suite for scriptural_phase_transition module."""

import pytest
import numpy as np

from research.science.quran.scriptural_phase_transition.scriptural_phase_transition import (
    VerseNetwork, PercolationAnalyzer, QiraatPerturbation
)


class TestScripturalPhaseTransition:
    """Test scriptural_phase_transition functionality."""

    def test_verse_network_instantiates(self):
        network = VerseNetwork()
        assert network is not None

    def test_verse_network_builds_from_random_similarity(self):
        network = VerseNetwork()
        network.build_from_random_similarity(n_verses=20, seed=42)
        assert network.G.number_of_nodes() == 20
        assert network.G.number_of_edges() >= 0

    def test_percolation_sweep_returns_list(self):
        network = VerseNetwork()
        network.build_from_random_similarity(n_verses=20, seed=42)
        analyzer = PercolationAnalyzer()
        thresholds = np.linspace(0.3, 0.9, 10)
        result = analyzer.sweep_threshold(network, thresholds)
        assert isinstance(result, list)
        assert len(result) == 10

    def test_critical_point_is_in_threshold_range(self):
        network = VerseNetwork()
        network.build_from_random_similarity(n_verses=30, seed=42)
        analyzer = PercolationAnalyzer()
        thresholds = np.linspace(0.3, 0.9, 20)
        sweep = analyzer.sweep_threshold(network, thresholds)
        p_c = analyzer.find_critical_point(sweep)
        assert 0.3 <= p_c <= 0.9

    def test_betti_numbers_are_non_negative(self):
        network = VerseNetwork()
        network.build_from_random_similarity(n_verses=20, seed=42)
        analyzer = PercolationAnalyzer()
        betti = analyzer.betti_at_critical_point(network, p_c=0.5)
        assert isinstance(betti, list)
        assert len(betti) == 2
        assert all(b >= 0 for b in betti)

    def test_qiraat_comparison_has_most_stable_key(self):
        network = VerseNetwork()
        network.build_from_random_similarity(n_verses=20, seed=42)
        analyzer = PercolationAnalyzer()
        thresholds = np.linspace(0.3, 0.9, 15)
        sweep = analyzer.sweep_threshold(network, thresholds)
        p_c = analyzer.find_critical_point(sweep)
        qp = QiraatPerturbation()
        comparison = qp.compare_critical_points(network, p_c)
        assert "_most_stable_qiraat" in comparison


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

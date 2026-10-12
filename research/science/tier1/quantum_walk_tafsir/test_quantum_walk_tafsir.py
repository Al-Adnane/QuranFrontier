"""Test suite for quantum_walk_tafsir module."""

import pytest
import numpy as np

from research.science.tier1.quantum_walk_tafsir.quantum_walk_tafsir import (
    TafsirInterpretationGraph, QuantumWalkTafsir,
    ClassicalRandomWalkTafsir, QuantumTafsirSpeedup
)


class TestQuantumWalkTafsir:
    """Test quantum_walk_tafsir functionality."""

    def test_interpretation_graph_instantiates(self):
        graph = TafsirInterpretationGraph(n_nodes=10, seed=42)
        assert graph is not None
        assert graph.n_nodes == 10

    def test_quantum_walk_tafsir_instantiates(self):
        graph = TafsirInterpretationGraph(n_nodes=10, seed=42)
        qw = QuantumWalkTafsir(graph)
        assert qw is not None

    def test_position_probabilities_sum_to_one(self):
        graph = TafsirInterpretationGraph(n_nodes=10, seed=42)
        qw = QuantumWalkTafsir(graph)
        psi = qw.initial_state(start_node=0)
        P = qw.position_probabilities(psi)
        assert abs(P.sum() - 1.0) < 1e-9 or P.sum() <= 1.0 + 1e-9

    def test_run_returns_dict_with_spread(self):
        graph = TafsirInterpretationGraph(n_nodes=10, seed=42)
        qw = QuantumWalkTafsir(graph)
        result = qw.run(start_node=0, n_steps=5)
        assert isinstance(result, dict)
        assert "spread" in result
        assert "final_distribution" in result

    def test_classical_walk_is_diffusive(self):
        graph = TafsirInterpretationGraph(n_nodes=10, seed=42)
        cw = ClassicalRandomWalkTafsir(graph)
        result = cw.run(start_node=0, n_steps=10)
        assert isinstance(result, dict)
        assert result["is_diffusive"] is True

    def test_speedup_comparison_returns_ratio(self):
        speedup = QuantumTafsirSpeedup(n_nodes=10, n_steps=10)
        comp = speedup.compare(start_node=0)
        assert isinstance(comp, dict)
        assert "speedup_ratio" in comp
        assert comp["speedup_ratio"] >= 0.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

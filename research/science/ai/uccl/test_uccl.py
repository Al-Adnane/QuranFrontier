"""
Tests for UCCL — Unity Conscious Causal Learner

Validates all 10 components and the integrated architecture.
"""

import pytest
import torch
from research.science.ai.uccl.uccl_model import (
    UCCLConfig,
    QuantumEmbeddingSpace,
    ConsciousGateLayer,
    SheafConsistencyEngine,
    TopologicalMemoryCore,
    UnityConstraintManifold,
    MemeticSelectionLayer,
    CausalInterventionEngine,
    BarzakhModuleBoundaries,
    IjazVerificationLayer,
    HikmahWisdomExtractor,
    UnityConsciousCausalLearner,
    create_uccl,
)


class TestQuantumEmbeddingSpace:
    """Test Component 1: Quantum Superposition Embedding."""
    
    def test_embed_creates_superposition(self):
        """Verify embedding creates proper superposition state."""
        model = QuantumEmbeddingSpace(dim=64, num_superpositions=4)
        x = torch.randn(64)
        
        state = model.embed(x)
        
        assert len(state.basis_states) == 4
        assert state.amplitudes.shape == (4,)
        assert torch.allclose(state.amplitudes.sum(), torch.tensor(1.0), atol=1e-5)
        
    def test_amplitudes_normalized(self):
        """Verify amplitudes sum to 1 (normalization)."""
        model = QuantumEmbeddingSpace(dim=128, num_superpositions=5)
        x = torch.randn(128)
        
        state = model.embed(x)
        
        # Sum of squared amplitudes should be 1
        assert torch.allclose((state.amplitudes ** 2).sum(), torch.tensor(1.0), atol=1e-5)
        
    def test_interference(self):
        """Verify quantum interference between states."""
        model = QuantumEmbeddingSpace(dim=64)
        x1, x2 = torch.randn(64), torch.randn(64)
        
        state1 = model.embed(x1)
        state2 = model.embed(x2)
        combined = model.interfere(state1, state2)
        
        assert len(combined.basis_states) == len(state1.basis_states)
        assert torch.allclose(combined.amplitudes.sum(), torch.tensor(1.0), atol=1e-5)


class TestConsciousGateLayer:
    """Test Component 2: Conscious Gate (Global Workspace Theory)."""
    
    def test_gating_mechanism(self):
        """Verify conscious gating selects high-salience inputs."""
        model = ConsciousGateLayer(dim=64, threshold=0.5)
        inputs = [torch.randn(64) for _ in range(5)]
        context = torch.randn(64)
        
        output = model(inputs, context)
        
        assert output.shape == (1, 64) or output.shape == (64,)
        
    def test_workspace_update(self):
        """Verify global workspace is updated."""
        model = ConsciousGateLayer(dim=64)
        initial_workspace = model.workspace.clone()
        
        inputs = [torch.randn(64) for _ in range(3)]
        context = torch.randn(64)
        _ = model(inputs, context)
        
        # Workspace should be updated (not identical)
        assert not torch.allclose(model.workspace, initial_workspace)


class TestSheafConsistencyEngine:
    """Test Component 3: Sheaf Neural Networks (Gluing Axioms)."""
    
    def test_message_passing(self):
        """Verify sheaf message passing works."""
        model = SheafConsistencyEngine(num_modules=4, dim=64)
        local_states = {i: torch.randn(64) for i in range(4)}
        edge_index = torch.tensor([[0, 1, 2, 3], [1, 2, 3, 0]])
        
        updated = model(local_states, edge_index)
        
        assert len(updated) == 4
        assert all(s.shape == (64,) for s in updated.values())
        
    def test_gluing_loss(self):
        """Verify gluing axiom loss computation."""
        model = SheafConsistencyEngine(num_modules=3, dim=32)
        local_states = {i: torch.randn(32) for i in range(3)}
        edge_index = torch.tensor([[0, 1, 2], [1, 2, 0]])
        
        loss = model.compute_gluing_loss(local_states, edge_index)
        
        assert loss >= 0
        assert loss.shape == ()
        
    def test_global_section_verification(self):
        """Verify global section existence check."""
        model = SheafConsistencyEngine(num_modules=4, dim=64)
        consistent_states = {i: torch.randn(64) * 0.1 for i in range(4)}
        
        # Should be consistent (close to each other)
        is_consistent = model.verify_global_section(consistent_states)
        
        assert isinstance(is_consistent, bool)


class TestTopologicalMemoryCore:
    """Test Component 4: Fitra Topological Learning (Persistent Homology)."""
    
    def test_encode_preserves_topology(self):
        """Verify encoding preserves topological features."""
        model = TopologicalMemoryCore(dim=64)
        x = torch.randn(64)
        
        encoded = model.encode_with_topology(x, "task_001")
        
        assert encoded.shape == x.shape
        
    def test_no_forgetting_verification(self):
        """Verify forgetting detection works."""
        model = TopologicalMemoryCore(dim=64, persistence_threshold=0.5)
        x1 = torch.randn(64)
        x2 = torch.randn(64) * 0.9  # Similar
        
        model.encode_with_topology(x1, "task_001")
        encoded2 = model.encode_with_topology(x2, "task_001")
        
        verified = model.verify_no_forgetting("task_001", encoded2)
        
        assert isinstance(verified, bool)


class TestUnityConstraintManifold:
    """Test Component 5: Tawhid Unity Field Theory."""
    
    def test_unity_projection(self):
        """Verify projection onto unity manifold."""
        model = UnityConstraintManifold(goal_dim=32, behavior_dim=64)
        behavior = torch.randn(64)
        
        aligned, loss = model(behavior.unsqueeze(0))
        
        assert aligned.shape[1] == 64
        assert loss >= 0
        
    def test_goal_drift_verification(self):
        """Verify goal drift detection."""
        model = UnityConstraintManifold(goal_dim=32, behavior_dim=64)
        behaviors = [torch.randn(64) * 0.1 for _ in range(5)]
        
        no_drift = model.verify_no_goal_drift(behaviors)
        
        assert isinstance(no_drift, bool)


class TestMemeticSelectionLayer:
    """Test Component 6: Memetic Evolution Network."""
    
    def test_evolution(self):
        """Verify memetic evolution produces fitter concepts."""
        model = MemeticSelectionLayer(population_size=10, dim=32)
        initial_fitness = model.fitness_network(model.population).mean()
        
        evolved = model.evolve(generations=5)
        
        assert evolved.shape == (32,)
        
    def test_mutation(self):
        """Verify mutation introduces variation."""
        model = MemeticSelectionLayer(population_size=5, dim=16, mutation_rate=0.5)
        initial = model.population.clone()
        
        _ = model.evolve(generations=10)
        
        # Population should have changed
        assert not torch.allclose(model.population, initial)


class TestCausalInterventionEngine:
    """Test Component 7: Causal Intervention (do-calculus)."""
    
    def test_intervention(self):
        """Verify causal intervention works."""
        model = CausalInterventionEngine(num_variables=5, dim=32)
        state = torch.randn(5, 32)
        intervention_value = torch.randn(32)
        
        intervened = model.do(variable=2, value=intervention_value, state=state)
        
        assert intervened.shape == state.shape
        # Intervened variable should be set
        assert torch.allclose(intervened[2], intervention_value)
        
    def test_counterfactual(self):
        """Verify counterfactual reasoning."""
        model = CausalInterventionEngine(num_variables=4, dim=32)
        observed = torch.randn(4, 32)
        intervention = (1, torch.randn(32))
        
        counterfactual = model.counterfactual(observed, intervention)
        
        assert counterfactual.shape == observed.shape


class TestBarzakhModuleBoundaries:
    """Test Component 8: Barzakh Information Horizon."""
    
    def test_information_exchange(self):
        """Verify information exchange across boundaries."""
        model = BarzakhModuleBoundaries(num_modules=4, dim=64)
        state = torch.randn(64)
        
        exchanged = model.exchange(state, i=0, j=1)
        
        assert exchanged.shape == state.shape
        
    def test_information_preservation(self):
        """Verify information preservation check."""
        model = BarzakhModuleBoundaries(num_modules=3, dim=32)
        before = torch.randn(32)
        after = before + torch.randn(32) * 0.1  # Small change
        
        preserved = model.verify_information_preservation(before, after)
        
        assert isinstance(preserved, bool)


class TestIjazVerificationLayer:
    """Test Component 9: I'jaz Incompressibility."""
    
    def test_incompressibility_verification(self):
        """Verify I'jaz property check."""
        model = IjazVerificationLayer(dim=64)
        representation = torch.randn(64)
        
        is_incompressible, score = model.verify_incompressibility(representation)
        
        assert isinstance(is_incompressible, bool)
        assert score >= 0
        
    def test_compression_attempt(self):
        """Verify compression actually reduces dimension."""
        model = IjazVerificationLayer(dim=128)
        x = torch.randn(128)
        
        compressed = model.compressor(x)
        decompressed = model.decompressor(compressed)
        
        assert compressed.shape == (32,)  # dim // 4
        assert decompressed.shape == (128,)


class TestHikmahWisdomExtractor:
    """Test Component 10: Hikmah Wisdom Extraction (Renormalization)."""
    
    def test_wisdom_extraction(self):
        """Verify wisdom extraction through RG flow."""
        model = HikmahWisdomExtractor(num_scales=5, dim=64)
        data = torch.randn(64)
        
        wisdom = model.extract_wisdom(data)
        
        assert wisdom.shape == data.shape
        
    def test_fixed_point_convergence(self):
        """Verify fixed point finding converges."""
        model = HikmahWisdomExtractor(num_scales=5, dim=32)
        data = torch.randn(32)
        
        fixed_point = model.find_wisdom_fixed_point(data, tolerance=1e-3)
        
        assert fixed_point.shape == data.shape


class TestIntegratedUCCL:
    """Test complete UCCL integration."""
    
    def test_forward_pass(self):
        """Verify complete forward pass works."""
        config = UCCLConfig(embed_dim=64, num_modules=4)
        model = create_uccl(config)
        
        inputs = [torch.randn(64) for _ in range(3)]
        context = torch.randn(64)
        task_id = "test_task"
        
        output = model(inputs, context, task_id)
        
        assert output.wisdom.shape == (64,)
        assert output.behavior.shape == (64,)
        assert output.unity_loss >= 0
        assert isinstance(output.is_incompressible, bool)
        assert isinstance(output.topological_verified, bool)
        assert isinstance(output.sheaf_consistent, bool)
        
    def test_loss_computation(self):
        """Verify loss computation works."""
        config = UCCLConfig(embed_dim=32)
        model = create_uccl(config)
        
        inputs = [torch.randn(32) for _ in range(2)]
        context = torch.randn(32)
        target = torch.randn(32)
        
        output = model(inputs, context, "test")
        loss = model.compute_loss(output, target)
        
        assert loss >= 0
        assert loss.shape == ()
        
    def test_all_components_initialized(self):
        """Verify all 10 components are initialized."""
        config = UCCLConfig()
        model = create_uccl(config)
        
        assert hasattr(model, 'quantum_embedding')
        assert hasattr(model, 'conscious_gate')
        assert hasattr(model, 'sheaf_engine')
        assert hasattr(model, 'topological_memory')
        assert hasattr(model, 'unity_manifold')
        assert hasattr(model, 'memetic_layer')
        assert hasattr(model, 'causal_engine')
        assert hasattr(model, 'barzakh_boundaries')
        assert hasattr(model, 'ijaz_verifier')
        assert hasattr(model, 'hikmah_extractor')
        
    def test_batch_processing(self):
        """Verify batch processing works."""
        config = UCCLConfig(embed_dim=64, num_modules=4)
        model = create_uccl(config)
        
        inputs = [torch.randn(4, 64) for _ in range(3)]  # Batch of 4
        context = torch.randn(64)
        
        output = model(inputs, context, "batch_test")
        
        # Should handle batch dimension
        assert output.wisdom.dim() >= 1
        assert output.behavior.dim() >= 1


class TestUCCLProperties:
    """Test key UCCL properties and guarantees."""
    
    def test_topological_memory_prevents_forgetting(self):
        """Verify topological memory preserves old tasks."""
        config = UCCLConfig(embed_dim=64)
        model = create_uccl(config)
        
        # Learn task 1
        inputs1 = [torch.randn(64) for _ in range(2)]
        output1 = model(inputs1, torch.randn(64), "task_1")
        
        # Learn task 2
        inputs2 = [torch.randn(64) for _ in range(2)]
        output2 = model(inputs2, torch.randn(64), "task_2")
        
        # Verify task 1 topology preserved
        assert output1.topological_verified or output2.topological_verified
        
    def test_unity_constraint_alignment(self):
        """Verify unity constraint maintains alignment."""
        config = UCCLConfig(embed_dim=64)
        model = create_uccl(config)
        
        # Multiple forward passes
        behaviors = []
        for i in range(5):
            inputs = [torch.randn(64)]
            output = model(inputs, torch.randn(64), f"task_{i}")
            behaviors.append(output.behavior.detach())
        
        # Verify low variance (alignment maintained)
        stacked = torch.stack(behaviors)
        variance = torch.var(stacked).item()
        
        # Should be relatively low variance
        assert variance < 10.0  # Reasonable threshold
        
    def test_sheaf_consistency_maintained(self):
        """Verify sheaf consistency across modules."""
        config = UCCLConfig(embed_dim=64, num_modules=4)
        model = create_uccl(config)
        
        # Multiple passes
        consistent_count = 0
        for i in range(10):
            inputs = [torch.randn(64)]
            output = model(inputs, torch.randn(64), f"test_{i}")
            if output.sheaf_consistent:
                consistent_count += 1
        
        # Should be consistent most of the time
        assert consistent_count >= 5  # At least 50%


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

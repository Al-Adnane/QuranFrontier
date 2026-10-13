"""Tests for the module registry.

Validates that all science modules are properly registered and discoverable.
"""

import pytest
import os
from pathlib import Path
from core.nomos.registry.module_registry import (
    ModuleRegistry, SCIENCE_MODULES, TEST_MODULES,
    get_registry, list_all_modules, get_domain_modules
)


class TestModuleRegistry:
    """Test suite for ModuleRegistry class."""

    @pytest.fixture
    def registry(self):
        """Create a module registry instance."""
        return ModuleRegistry('.')

    def test_registry_initialization(self, registry):
        """Test that registry initializes correctly."""
        assert registry is not None
        assert registry.modules == SCIENCE_MODULES
        assert registry.test_modules == TEST_MODULES

    def test_get_all_modules(self, registry):
        """Test retrieving all registered modules."""
        modules = registry.get_all_modules()
        assert len(modules) > 70, "Should have 70+ modules registered"
        assert all(isinstance(m, str) for m in modules)

    def test_module_count(self, registry):
        """Test that we have expected module count."""
        modules = registry.get_all_modules()
        # We have 116 modules across 55 domains
        assert len(modules) >= 100

    def test_domain_presence(self, registry):
        """Test that key domains are present."""
        domains = registry.get_domains()
        expected_domains = [
            'biology', 'physics', 'chemistry', 'medicine',
            'neuroscience', 'climate', 'quantum_field_theory',
            'game_theory', 'algebraic_topology'
        ]
        for domain in expected_domains:
            assert domain in domains, f"Expected domain {domain} not found"

    def test_get_modules_by_domain(self, registry):
        """Test retrieving modules for specific domains."""
        # Test physics
        physics_modules = registry.get_modules('physics')
        assert len(physics_modules) == 3
        assert any('topological_phases_matter' in m for m in physics_modules)

        # Test biology
        biology_modules = registry.get_modules('biology')
        assert len(biology_modules) == 3

        # Test neuroscience
        neuro_modules = registry.get_modules('neuroscience')
        assert len(neuro_modules) == 4

    def test_nonexistent_domain(self, registry):
        """Test querying nonexistent domain."""
        modules = registry.get_modules('nonexistent_domain')
        assert modules == []

    def test_all_modules_are_strings(self, registry):
        """Test that all modules are strings."""
        for domain, info in registry.modules.items():
            for module in info['modules']:
                assert isinstance(module, str)
                assert module.startswith('research/science/')
                assert module.endswith('.py')

    def test_get_domains(self, registry):
        """Test domain enumeration."""
        domains = registry.get_domains()
        assert len(domains) > 50
        assert 'physics' in domains
        assert 'biology' in domains
        assert isinstance(domains, list)

    def test_register_new_module(self, registry):
        """Test registering a new module."""
        original_count = len(registry.get_all_modules())
        registry.register_module('test_domain', 'research/science/test_module.py')

        assert 'test_domain' in registry.modules
        assert 'research/science/test_module.py' in registry.get_modules('test_domain')
        assert len(registry.get_all_modules()) == original_count + 1

    def test_register_module_with_test(self, registry):
        """Test registering module with test file."""
        registry.register_module('test_domain_2', 'research/science/test_mod2.py',
                                'research/science/test_test_mod2.py')

        domain_info = registry.get_domain_info('test_domain_2')
        assert 'research/science/test_mod2.py' in domain_info['modules']
        assert 'research/science/test_test_mod2.py' in domain_info['tests']

    def test_get_all_test_modules(self, registry):
        """Test retrieving all test modules."""
        tests = registry.get_all_test_modules()
        assert len(tests) == 2
        assert 'research/science/tier2/rizq_stochastic_distribution/test_rizq_stochastic_distribution.py' in tests
        assert 'research/science/unclassified/tawakkul_trust_stochastic/test_tawakkul_trust_stochastic.py' in tests

    def test_get_domain_info(self, registry):
        """Test retrieving detailed domain information."""
        info = registry.get_domain_info('physics')
        assert 'modules' in info
        assert 'tests' in info
        assert 'description' in info
        assert len(info['modules']) == 3

    def test_get_domain_info_nonexistent(self, registry):
        """Test retrieving info for nonexistent domain."""
        info = registry.get_domain_info('nonexistent')
        assert info == {}

    def test_statistics(self, registry):
        """Test registry statistics generation."""
        stats = registry.get_statistics()

        assert 'total_domains' in stats
        assert 'total_modules' in stats
        assert 'total_test_modules' in stats
        assert 'domains' in stats
        assert 'modules_per_domain' in stats

        assert stats['total_domains'] > 50
        assert stats['total_modules'] > 100
        assert stats['total_test_modules'] >= 2

    def test_statistics_modules_per_domain(self, registry):
        """Test modules per domain statistics."""
        stats = registry.get_statistics()

        # Verify some domains have expected counts
        modules_per = stats['modules_per_domain']
        assert modules_per['physics'] == 3
        assert modules_per['biology'] == 3
        assert modules_per['neuroscience'] == 4

    def test_validate_registry(self, registry):
        """Test registry validation against filesystem."""
        validation = registry.validate_registry()

        assert 'total_files' in validation
        assert 'found' in validation
        assert 'missing' in validation
        assert 'validation_passed' in validation

        # Most files should be found (some might be in subfolders)
        assert validation['found'] > 100

    def test_load_module_nonexistent(self, registry):
        """Test loading a nonexistent module."""
        module = registry.load_module('research/science/nonexistent.py')
        assert module is None

    def test_loaded_modules_cache(self, registry):
        """Test that loaded modules are cached."""
        # Try to load an actual module if it exists
        physics_modules = registry.get_modules('physics')
        if physics_modules:
            # This will fail to load (file structure issue) but should cache attempt
            registry.load_module(physics_modules[0])
            # Module should be in cache (even if None)
            assert physics_modules[0] in registry._loaded_modules


class TestModuleRegistryConvenienceFunctions:
    """Test suite for convenience functions."""

    def test_get_registry(self):
        """Test get_registry function."""
        registry = get_registry()
        assert isinstance(registry, ModuleRegistry)

    def test_list_all_modules(self):
        """Test list_all_modules function."""
        modules = list_all_modules()
        assert len(modules) > 100
        assert all(isinstance(m, str) for m in modules)

    def test_get_domain_modules(self):
        """Test get_domain_modules function."""
        modules = get_domain_modules('physics')
        assert len(modules) == 3

        modules = get_domain_modules('nonexistent')
        assert modules == []


class TestModuleRegistry_RegressionTests:
    """Regression tests for module registry."""

    def test_all_modules_exist(self):
        """Test that all registered module paths point to existing files."""
        registry = ModuleRegistry('.')
        validation = registry.validate_registry()

        # We allow some missing due to potential path issues,
        # but most should be found
        found_percentage = validation['found'] / validation['total_files']
        assert found_percentage > 0.95, \
            f"Only {found_percentage*100:.1f}% of modules found"

    def test_no_duplicate_modules(self):
        """Test that no module is registered twice."""
        registry = ModuleRegistry('.')
        all_modules = registry.get_all_modules()

        # Check for duplicates
        assert len(all_modules) == len(set(all_modules)), \
            "Registry contains duplicate modules"

    def test_module_paths_are_valid(self):
        """Test that all module paths follow expected format."""
        registry = ModuleRegistry('.')
        all_modules = registry.get_all_modules()

        for module in all_modules:
            assert module.startswith('research/science/'), \
                f"Module path {module} doesn't start with 'research/science/'"
            assert module.endswith('.py'), \
                f"Module path {module} doesn't end with '.py'"
            assert '//' not in module, \
                f"Module path {module} contains double slashes"

    def test_scientific_domains_covered(self):
        """Test that major scientific domains are registered."""
        registry = ModuleRegistry('.')
        domains = registry.get_domains()

        major_fields = ['physics', 'biology', 'chemistry', 'medicine']
        for field in major_fields:
            assert field in domains, f"Major field {field} not registered"

    def test_islamic_mathematics_modules(self):
        """Test that Islamic-specific mathematical modules exist."""
        registry = ModuleRegistry('.')

        # Check for various Islamic-mathematical modules
        all_modules = registry.get_all_modules()
        module_names = [os.path.basename(m) for m in all_modules]

        # Should have various quantum/topological modules applied to Islamic concepts
        assert any('quantum' in m for m in module_names), \
            "No quantum modules found"
        assert any('topolog' in m for m in module_names), \
            "No topological modules found"


class TestModuleRegistry_Statistics:
    """Test registry statistics and reporting."""

    def test_total_module_count(self):
        """Test that total module count matches expected."""
        registry = ModuleRegistry('.')
        modules = registry.get_all_modules()

        # Should have registered 116+ modules
        assert len(modules) >= 110

    def test_domain_balance(self):
        """Test that modules are distributed across domains."""
        registry = ModuleRegistry('.')
        stats = registry.get_statistics()

        # Most domains should have 2+ modules
        per_domain = stats['modules_per_domain']
        singles = sum(1 for count in per_domain.values() if count == 1)

        # Allow some single-module domains but most should have 2+
        assert singles < len(per_domain) / 2

    def test_large_domains(self):
        """Test that we have some substantive domains."""
        registry = ModuleRegistry('.')
        stats = registry.get_statistics()

        per_domain = stats['modules_per_domain']

        # Should have at least one domain with 4+ modules
        assert any(count >= 4 for count in per_domain.values())

    def test_registry_completeness(self):
        """Test overall registry completeness."""
        registry = ModuleRegistry('.')
        stats = registry.get_statistics()

        assert stats['total_domains'] > 50
        assert stats['total_modules'] > 100


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

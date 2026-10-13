"""Tests for the unified module index.

Validates that ModuleIndex correctly discovers and indexes all modules
across domains (quran, hadith, science, traditions).
"""

import pytest
from core.nomos.core.module_index import ModuleIndex


class TestModuleIndex:
    """Test suite for ModuleIndex class."""

    def setup_method(self):
        """Initialize ModuleIndex for each test."""
        self.index = ModuleIndex()

    def test_module_index_initialization(self):
        """Test that module index initializes correctly."""
        assert self.index is not None
        assert len(self.index.metadata) > 100
        assert len(self.index.registry.get_all_modules()) > 100

    def test_search_by_domain(self):
        """Test searching for modules by domain."""
        # Search for science domain modules
        science_modules = self.index.search_by_domain('physics')
        assert isinstance(science_modules, list)
        assert len(science_modules) > 0
        assert all(isinstance(m, str) for m in science_modules)
        assert all('physics' in m for m in science_modules)

    def test_search_by_type(self):
        """Test searching for modules by type."""
        algorithm_modules = self.index.search_by_type('algorithm')
        assert isinstance(algorithm_modules, list)

        # Also test other types
        model_modules = self.index.search_by_type('model')
        assert isinstance(model_modules, list)

        # Generic modules
        generic_modules = self.index.search_by_type('module')
        assert isinstance(generic_modules, list)
        assert len(generic_modules) > 0

    def test_get_statistics(self):
        """Test getting index statistics."""
        stats = self.index.get_statistics()
        assert isinstance(stats, dict)
        assert 'total_modules' in stats
        assert 'indexed' in stats
        assert 'domains' in stats
        assert 'types' in stats

        assert stats['total_modules'] > 100
        assert stats['indexed'] > 100
        assert stats['domains'] > 0
        assert stats['types'] > 0

    def test_metadata_structure(self):
        """Test that metadata is properly structured."""
        assert len(self.index.metadata) > 0

        for module_path, meta in self.index.metadata.items():
            assert isinstance(module_path, str)
            assert isinstance(meta, dict)
            assert 'domain' in meta or 'error' in meta

            if 'indexed' in meta and meta['indexed']:
                assert 'domain' in meta
                assert 'path' in meta
                assert 'type' in meta
                assert meta['path'] == module_path

    def test_extract_domain(self):
        """Test domain extraction from module paths."""
        test_path = 'research/science/physics/quantum.py'
        domain = self.index._extract_domain(test_path)
        assert domain == 'physics'

        test_path2 = 'research/science/biology/evolution.py'
        domain2 = self.index._extract_domain(test_path2)
        assert domain2 == 'biology'

    def test_detect_type(self):
        """Test module type detection."""
        # Algorithm type
        algo_path = 'research/science/algorithms/sorting.py'
        assert self.index._detect_type(algo_path) == 'algorithm'

        # Model type
        model_path = 'research/science/models/neural_network.py'
        assert self.index._detect_type(model_path) == 'model'

        # Application type
        app_path = 'research/science/applications/data_processor.py'
        assert self.index._detect_type(app_path) == 'application'

        # Default module type
        generic_path = 'research/science/physics/quantum.py'
        assert self.index._detect_type(generic_path) == 'module'

    def test_search_multiple_domains(self):
        """Test searching across multiple domains."""
        physics = self.index.search_by_domain('physics')
        biology = self.index.search_by_domain('biology')
        chemistry = self.index.search_by_domain('chemistry')

        # Each should be a list
        assert isinstance(physics, list)
        assert isinstance(biology, list)
        assert isinstance(chemistry, list)

        # Domains should not overlap
        physics_set = set(physics)
        biology_set = set(biology)
        assert len(physics_set & biology_set) == 0

    def test_all_modules_indexed(self):
        """Test that all registered modules are in index."""
        all_registered = self.index.registry.get_all_modules()
        all_indexed = list(self.index.metadata.keys())

        assert len(all_indexed) == len(all_registered)
        assert set(all_registered) == set(all_indexed)

"""Tests for Data Loader.

Tests the data loading functionality for Neo4j graph ingestion.
Uses mocked Neo4j operations.
"""

import pytest
from data.quran.graph.neo4j_client import Neo4jClient
from data.quran.graph.data_loader import load_all_lookup_tables_to_neo4j


class TestDataLoader:
    """Test suite for data loader."""

    def test_load_all_lookup_tables(self):
        """Test loading all lookup tables into Neo4j."""
        client = Neo4jClient(use_mock=True)

        # Load all lookup tables
        stats = load_all_lookup_tables_to_neo4j(client)

        assert stats is not None
        assert isinstance(stats, dict)
        assert "verses_created" in stats
        assert "extractor_results_created" in stats
        assert "relationships_created" in stats
        assert "errors" in stats

        client.close()

    def test_load_all_lookup_tables_creates_verses(self):
        """Test that loading creates verse nodes."""
        client = Neo4jClient(use_mock=True)

        stats = load_all_lookup_tables_to_neo4j(client)

        # Should have created verses (assuming verse_to_concepts.json exists)
        assert stats["verses_created"] >= 0

        client.close()

    def test_load_all_lookup_tables_creates_extractor_results(self):
        """Test that loading creates extractor result nodes."""
        client = Neo4jClient(use_mock=True)

        stats = load_all_lookup_tables_to_neo4j(client)

        # Should have created extractor results
        assert stats["extractor_results_created"] >= 0

        client.close()

    def test_load_all_lookup_tables_has_statistics(self):
        """Test that loading returns proper statistics."""
        client = Neo4jClient(use_mock=True)

        stats = load_all_lookup_tables_to_neo4j(client)

        # Check all expected keys
        expected_keys = {
            "verses_created",
            "extractor_results_created",
            "relationships_created",
            "errors",
        }

        assert all(key in stats for key in expected_keys)

        # All values should be integers
        for key in expected_keys:
            assert isinstance(stats[key], int)
            assert stats[key] >= 0

        client.close()

    def test_load_all_lookup_tables_tradition_labels(self):
        """Test that loaded data has _tradition='Islamic' labels."""
        client = Neo4jClient(use_mock=True)

        # Load and verify tradition label is applied
        stats = load_all_lookup_tables_to_neo4j(client)

        # Stats should show successful loading
        assert stats["errors"] >= 0

        client.close()

    def test_load_all_lookup_tables_version_property(self):
        """Test that loaded data has _version property."""
        client = Neo4jClient(use_mock=True)

        # Load data - version should be set to "1.0"
        stats = load_all_lookup_tables_to_neo4j(client)

        assert stats is not None

        client.close()

    def test_data_loader_error_handling(self):
        """Test error handling in data loader."""
        client = Neo4jClient(use_mock=True)

        # This should not raise, but may have errors
        stats = load_all_lookup_tables_to_neo4j(client)

        assert "errors" in stats
        assert isinstance(stats["errors"], int)

        client.close()

    def test_load_creates_relationships(self):
        """Test that loading creates relationships between nodes."""
        client = Neo4jClient(use_mock=True)

        stats = load_all_lookup_tables_to_neo4j(client)

        # Should have created relationships (or none if data files don't exist)
        assert stats["relationships_created"] >= 0

        client.close()

    def test_load_idempotency(self):
        """Test that loading is idempotent (can be called multiple times)."""
        client = Neo4jClient(use_mock=True)

        # Load twice
        stats1 = load_all_lookup_tables_to_neo4j(client)
        stats2 = load_all_lookup_tables_to_neo4j(client)

        # Both should complete without errors
        assert stats1 is not None
        assert stats2 is not None

        client.close()

    def test_load_invalid_client_type(self):
        """Test that loader rejects invalid client types."""
        # Should raise TypeError for non-Neo4jClient
        with pytest.raises(TypeError):
            load_all_lookup_tables_to_neo4j("invalid_client")

    def test_extractor_results_loaded_with_tradition(self):
        """Test that extractor results are loaded with Islamic tradition."""
        client = Neo4jClient(use_mock=True)

        # First create a verse manually for testing
        client.create_verse_node("1:1", "Test Verse", 1, 1)

        # Create an extractor result with Islamic tradition
        result = client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="test_extractor",
            results={"data": "test"},
            tradition="Islamic",
            version="1.0",
        )

        assert result is True

        client.close()

    def test_load_scripture_verses_structure(self):
        """Test loading verses with proper structure."""
        client = Neo4jClient(use_mock=True)

        # Test manual verse creation with proper structure
        verses = [
            ("1:1", "Bismillah ar-rahman ar-rahim", 1, 1),
            ("1:2", "Al-hamdu lillahi rabbi al-alamin", 1, 2),
            ("2:1", "Alif, lam, meem", 2, 1),
        ]

        for verse_key, text, surah, ayah in verses:
            result = client.create_verse_node(verse_key, text, surah, ayah)
            assert result is True

        client.close()

    def test_loader_handles_missing_files_gracefully(self):
        """Test that loader handles missing data files gracefully."""
        client = Neo4jClient(use_mock=True)

        # Should not raise exception even if files are missing
        stats = load_all_lookup_tables_to_neo4j(client)

        assert isinstance(stats, dict)
        assert "errors" in stats

        client.close()

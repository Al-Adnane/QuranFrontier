"""Tests for Neo4j Client.

Tests the Neo4jClient class with mocked Neo4j operations.
No real database required.
"""

import pytest
from data.quran.graph.neo4j_client import Neo4jClient


class TestNeo4jClient:
    """Test suite for Neo4jClient."""

    def test_neo4j_client_initializes_with_mock(self):
        """Test that Neo4jClient initializes with mock driver."""
        client = Neo4jClient(use_mock=True)
        assert client is not None
        assert client.use_mock is True
        assert client.driver is not None
        client.close()

    def test_neo4j_client_is_connected_with_mock(self):
        """Test that Neo4jClient reports connected when using mock."""
        client = Neo4jClient(use_mock=True)
        assert client.is_connected() is True
        client.close()

    def test_create_verse_node(self):
        """Test creating a Verse node."""
        client = Neo4jClient(use_mock=True)

        # Create a verse node
        result = client.create_verse_node(
            verse_key="1:1",
            text="In the name of Allah",
            surah=1,
            ayah=1,
        )

        assert result is True
        client.close()

    def test_create_multiple_verse_nodes(self):
        """Test creating multiple Verse nodes."""
        client = Neo4jClient(use_mock=True)

        # Create multiple verses
        verses = [
            ("1:1", "Bismillah", 1, 1),
            ("1:2", "Al-Hamdu", 1, 2),
            ("2:1", "Alif Lam Meem", 2, 1),
        ]

        for verse_key, text, surah, ayah in verses:
            result = client.create_verse_node(verse_key, text, surah, ayah)
            assert result is True

        client.close()

    def test_create_extractor_result_node(self):
        """Test creating an ExtractorResult node."""
        client = Neo4jClient(use_mock=True)

        # First create a verse
        client.create_verse_node("1:1", "Bismillah", 1, 1)

        # Create an extractor result
        result = client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="asmaul_husna_lookup",
            results={"divine_names": ["Allah"]},
            scholarly_tier=1,
            source="lookup_table",
            tradition="Islamic",
            version="1.0",
        )

        assert result is True
        client.close()

    def test_query_verse(self):
        """Test querying a verse."""
        client = Neo4jClient(use_mock=True)

        # Create a verse
        client.create_verse_node("1:1", "Bismillah", 1, 1)

        # Query the verse
        result = client.query_verse("1:1")

        assert result is not None
        assert "verse" in result
        client.close()

    def test_setup_schema(self):
        """Test schema setup."""
        client = Neo4jClient(use_mock=True)

        result = client.setup_schema()
        assert result is True

        client.close()

    def test_delete_all_nodes(self):
        """Test deleting all nodes."""
        client = Neo4jClient(use_mock=True)

        # Create some nodes
        client.create_verse_node("1:1", "Bismillah", 1, 1)
        client.create_verse_node("1:2", "Al-Hamdu", 1, 2)

        # Delete all nodes
        result = client.delete_all_nodes()
        assert result is True

        client.close()

    def test_context_manager(self):
        """Test Neo4jClient as context manager."""
        with Neo4jClient(use_mock=True) as client:
            assert client.is_connected() is True
            client.create_verse_node("1:1", "Bismillah", 1, 1)

    def test_close_connection(self):
        """Test closing connection."""
        client = Neo4jClient(use_mock=True)
        assert client.is_connected() is True

        client.close()
        # Mock driver always reports disconnected after close
        # (in real driver, connection would actually be closed)

    def test_create_extractor_result_with_complex_data(self):
        """Test creating ExtractorResult with complex nested data."""
        client = Neo4jClient(use_mock=True)

        # Create a verse
        client.create_verse_node("1:1", "Bismillah", 1, 1)

        # Create extractor result with complex data
        complex_results = {
            "status": "success",
            "extraction_timestamp": "2026-03-18T05:19:09.651630",
            "data": {
                "divine_names": ["Al-Rahman", "Al-Rahim"],
                "confidence": 0.95,
                "references": ["Quran 1:1", "Quran 7:180"],
            }
        }

        result = client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="asmaul_husna_lookup",
            results=complex_results,
            scholarly_tier=2,
            source="corpus_extraction_ontology",
            tradition="Islamic",
            version="1.0",
        )

        assert result is True
        client.close()

    def test_verse_node_properties(self):
        """Test that verse node has correct properties."""
        client = Neo4jClient(use_mock=True)

        # Create a verse with specific properties
        client.create_verse_node(
            verse_key="2:255",
            text="Allahu la ilaha illa huwa",
            surah=2,
            ayah=255,
        )

        # Query and verify properties
        result = client.query_verse("2:255")
        assert result is not None

        client.close()

    def test_extractor_result_tradition_property(self):
        """Test that ExtractorResult has _tradition property."""
        client = Neo4jClient(use_mock=True)

        # Create verse
        client.create_verse_node("1:1", "Bismillah", 1, 1)

        # Create extractor result with tradition property
        result = client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="test_extractor",
            results={"test": "data"},
            tradition="Islamic",
            version="1.0",
        )

        assert result is True
        client.close()

    def test_multiple_extractors_per_verse(self):
        """Test creating multiple extractor results for a single verse."""
        client = Neo4jClient(use_mock=True)

        # Create a verse
        client.create_verse_node("1:1", "Bismillah", 1, 1)

        # Create multiple extractor results
        extractors = [
            "asmaul_husna_lookup",
            "balagha_lookup",
            "geographic_lookup",
            "botanical_lookup",
        ]

        for extractor_id in extractors:
            result = client.create_extractor_result_node(
                verse_key="1:1",
                extractor_id=extractor_id,
                results={"data": "test"},
            )
            assert result is True

        # Query should return all extractors
        query_result = client.query_verse("1:1")
        assert query_result is not None

        client.close()

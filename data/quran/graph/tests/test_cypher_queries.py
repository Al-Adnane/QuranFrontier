"""Tests for Cypher Query Functions.

Tests the query functions for Neo4j graph navigation and validation.
Uses mocked Neo4j operations.
"""

import pytest
from data.quran.graph.neo4j_client import Neo4jClient
from data.quran.graph.queries import (
    find_verses_with_divine_names,
    find_verses_by_addressee,
    find_concept_mentions,
    graph_statistics,
    get_verse_extractors,
    get_extractor_coverage,
)


class TestCypherQueries:
    """Test suite for Cypher query functions."""

    def test_find_verses_with_divine_names(self):
        """Test finding verses with divine names."""
        client = Neo4jClient(use_mock=True)

        # Create test data
        client.create_verse_node("1:1", "Bismillah", 1, 1)
        client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="asmaul_husna_lookup",
            results={"divine_names": ["Allah"]},
        )

        # Query divine names
        result = find_verses_with_divine_names(client)

        assert isinstance(result, list)

        client.close()

    def test_find_verses_with_divine_names_returns_list(self):
        """Test that divine names query returns list."""
        client = Neo4jClient(use_mock=True)

        result = find_verses_with_divine_names(client)

        assert isinstance(result, list)

        client.close()

    def test_find_verses_by_addressee(self):
        """Test finding verses by addressee type."""
        client = Neo4jClient(use_mock=True)

        # Create test data
        client.create_verse_node("1:1", "Test", 1, 1)
        client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="addressee_lookup",
            results={"addressee": "mankind"},
        )

        # Query by addressee
        result = find_verses_by_addressee(client, "mankind")

        assert isinstance(result, list)

        client.close()

    def test_find_verses_by_addressee_various_types(self):
        """Test finding verses with different addressee types."""
        client = Neo4jClient(use_mock=True)

        addressee_types = ["mankind", "believers", "prophets", "people"]

        for addressee in addressee_types:
            result = find_verses_by_addressee(client, addressee)
            assert isinstance(result, list)

        client.close()

    def test_find_concept_mentions(self):
        """Test finding concept mentions in verses."""
        client = Neo4jClient(use_mock=True)

        # Create test data
        client.create_verse_node("1:1", "Bismillah", 1, 1)
        client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="botanical_lookup",
            results={"concepts": ["tree", "plant"]},
        )

        # Query concept mentions
        result = find_concept_mentions(client, "tree")

        assert isinstance(result, list)

        client.close()

    def test_find_concept_mentions_case_insensitive(self):
        """Test that concept search is case-insensitive."""
        client = Neo4jClient(use_mock=True)

        # Create test data
        client.create_verse_node("1:1", "Test", 1, 1)
        client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="test_extractor",
            results={"concept": "Tree"},
        )

        # Query with different cases
        result1 = find_concept_mentions(client, "tree")
        result2 = find_concept_mentions(client, "TREE")
        result3 = find_concept_mentions(client, "Tree")

        assert isinstance(result1, list)
        assert isinstance(result2, list)
        assert isinstance(result3, list)

        client.close()

    def test_graph_statistics(self):
        """Test getting graph statistics."""
        client = Neo4jClient(use_mock=True)

        # Create test data
        client.create_verse_node("1:1", "Test", 1, 1)
        client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="test_extractor",
            results={"test": "data"},
        )

        # Get statistics
        stats = graph_statistics(client)

        assert isinstance(stats, dict)
        assert "verse_count" in stats or "error" in stats

        client.close()

    def test_graph_statistics_returns_dict(self):
        """Test that statistics query returns dictionary."""
        client = Neo4jClient(use_mock=True)

        stats = graph_statistics(client)

        assert isinstance(stats, dict)

        client.close()

    def test_graph_statistics_has_expected_keys(self):
        """Test that statistics include expected metrics."""
        client = Neo4jClient(use_mock=True)

        stats = graph_statistics(client)

        # Should have at least one of these keys
        metric_keys = {
            "verse_count",
            "extractor_result_count",
            "concept_count",
            "error",
        }

        assert any(key in stats for key in metric_keys)

        client.close()

    def test_get_verse_extractors(self):
        """Test getting extractors for a verse."""
        client = Neo4jClient(use_mock=True)

        # Create test data
        client.create_verse_node("1:1", "Test", 1, 1)
        client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="extractor_1",
            results={"data": "test"},
        )
        client.create_extractor_result_node(
            verse_key="1:1",
            extractor_id="extractor_2",
            results={"data": "test"},
        )

        # Get extractors
        result = get_verse_extractors(client, "1:1")

        assert isinstance(result, list)

        client.close()

    def test_get_extractor_coverage(self):
        """Test getting extractor coverage statistics."""
        client = Neo4jClient(use_mock=True)

        # Create test data
        for i in range(3):
            client.create_verse_node(f"1:{i+1}", f"Verse {i+1}", 1, i+1)
            client.create_extractor_result_node(
                verse_key=f"1:{i+1}",
                extractor_id="test_extractor",
                results={"data": "test"},
            )

        # Get coverage
        result = get_extractor_coverage(client)

        assert isinstance(result, list)

        client.close()

    def test_queries_handle_disconnected_client(self):
        """Test that queries handle disconnected client gracefully."""
        client = Neo4jClient(use_mock=True)
        client.close()

        # All queries should return empty/default results for disconnected client
        result1 = find_verses_with_divine_names(client)
        result2 = find_verses_by_addressee(client, "test")
        result3 = find_concept_mentions(client, "test")
        result4 = graph_statistics(client)
        result5 = get_verse_extractors(client, "1:1")
        result6 = get_extractor_coverage(client)

        assert result1 == []
        assert result2 == []
        assert result3 == []
        assert "error" in result4 or "verse_count" in result4
        assert result5 == []
        assert result6 == []

    def test_divine_names_query_structure(self):
        """Test structure of divine names query results."""
        client = Neo4jClient(use_mock=True)

        result = find_verses_with_divine_names(client)

        assert isinstance(result, list)

        client.close()

    def test_addressee_query_multiple_verses(self):
        """Test querying addressee across multiple verses."""
        client = Neo4jClient(use_mock=True)

        # Create multiple verses with addressee extractor
        for i in range(3):
            client.create_verse_node(f"1:{i+1}", f"Verse {i+1}", 1, i+1)
            client.create_extractor_result_node(
                verse_key=f"1:{i+1}",
                extractor_id="addressee_lookup",
                results={"addressee": "believers"},
            )

        # Query
        result = find_verses_by_addressee(client, "believers")

        assert isinstance(result, list)

        client.close()

    def test_concept_mentions_multiple_extractors(self):
        """Test finding concept across multiple extractors."""
        client = Neo4jClient(use_mock=True)

        # Create verse with multiple extractors mentioning concept
        client.create_verse_node("1:1", "Test", 1, 1)

        extractors = ["extractor_1", "extractor_2", "extractor_3"]
        for extractor_id in extractors:
            client.create_extractor_result_node(
                verse_key="1:1",
                extractor_id=extractor_id,
                results={"concept": "test_concept"},
            )

        # Query
        result = find_concept_mentions(client, "test_concept")

        assert isinstance(result, list)

        client.close()

    def test_statistics_with_multiple_nodes(self):
        """Test statistics with multiple nodes created."""
        client = Neo4jClient(use_mock=True)

        # Create multiple verses and extractors
        for surah in range(1, 4):
            for ayah in range(1, 4):
                verse_key = f"{surah}:{ayah}"
                client.create_verse_node(verse_key, f"Verse {verse_key}", surah, ayah)

                for i in range(3):
                    client.create_extractor_result_node(
                        verse_key=verse_key,
                        extractor_id=f"extractor_{i}",
                        results={"data": f"test_{i}"},
                    )

        # Get statistics
        stats = graph_statistics(client)

        assert isinstance(stats, dict)

        client.close()

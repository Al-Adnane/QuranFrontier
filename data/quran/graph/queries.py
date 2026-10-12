"""Cypher Query Functions for Neo4j Knowledge Graph.

Provides query functions for semantic navigation and validation of the Quran graph.
"""

import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


def find_verses_with_divine_names(neo4j_client: "Neo4jClient") -> List[Dict[str, Any]]:
    """Find verses with asmaul_husna (divine names) concepts.

    Args:
        neo4j_client: Neo4jClient instance

    Returns:
        List of verses with divine name concepts
    """
    if not neo4j_client or not neo4j_client.is_connected():
        logger.warning("Neo4j client not connected")
        return []

    try:
        with neo4j_client.driver.session() as session:
            query = """
                MATCH (v:Verse)-[:EXTRACTED_BY]->(e:ExtractorResult)
                WHERE e.extractor_id = "asmaul_husna_lookup"
                RETURN DISTINCT v.verse_key as verse_key, v.text as text,
                       count(e) as extractor_count
                ORDER BY v.verse_key
            """
            result = session.run(query)
            records = [dict(record) for record in result]
            logger.info(f"Found {len(records)} verses with divine names")
            return records
    except Exception as e:
        logger.error(f"Query failed: {e}")
        return []


def find_verses_by_addressee(neo4j_client: "Neo4jClient", addressee_type: str) -> List[Dict[str, Any]]:
    """Find verses by addressee type.

    Args:
        neo4j_client: Neo4jClient instance
        addressee_type: Type of addressee (e.g., "mankind", "believers")

    Returns:
        List of verses with matching addressee type
    """
    if not neo4j_client or not neo4j_client.is_connected():
        logger.warning("Neo4j client not connected")
        return []

    try:
        with neo4j_client.driver.session() as session:
            query = """
                MATCH (v:Verse)-[:EXTRACTED_BY]->(e:ExtractorResult)
                WHERE e.extractor_id = "addressee_lookup"
                AND e.results CONTAINS $addressee_type
                RETURN DISTINCT v.verse_key as verse_key, v.text as text,
                       e.extractor_id as extractor, e.results as results
                ORDER BY v.verse_key
            """
            result = session.run(query, addressee_type=addressee_type)
            records = [dict(record) for record in result]
            logger.info(f"Found {len(records)} verses with addressee type '{addressee_type}'")
            return records
    except Exception as e:
        logger.error(f"Query failed: {e}")
        return []


def find_concept_mentions(neo4j_client: "Neo4jClient", concept_name: str) -> List[Dict[str, Any]]:
    """Find where a concept appears in verses.

    Args:
        neo4j_client: Neo4jClient instance
        concept_name: Name of the concept to search for

    Returns:
        List of verses mentioning the concept
    """
    if not neo4j_client or not neo4j_client.is_connected():
        logger.warning("Neo4j client not connected")
        return []

    try:
        with neo4j_client.driver.session() as session:
            query = """
                MATCH (v:Verse)-[:EXTRACTED_BY]->(e:ExtractorResult)
                WHERE toLower(e.results) CONTAINS toLower($concept_name)
                RETURN DISTINCT v.verse_key as verse_key, v.surah as surah,
                       v.ayah as ayah, e.extractor_id as extractor
                ORDER BY v.surah, v.ayah
            """
            result = session.run(query, concept_name=concept_name)
            records = [dict(record) for record in result]
            logger.info(f"Found {len(records)} verses mentioning concept '{concept_name}'")
            return records
    except Exception as e:
        logger.error(f"Query failed: {e}")
        return []


def graph_statistics(neo4j_client: "Neo4jClient") -> Dict[str, Any]:
    """Get overall graph statistics.

    Returns statistics about the knowledge graph including node counts,
    relationship counts, and extractor coverage.

    Args:
        neo4j_client: Neo4jClient instance

    Returns:
        Dictionary with graph statistics
    """
    if not neo4j_client or not neo4j_client.is_connected():
        logger.warning("Neo4j client not connected")
        return {
            "verse_count": 0,
            "extractor_result_count": 0,
            "concept_count": 0,
            "extracted_by_relationships": 0,
            "error": "Not connected"
        }

    stats = {}

    try:
        with neo4j_client.driver.session() as session:
            # Count verses
            result = session.run("MATCH (v:Verse) RETURN count(v) as count")
            record = result.single()
            stats["verse_count"] = record["count"] if record else 0

            # Count extractor results
            result = session.run("MATCH (e:ExtractorResult) RETURN count(e) as count")
            record = result.single()
            stats["extractor_result_count"] = record["count"] if record else 0

            # Count concepts
            result = session.run("MATCH (c:Concept) RETURN count(c) as count")
            record = result.single()
            stats["concept_count"] = record["count"] if record else 0

            # Count EXTRACTED_BY relationships
            result = session.run("MATCH ()-[r:EXTRACTED_BY]->() RETURN count(r) as count")
            record = result.single()
            stats["extracted_by_relationships"] = record["count"] if record else 0

            # Count verses with extractors
            result = session.run("""
                MATCH (v:Verse)-[:EXTRACTED_BY]->(:ExtractorResult)
                RETURN count(DISTINCT v) as count
            """)
            record = result.single()
            stats["verses_with_extractors"] = record["count"] if record else 0

            # Average extractors per verse
            if stats["verse_count"] > 0 and stats["extractor_result_count"] > 0:
                stats["avg_extractors_per_verse"] = round(
                    stats["extractor_result_count"] / stats["verse_count"],
                    2
                )
            else:
                stats["avg_extractors_per_verse"] = 0

            logger.info(f"Graph statistics: {stats}")

    except Exception as e:
        logger.error(f"Failed to get graph statistics: {e}")
        stats["error"] = str(e)

    return stats


def get_verse_extractors(neo4j_client: "Neo4jClient", verse_key: str) -> List[Dict[str, Any]]:
    """Get all extractors for a specific verse.

    Args:
        neo4j_client: Neo4jClient instance
        verse_key: Verse key (e.g., "1:1")

    Returns:
        List of extractor results for the verse
    """
    if not neo4j_client or not neo4j_client.is_connected():
        logger.warning("Neo4j client not connected")
        return []

    try:
        with neo4j_client.driver.session() as session:
            query = """
                MATCH (v:Verse {verse_key: $verse_key})-[:EXTRACTED_BY]->(e:ExtractorResult)
                RETURN e.extractor_id as extractor_id, e.results as results,
                       e._tradition as tradition, e._version as version
                ORDER BY e.extractor_id
            """
            result = session.run(query, verse_key=verse_key)
            records = [dict(record) for record in result]
            logger.info(f"Found {len(records)} extractors for verse {verse_key}")
            return records
    except Exception as e:
        logger.error(f"Query failed: {e}")
        return []


def get_extractor_coverage(neo4j_client: "Neo4jClient") -> List[Dict[str, Any]]:
    """Get coverage statistics for each extractor.

    Returns count of verses processed by each extractor.

    Args:
        neo4j_client: Neo4jClient instance

    Returns:
        List of extractor coverage statistics
    """
    if not neo4j_client or not neo4j_client.is_connected():
        logger.warning("Neo4j client not connected")
        return []

    try:
        with neo4j_client.driver.session() as session:
            query = """
                MATCH (v:Verse)-[:EXTRACTED_BY]->(e:ExtractorResult)
                WITH e.extractor_id as extractor_id, count(DISTINCT v) as verse_count
                RETURN extractor_id, verse_count
                ORDER BY verse_count DESC
            """
            result = session.run(query)
            records = [dict(record) for record in result]
            logger.info(f"Found coverage for {len(records)} extractors")
            return records
    except Exception as e:
        logger.error(f"Query failed: {e}")
        return []

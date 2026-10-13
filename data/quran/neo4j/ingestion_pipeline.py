"""Neo4j Ingestion Pipeline for Quranic Concepts and Traditions.

Ingests verses, extractors, concepts, and relationships from the corpus extraction
ontology into a Neo4j knowledge graph. Handles verse loading from metadata,
concept loading from verse_to_concepts.json, and relationship creation.

Default Neo4j configuration:
  - URI: bolt://localhost:7687
  - User: neo4j
  - Password: password

The pipeline gracefully handles Neo4j unavailability.
"""

import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import asdict

try:
    from neo4j import GraphDatabase
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False

from data.quran.neo4j.graph_schema import (
    NodeType,
    RelationshipType,
    VerseNodeProperties,
    ConceptNodeProperties,
    TraditionNodeProperties,
    ConceptRelationshipProperties,
    TraditionLabel,
    ConfidenceLevel,
    QUERY_TEMPLATES,
)

logger = logging.getLogger(__name__)


class Neo4jConnection:
    """Manages Neo4j driver lifecycle."""

    def __init__(
        self,
        uri: str = "bolt://localhost:7687",
        user: str = "neo4j",
        password: str = "password",
    ):
        """Initialize Neo4j connection.

        Args:
            uri: Neo4j connection URI
            user: Authentication username
            password: Authentication password

        Raises:
            Exception: If connection fails and Neo4j is not running
        """
        if not NEO4J_AVAILABLE:
            raise ImportError("neo4j package not installed")

        try:
            self.driver = GraphDatabase.driver(uri, auth=(user, password))
            self.driver.verify_connectivity()
            logger.info(f"Connected to Neo4j at {uri}")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j at {uri}: {e}")
            raise

    def close(self):
        """Close the Neo4j driver."""
        if self.driver:
            self.driver.close()
            logger.info("Closed Neo4j connection")


class VerseLoader:
    """Loads Quranic verses into Neo4j."""

    def __init__(self, driver):
        """Initialize verse loader.

        Args:
            driver: Neo4j driver instance
        """
        self.driver = driver
        self.verses_ingested = 0

    def ingest_verses(self, verses: List[Dict[str, Any]]) -> int:
        """Ingest verses into Neo4j.

        Args:
            verses: List of verse dictionaries with surah, ayah, text, full_reference

        Returns:
            Number of verses ingested
        """
        if not verses:
            return 0

        with self.driver.session() as session:
            for verse in verses:
                try:
                    # Create Verse node
                    query = """
                        CREATE (v:Verse {
                            surah: $surah,
                            ayah: $ayah,
                            text: $text,
                            full_reference: $full_reference
                        })
                    """
                    session.run(
                        query,
                        surah=verse.get("surah"),
                        ayah=verse.get("ayah"),
                        text=verse.get("text", ""),
                        full_reference=verse.get("full_reference", ""),
                    )
                    self.verses_ingested += 1
                except Exception as e:
                    logger.warning(f"Failed to ingest verse {verse.get('full_reference')}: {e}")

        return self.verses_ingested

    def query_verse_count(self) -> int:
        """Query total number of Verse nodes in database.

        Returns:
            Count of Verse nodes
        """
        try:
            with self.driver.session() as session:
                result = session.run(QUERY_TEMPLATES["count_verses"])
                # Handle both real Result objects and lists (from mocks)
                if isinstance(result, list):
                    record = result[0] if result else None
                else:
                    record = result.single()
                return record["count"] if record else 0
        except Exception as e:
            logger.warning(f"Failed to query verse count: {e}")
            return 0


class ConceptLoader:
    """Loads extracted concepts into Neo4j."""

    def __init__(self, driver):
        """Initialize concept loader.

        Args:
            driver: Neo4j driver instance
        """
        self.driver = driver
        self.concepts_ingested = 0
        self.relationships_created = 0

    def ingest_concepts(self, concepts: List[Dict[str, Any]]) -> int:
        """Ingest concepts into Neo4j.

        Args:
            concepts: List of concept dictionaries

        Returns:
            Number of concepts ingested
        """
        if not concepts:
            return 0

        with self.driver.session() as session:
            for concept in concepts:
                try:
                    # Default tradition to Islamic if not specified
                    tradition = concept.get("tradition", "Islamic")
                    tradition_label = TraditionLabel[tradition.upper()]

                    # Determine confidence level - use SCHOLARLY_CONSENSUS as default
                    confidence_confidence = concept.get("confidence_level")
                    if confidence_confidence:
                        try:
                            conf_level = ConfidenceLevel[confidence_confidence.upper()]
                        except (KeyError, AttributeError):
                            conf_level = ConfidenceLevel.SCHOLARLY_CONSENSUS
                    else:
                        conf_level = ConfidenceLevel.SCHOLARLY_CONSENSUS

                    # Create Concept node
                    query = """
                        CREATE (c:Concept {
                            name: $name,
                            type: $type,
                            _tradition: $tradition,
                            _confidence_level: $confidence_level,
                            _extraction_version: $extraction_version
                        })
                    """
                    session.run(
                        query,
                        name=concept.get("concept_name", concept.get("name")),
                        type=concept.get("domain", concept.get("type", "")),
                        tradition=tradition_label.value,
                        confidence_level=conf_level.value,
                        extraction_version="1.0",
                    )
                    self.concepts_ingested += 1
                except Exception as e:
                    logger.warning(f"Failed to ingest concept {concept.get('concept_name', concept.get('name'))}: {e}")

        return self.concepts_ingested

    def ingest_verse_concept_relationships(
        self, relationships: List[Dict[str, Any]]
    ) -> int:
        """Ingest verse-concept relationships.

        Args:
            relationships: List of relationship dictionaries

        Returns:
            Number of relationships created
        """
        if not relationships:
            return 0

        with self.driver.session() as session:
            for rel in relationships:
                try:
                    # Parse verse reference
                    verse_ref = rel.get("verse_id", "")
                    concept_id = rel.get("concept_id", "")

                    if not verse_ref or not concept_id:
                        continue

                    # Extract surah and ayah from verse reference
                    try:
                        parts = verse_ref.split(":")
                        surah = int(parts[0])
                        ayah = int(parts[1])
                    except (ValueError, IndexError):
                        logger.warning(f"Invalid verse reference: {verse_ref}")
                        continue

                    # Create HAS_CONCEPT relationship
                    query = """
                        MATCH (v:Verse {surah: $surah, ayah: $ayah})
                        MATCH (c:Concept {name: $concept_name})
                        CREATE (v)-[r:HAS_CONCEPT {
                            confidence: $confidence,
                            source: $source
                        }]->(c)
                    """
                    session.run(
                        query,
                        surah=surah,
                        ayah=ayah,
                        concept_name=rel.get("concept_name", concept_id),
                        confidence=rel.get("confidence", 0.0),
                        source=rel.get("extractor", "unknown"),
                    )
                    self.relationships_created += 1
                except Exception as e:
                    logger.warning(f"Failed to create relationship for {verse_ref}: {e}")

        return self.relationships_created

    def ingest_from_json_file(self, filepath: str) -> Tuple[int, int]:
        """Ingest concepts and relationships from verse_to_concepts.json.

        Args:
            filepath: Path to verse_to_concepts.json file

        Returns:
            Tuple of (concepts_ingested, relationships_created)
        """
        try:
            with open(filepath, "r") as f:
                data = json.load(f)

            # Extract and ingest concepts from all mappings
            all_concepts = []
            all_relationships = []

            for mapping in data.get("verse_concept_mappings", []):
                verse_id = mapping.get("verse_id")
                concepts = mapping.get("concepts", [])

                for concept in concepts:
                    # Add concept if not already added
                    concept_name = concept.get("concept_name")
                    if concept_name and not any(c.get("concept_name") == concept_name for c in all_concepts):
                        all_concepts.append(concept)

                    # Create relationship
                    all_relationships.append({
                        "verse_id": verse_id,
                        "concept_id": concept.get("concept_id"),
                        "concept_name": concept_name,
                        "confidence": concept.get("mapping_confidence", 0.0),
                        "extractor": "corpus_extraction_ontology",
                    })

            # Ingest all concepts
            self.ingest_concepts(all_concepts)

            # Ingest all relationships
            self.ingest_verse_concept_relationships(all_relationships)

            logger.info(f"Ingested from {filepath}: {self.concepts_ingested} concepts, {self.relationships_created} relationships")
            return self.concepts_ingested, self.relationships_created

        except Exception as e:
            logger.error(f"Failed to ingest from JSON file {filepath}: {e}")
            return 0, 0

    def query_concept_count(self) -> int:
        """Query total number of Concept nodes in database.

        Returns:
            Count of Concept nodes
        """
        try:
            with self.driver.session() as session:
                result = session.run(QUERY_TEMPLATES["count_concepts"])
                # Handle both real Result objects and lists (from mocks)
                if isinstance(result, list):
                    record = result[0] if result else None
                else:
                    record = result.single()
                return record["count"] if record else 0
        except Exception as e:
            logger.warning(f"Failed to query concept count: {e}")
            return 0

    def query_relationship_count(self) -> int:
        """Query total number of HAS_CONCEPT relationships in database.

        Returns:
            Count of relationships
        """
        try:
            with self.driver.session() as session:
                result = session.run(QUERY_TEMPLATES["count_relationships"])
                # Handle both real Result objects and lists (from mocks)
                if isinstance(result, list):
                    record = result[0] if result else None
                else:
                    record = result.single()
                return record["count"] if record else 0
        except Exception as e:
            logger.warning(f"Failed to query relationship count: {e}")
            return 0


class TraditionLoader:
    """Loads tradition nodes into Neo4j."""

    def __init__(self, driver):
        """Initialize tradition loader.

        Args:
            driver: Neo4j driver instance
        """
        self.driver = driver
        self.traditions_ingested = 0

    def ingest_traditions(self) -> int:
        """Ingest all major tradition nodes.

        Returns:
            Number of traditions ingested
        """
        traditions = [
            {
                "name": TraditionLabel.ISLAMIC,
                "description": "Islamic theological and jurisprudential tradition",
            },
            {
                "name": TraditionLabel.BIBLICAL,
                "description": "Biblical tradition from Jewish and Christian sources",
            },
            {
                "name": TraditionLabel.JEWISH,
                "description": "Jewish exegetical and halakhic tradition",
            },
            {
                "name": TraditionLabel.GREEK,
                "description": "Greek philosophical and mythological tradition",
            },
        ]

        with self.driver.session() as session:
            for tradition in traditions:
                try:
                    query = """
                        CREATE (t:Tradition {
                            name: $name,
                            description: $description
                        })
                    """
                    session.run(
                        query,
                        name=tradition["name"].value,
                        description=tradition["description"],
                    )
                    self.traditions_ingested += 1
                except Exception as e:
                    logger.warning(f"Failed to ingest tradition {tradition['name'].value}: {e}")

        return self.traditions_ingested


class IngestionPipeline:
    """Complete ingestion pipeline for Neo4j knowledge graph."""

    def __init__(
        self,
        uri: str = "bolt://localhost:7687",
        user: str = "neo4j",
        password: str = "password",
    ):
        """Initialize ingestion pipeline.

        Args:
            uri: Neo4j connection URI
            user: Authentication username
            password: Authentication password

        Raises:
            Exception: If Neo4j connection fails
        """
        if not NEO4J_AVAILABLE:
            raise ImportError("neo4j package not installed. Install with: pip install neo4j")

        self.connection = Neo4jConnection(uri, user, password)
        self.driver = self.connection.driver
        self.verse_loader = VerseLoader(self.driver)
        self.concept_loader = ConceptLoader(self.driver)
        self.tradition_loader = TraditionLoader(self.driver)

    def ingest_all(
        self,
        verses: Optional[List[Dict[str, Any]]] = None,
        concepts_json_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Run complete ingestion pipeline.

        Args:
            verses: List of verse dictionaries to ingest
            concepts_json_path: Path to verse_to_concepts.json file

        Returns:
            Dictionary with ingestion statistics
        """
        stats = {
            "verses_ingested": 0,
            "concepts_ingested": 0,
            "relationships_created": 0,
            "traditions_ingested": 0,
        }

        try:
            # Ingest traditions first
            stats["traditions_ingested"] = self.tradition_loader.ingest_traditions()

            # Ingest verses if provided
            if verses:
                stats["verses_ingested"] = self.verse_loader.ingest_verses(verses)

            # Ingest concepts from JSON if provided
            if concepts_json_path and Path(concepts_json_path).exists():
                c, r = self.concept_loader.ingest_from_json_file(concepts_json_path)
                stats["concepts_ingested"] = c
                stats["relationships_created"] = r

            logger.info(f"Ingestion completed: {stats}")
            return stats

        except Exception as e:
            logger.error(f"Ingestion pipeline error: {e}")
            raise

    def query_statistics(self) -> Dict[str, Any]:
        """Query and return graph statistics.

        Returns:
            Dictionary with verse and concept counts
        """
        return {
            "verse_count": self.verse_loader.query_verse_count(),
            "concept_count": self.concept_loader.query_concept_count(),
            "relationship_count": self.concept_loader.query_relationship_count(),
        }

    def close(self):
        """Close the pipeline and Neo4j connection."""
        self.connection.close()

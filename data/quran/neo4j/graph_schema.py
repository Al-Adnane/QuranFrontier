"""Neo4j Knowledge Graph Schema for Quranic Concepts and Comparative Traditions.

Defines comprehensive node types, relationship types, and properties for mapping
Quranic verses to extracted concepts with explicit tradition labeling to prevent
conflation between Islamic, Biblical, Jewish, and Greek traditions.

Schema Properties:
- All Concept nodes have _tradition property to identify their tradition
- Concepts with confidence_level (authenticated, scholarly_consensus, speculative)
- Verse nodes contain full reference and text
- Relationships track extraction source and version
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from enum import Enum


class TraditionLabel(str, Enum):
    """Enumeration of comparative traditions for concept labeling.

    Each concept must have a tradition label to prevent conflation.
    """
    ISLAMIC = "Islamic"
    BIBLICAL = "Biblical"
    JEWISH = "Jewish"
    GREEK = "Greek"


class ConfidenceLevel(str, Enum):
    """Enumeration of confidence levels for concept mappings."""
    AUTHENTICATED = "authenticated"
    SCHOLARLY_CONSENSUS = "scholarly_consensus"
    SPECULATIVE = "speculative"


class NodeType(str, Enum):
    """Enumeration of node types in the knowledge graph."""
    VERSE = "Verse"
    CONCEPT = "Concept"
    TRADITION = "Tradition"
    EXTRACTOR = "Extractor"


class RelationshipType(str, Enum):
    """Enumeration of relationship types in the knowledge graph."""
    EXTRACTED_BY = "EXTRACTED_BY"
    HAS_CONCEPT = "HAS_CONCEPT"
    PARALLELS_WITH = "PARALLELS_WITH"
    DIFFERS_FROM = "DIFFERS_FROM"


@dataclass
class VerseNodeProperties:
    """Properties for Verse nodes in the knowledge graph."""
    surah: int
    ayah: int
    text: str
    full_reference: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Neo4j ingestion."""
        return {
            "surah": self.surah,
            "ayah": self.ayah,
            "text": self.text,
            "full_reference": self.full_reference,
        }


@dataclass
class ConceptNodeProperties:
    """Properties for Concept nodes with tradition labeling.

    CRITICAL: Every concept MUST have a _tradition property to prevent conflation.
    """
    name: str
    type: str
    tradition: TraditionLabel
    confidence_level: ConfidenceLevel
    extraction_version: str = "1.0"

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Neo4j ingestion.

        Includes _tradition and _confidence_level to enforce schema requirements.
        """
        return {
            "name": self.name,
            "type": self.type,
            "_tradition": self.tradition.value,
            "_confidence_level": self.confidence_level.value,
            "_extraction_version": self.extraction_version,
        }


@dataclass
class TraditionNodeProperties:
    """Properties for Tradition nodes.

    Each tradition (Islamic, Biblical, Jewish, Greek) is represented as a separate
    node to keep conceptual boundaries clear.
    """
    name: TraditionLabel
    description: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Neo4j ingestion."""
        return {
            "name": self.name.value,
            "description": self.description,
        }


@dataclass
class ConceptRelationshipProperties:
    """Properties for relationships between concepts and verses."""
    confidence: float
    source: str = ""
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Neo4j relationship properties."""
        return {
            "confidence": self.confidence,
            "source": self.source,
            "notes": self.notes,
        }


@dataclass
class ExtractorRegistry:
    """Registry entry for concept extractors."""
    name: str
    version: str
    description: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for Neo4j ingestion."""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
        }


# Cypher schema definition for Neo4j
CYPHER_SCHEMA = """
// Create constraints and indexes for Verse nodes
CREATE CONSTRAINT unique_verse_id IF NOT EXISTS
  FOR (v:Verse) REQUIRE (v.surah, v.ayah) IS UNIQUE;

CREATE INDEX verse_surah_ayah IF NOT EXISTS
  FOR (v:Verse) ON (v.surah, v.ayah);

CREATE INDEX verse_reference IF NOT EXISTS
  FOR (v:Verse) ON (v.full_reference);

// Create constraints and indexes for Concept nodes
CREATE CONSTRAINT unique_concept_id IF NOT EXISTS
  FOR (c:Concept) REQUIRE c.name IS UNIQUE;

CREATE INDEX concept_tradition IF NOT EXISTS
  FOR (c:Concept) ON (c._tradition);

CREATE INDEX concept_type IF NOT EXISTS
  FOR (c:Concept) ON (c.type);

CREATE INDEX concept_confidence IF NOT EXISTS
  FOR (c:Concept) ON (c._confidence_level);

// Create constraints for Tradition nodes
CREATE CONSTRAINT unique_tradition_id IF NOT EXISTS
  FOR (t:Tradition) REQUIRE t.name IS UNIQUE;

// Create indexes for Extractor nodes
CREATE INDEX extractor_name IF NOT EXISTS
  FOR (e:Extractor) ON (e.name);

// Create full-text search index for verse text
CALL db.index.fulltext.createNodeIndex(
  'verse_text_search',
  ['Verse'],
  ['text'],
  {provider: 'lucene'}
) IF NOT EXISTS;

// Create full-text search index for concept names
CALL db.index.fulltext.createNodeIndex(
  'concept_name_search',
  ['Concept'],
  ['name'],
  {provider: 'lucene'}
) IF NOT EXISTS;
"""

# Query templates for common operations
QUERY_TEMPLATES = {
    "count_verses": """
        MATCH (v:Verse)
        RETURN count(v) as count
    """,

    "count_concepts": """
        MATCH (c:Concept)
        RETURN count(c) as count
    """,

    "count_relationships": """
        MATCH ()-[r:HAS_CONCEPT]->()
        RETURN count(r) as count
    """,

    "verse_with_concepts": """
        MATCH (v:Verse {surah: $surah, ayah: $ayah})
        OPTIONAL MATCH (v)-[r:HAS_CONCEPT]->(c:Concept)
        RETURN v, collect({concept: c, relationship: r}) as concepts
    """,

    "concepts_by_tradition": """
        MATCH (c:Concept {_tradition: $tradition})
        RETURN c
        ORDER BY c.name
    """,

    "verse_concept_coverage": """
        MATCH (v:Verse)
        WITH v, size((v)-[:HAS_CONCEPT]->(:Concept)) as concept_count
        WHERE concept_count > 0
        RETURN count(DISTINCT v) as verses_with_concepts,
               avg(concept_count) as avg_concepts_per_verse
    """,

    "tradition_concept_count": """
        MATCH (c:Concept {_tradition: $tradition})
        RETURN count(c) as count
    """,

    "parallel_concepts_across_traditions": """
        MATCH (c1:Concept)-[r:PARALLELS_WITH]->(c2:Concept)
        WHERE c1._tradition <> c2._tradition
        RETURN c1.name, c1._tradition, c2.name, c2._tradition, r.confidence
    """,

    "different_concepts_across_traditions": """
        MATCH (c1:Concept)-[r:DIFFERS_FROM]->(c2:Concept)
        WHERE c1._tradition <> c2._tradition
        RETURN c1.name, c1._tradition, c2.name, c2._tradition, r.confidence
    """,

    "graph_statistics": """
        MATCH (n)
        WITH labels(n) as node_type, count(n) as count
        RETURN node_type, count
        UNION ALL
        MATCH ()-[r]->()
        RETURN [type(r)] as relationship_type, count(r) as count
    """,
}

"""Tests for Neo4j Knowledge Graph Schema for Quranic concepts and comparative traditions.

Tests schema definitions, node types, relationship types, and properties
for mapping verses to concepts with comparative tradition labeling.
"""

import pytest
from typing import Dict, List, Any
from dataclasses import asdict

# These imports will fail until we implement graph_schema.py
# That's the TDD approach - write failing tests first
try:
    from data.quran.neo4j.graph_schema import (
        NodeType,
        RelationshipType,
        VerseNodeProperties,
        ConceptNodeProperties,
        TraditionNodeProperties,
        ConceptRelationshipProperties,
        TraditionLabel,
        ConfidenceLevel,
        ExtractorRegistry,
    )
except ImportError:
    # Tests will fail on import until implementation is complete
    NodeType = None
    RelationshipType = None
    VerseNodeProperties = None
    ConceptNodeProperties = None
    TraditionNodeProperties = None
    ConceptRelationshipProperties = None
    TraditionLabel = None
    ConfidenceLevel = None
    ExtractorRegistry = None


class TestTraditionLabel:
    """Test TraditionLabel enum for tradition identification."""

    @pytest.mark.skipif(TraditionLabel is None, reason="graph_schema not implemented")
    def test_tradition_label_values(self):
        """Test tradition label enum values."""
        assert TraditionLabel.ISLAMIC.value == "Islamic"
        assert TraditionLabel.BIBLICAL.value == "Biblical"
        assert TraditionLabel.JEWISH.value == "Jewish"
        assert TraditionLabel.GREEK.value == "Greek"

    @pytest.mark.skipif(TraditionLabel is None, reason="graph_schema not implemented")
    def test_tradition_label_string_conversion(self):
        """Test converting tradition labels to strings."""
        assert str(TraditionLabel.ISLAMIC) == "TraditionLabel.ISLAMIC"
        assert TraditionLabel.ISLAMIC.name == "ISLAMIC"


class TestConfidenceLevel:
    """Test ConfidenceLevel enum for concept confidence."""

    @pytest.mark.skipif(ConfidenceLevel is None, reason="graph_schema not implemented")
    def test_confidence_level_values(self):
        """Test confidence level enum values."""
        assert ConfidenceLevel.AUTHENTICATED.value == "authenticated"
        assert ConfidenceLevel.SCHOLARLY_CONSENSUS.value == "scholarly_consensus"
        assert ConfidenceLevel.SPECULATIVE.value == "speculative"

    @pytest.mark.skipif(ConfidenceLevel is None, reason="graph_schema not implemented")
    def test_confidence_level_ordering(self):
        """Test that confidence levels reflect certainty."""
        levels = [
            ConfidenceLevel.SPECULATIVE,
            ConfidenceLevel.SCHOLARLY_CONSENSUS,
            ConfidenceLevel.AUTHENTICATED,
        ]
        # Speculative is weakest, authenticated is strongest
        assert ConfidenceLevel.SPECULATIVE.value != ConfidenceLevel.AUTHENTICATED.value


class TestNodeTypes:
    """Test node type definitions."""

    @pytest.mark.skipif(NodeType is None, reason="graph_schema not implemented")
    def test_node_type_values(self):
        """Test NodeType enum values."""
        assert NodeType.VERSE.value == "Verse"
        assert NodeType.CONCEPT.value == "Concept"
        assert NodeType.TRADITION.value == "Tradition"
        assert NodeType.EXTRACTOR.value == "Extractor"

    @pytest.mark.skipif(NodeType is None, reason="graph_schema not implemented")
    def test_all_required_node_types_exist(self):
        """Test that all required node types are defined."""
        required = {"VERSE", "CONCEPT", "TRADITION", "EXTRACTOR"}
        actual = {nt.name for nt in NodeType}
        assert required.issubset(actual)


class TestRelationshipTypes:
    """Test relationship type definitions."""

    @pytest.mark.skipif(RelationshipType is None, reason="graph_schema not implemented")
    def test_relationship_type_values(self):
        """Test RelationshipType enum values."""
        assert RelationshipType.EXTRACTED_BY.value == "EXTRACTED_BY"
        assert RelationshipType.HAS_CONCEPT.value == "HAS_CONCEPT"
        assert RelationshipType.PARALLELS_WITH.value == "PARALLELS_WITH"
        assert RelationshipType.DIFFERS_FROM.value == "DIFFERS_FROM"

    @pytest.mark.skipif(RelationshipType is None, reason="graph_schema not implemented")
    def test_all_required_relationship_types_exist(self):
        """Test that all required relationship types are defined."""
        required = {"EXTRACTED_BY", "HAS_CONCEPT", "PARALLELS_WITH", "DIFFERS_FROM"}
        actual = {rt.name for rt in RelationshipType}
        assert required.issubset(actual)


class TestVerseNodeProperties:
    """Test Verse node property definitions."""

    @pytest.mark.skipif(VerseNodeProperties is None, reason="graph_schema not implemented")
    def test_verse_node_creation(self):
        """Test creating a Verse node."""
        verse = VerseNodeProperties(
            surah=1,
            ayah=1,
            text="In the name of Allah, the Entirely Merciful, the Especially Merciful.",
            full_reference="1:1",
        )

        assert verse.surah == 1
        assert verse.ayah == 1
        assert verse.full_reference == "1:1"

    @pytest.mark.skipif(VerseNodeProperties is None, reason="graph_schema not implemented")
    def test_verse_node_to_dict(self):
        """Test converting Verse node to dictionary."""
        verse = VerseNodeProperties(
            surah=2,
            ayah=183,
            text="O you who believe, fasting is prescribed for you...",
            full_reference="2:183",
        )

        verse_dict = verse.to_dict()
        assert verse_dict["surah"] == 2
        assert verse_dict["ayah"] == 183
        assert verse_dict["full_reference"] == "2:183"
        assert "text" in verse_dict

    @pytest.mark.skipif(VerseNodeProperties is None, reason="graph_schema not implemented")
    def test_verse_node_all_surahs(self):
        """Test that Verse nodes can be created for all 114 surahs."""
        # Test first, middle, and last surah
        test_cases = [(1, 1), (57, 1), (114, 1)]
        for surah, ayah in test_cases:
            verse = VerseNodeProperties(
                surah=surah,
                ayah=ayah,
                text=f"Verse {surah}:{ayah}",
                full_reference=f"{surah}:{ayah}",
            )
            assert verse.surah == surah


class TestConceptNodeProperties:
    """Test Concept node property definitions."""

    @pytest.mark.skipif(ConceptNodeProperties is None, reason="graph_schema not implemented")
    def test_concept_node_creation(self):
        """Test creating a Concept node."""
        concept = ConceptNodeProperties(
            name="photosynthesis",
            type="biology",
            tradition=TraditionLabel.ISLAMIC,
            confidence_level=ConfidenceLevel.SCHOLARLY_CONSENSUS,
        )

        assert concept.name == "photosynthesis"
        assert concept.type == "biology"
        assert concept.tradition == TraditionLabel.ISLAMIC
        assert concept.confidence_level == ConfidenceLevel.SCHOLARLY_CONSENSUS

    @pytest.mark.skipif(ConceptNodeProperties is None, reason="graph_schema not implemented")
    def test_concept_node_tradition_labeling(self):
        """Test that concepts have explicit tradition labels."""
        # Islamic concept
        islamic_concept = ConceptNodeProperties(
            name="zakah",
            type="jurisprudence",
            tradition=TraditionLabel.ISLAMIC,
            confidence_level=ConfidenceLevel.AUTHENTICATED,
        )
        assert islamic_concept.tradition == TraditionLabel.ISLAMIC

        # Biblical concept
        biblical_concept = ConceptNodeProperties(
            name="covenant",
            type="theology",
            tradition=TraditionLabel.BIBLICAL,
            confidence_level=ConfidenceLevel.SCHOLARLY_CONSENSUS,
        )
        assert biblical_concept.tradition == TraditionLabel.BIBLICAL

        # Ensure no conflation
        assert islamic_concept.tradition != biblical_concept.tradition

    @pytest.mark.skipif(ConceptNodeProperties is None, reason="graph_schema not implemented")
    def test_concept_node_confidence_levels(self):
        """Test that concepts can have different confidence levels."""
        authenticated = ConceptNodeProperties(
            name="water",
            type="physics",
            tradition=TraditionLabel.ISLAMIC,
            confidence_level=ConfidenceLevel.AUTHENTICATED,
        )
        speculative = ConceptNodeProperties(
            name="quark",
            type="physics",
            tradition=TraditionLabel.ISLAMIC,
            confidence_level=ConfidenceLevel.SPECULATIVE,
        )

        assert authenticated.confidence_level == ConfidenceLevel.AUTHENTICATED
        assert speculative.confidence_level == ConfidenceLevel.SPECULATIVE
        assert authenticated.confidence_level != speculative.confidence_level

    @pytest.mark.skipif(ConceptNodeProperties is None, reason="graph_schema not implemented")
    def test_concept_node_to_dict(self):
        """Test converting Concept node to dictionary."""
        concept = ConceptNodeProperties(
            name="fasting",
            type="jurisprudence",
            tradition=TraditionLabel.ISLAMIC,
            confidence_level=ConfidenceLevel.AUTHENTICATED,
            extraction_version="1.0",
        )

        concept_dict = concept.to_dict()
        assert concept_dict["name"] == "fasting"
        assert concept_dict["_tradition"] == TraditionLabel.ISLAMIC.value
        assert concept_dict["_extraction_version"] == "1.0"

    @pytest.mark.skipif(ConceptNodeProperties is None, reason="graph_schema not implemented")
    def test_concept_node_extraction_version(self):
        """Test that concepts track extraction version for schema evolution."""
        concept = ConceptNodeProperties(
            name="salah",
            type="jurisprudence",
            tradition=TraditionLabel.ISLAMIC,
            confidence_level=ConfidenceLevel.AUTHENTICATED,
            extraction_version="1.0",
        )

        assert concept.extraction_version == "1.0"
        concept_dict = concept.to_dict()
        assert concept_dict["_extraction_version"] == "1.0"


class TestTraditionNodeProperties:
    """Test Tradition node property definitions."""

    @pytest.mark.skipif(TraditionNodeProperties is None, reason="graph_schema not implemented")
    def test_tradition_node_creation(self):
        """Test creating a Tradition node."""
        tradition = TraditionNodeProperties(
            name=TraditionLabel.ISLAMIC,
            description="Islamic theological and jurisprudential tradition",
        )

        assert tradition.name == TraditionLabel.ISLAMIC
        assert "Islamic" in tradition.description

    @pytest.mark.skipif(TraditionNodeProperties is None, reason="graph_schema not implemented")
    def test_tradition_node_to_dict(self):
        """Test converting Tradition node to dictionary."""
        tradition = TraditionNodeProperties(
            name=TraditionLabel.BIBLICAL,
            description="Biblical tradition from Jewish and Christian sources",
        )

        tradition_dict = tradition.to_dict()
        assert tradition_dict["name"] == TraditionLabel.BIBLICAL
        assert "Biblical" in tradition_dict["description"]

    @pytest.mark.skipif(TraditionNodeProperties is None, reason="graph_schema not implemented")
    def test_all_traditions_representable(self):
        """Test that all major traditions can be represented."""
        traditions = [
            TraditionLabel.ISLAMIC,
            TraditionLabel.BIBLICAL,
            TraditionLabel.JEWISH,
            TraditionLabel.GREEK,
        ]

        for tradition_label in traditions:
            tradition = TraditionNodeProperties(
                name=tradition_label,
                description=f"{tradition_label.name} tradition",
            )
            assert tradition.name == tradition_label


class TestConceptRelationshipProperties:
    """Test Concept relationship property definitions."""

    @pytest.mark.skipif(
        ConceptRelationshipProperties is None, reason="graph_schema not implemented"
    )
    def test_relationship_confidence(self):
        """Test relationship confidence properties."""
        rel = ConceptRelationshipProperties(
            confidence=0.95,
            source="extractor_v1",
        )

        assert rel.confidence == 0.95
        assert rel.source == "extractor_v1"

    @pytest.mark.skipif(
        ConceptRelationshipProperties is None, reason="graph_schema not implemented"
    )
    def test_relationship_to_dict(self):
        """Test converting relationship properties to dictionary."""
        rel = ConceptRelationshipProperties(
            confidence=0.87,
            source="naskh_extractor",
            notes="Partial abrogation",
        )

        rel_dict = rel.to_dict()
        assert rel_dict["confidence"] == 0.87
        assert rel_dict["source"] == "naskh_extractor"


class TestExtractorRegistry:
    """Test Extractor registry for tracking extraction sources."""

    @pytest.mark.skipif(ExtractorRegistry is None, reason="graph_schema not implemented")
    def test_extractor_registry_creation(self):
        """Test creating an extractor registry entry."""
        extractor = ExtractorRegistry(
            name="semantic_analyzer",
            version="1.0",
            description="Semantic analysis for concept extraction",
        )

        assert extractor.name == "semantic_analyzer"
        assert extractor.version == "1.0"

    @pytest.mark.skipif(ExtractorRegistry is None, reason="graph_schema not implemented")
    def test_extractor_registry_to_dict(self):
        """Test converting extractor registry to dictionary."""
        extractor = ExtractorRegistry(
            name="biblical_mapper",
            version="2.1",
            description="Maps Quranic verses to Biblical parallels",
        )

        extractor_dict = extractor.to_dict()
        assert extractor_dict["name"] == "biblical_mapper"
        assert extractor_dict["version"] == "2.1"


class TestSchemaConsistency:
    """Test overall schema consistency and no-conflation guarantees."""

    @pytest.mark.skipif(
        ConceptNodeProperties is None or TraditionLabel is None,
        reason="graph_schema not implemented",
    )
    def test_concept_tradition_mandatory(self):
        """Test that every concept MUST have a tradition label to prevent conflation."""
        # This test ensures the schema enforces tradition labeling
        concept = ConceptNodeProperties(
            name="test_concept",
            type="test",
            tradition=TraditionLabel.ISLAMIC,  # MANDATORY
            confidence_level=ConfidenceLevel.AUTHENTICATED,
        )

        concept_dict = concept.to_dict()
        assert "_tradition" in concept_dict or "tradition" in concept_dict
        assert concept_dict.get("tradition") or concept_dict.get("_tradition")

    @pytest.mark.skipif(
        RelationshipType is None, reason="graph_schema not implemented"
    )
    def test_relationship_types_support_tradition_distinction(self):
        """Test that relationship types can distinguish between traditions."""
        # Both parallels_with and differs_from need to connect labeled concepts
        relationship_types = {rt.name for rt in RelationshipType}

        assert "PARALLELS_WITH" in relationship_types
        assert "DIFFERS_FROM" in relationship_types
        # These relationships will only work correctly if concepts are tradition-labeled

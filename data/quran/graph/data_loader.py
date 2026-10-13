"""Data Loader for Neo4j Knowledge Graph.

Loads lookup tables, verses, and extractor results into the Neo4j graph.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

logger = logging.getLogger(__name__)

# Phase 2 lookup table identifiers (20 extractors)
LOOKUP_TABLE_NAMES = [
    "addressee_lookup",
    "asbab_lookup",
    "asmaul_husna_lookup",
    "balagha_lookup",
    "biblical_intertextuality_lookup",
    "botany_lookup",
    "character_network_lookup",
    "cross_reference_lookup",
    "ecological_ethics_lookup",
    "embryology_lookup",
    "emotional_valence_lookup",
    "geographic_lookup",
    "maqasid_lookup",
    "naskh_lookup",
    "pedagogical_lookup",
    "phonosemantics_lookup",
    "qawaid_lookup",
    "qiraat_lookup",
    "ring_composition_lookup",
    "translation_variance_lookup",
]


def load_all_lookup_tables_to_neo4j(neo4j_client: "Neo4jClient") -> Dict[str, Any]:
    """Load all lookup tables into Neo4j graph.

    Loads 6,236 verses and 124,720 extractor results (6,236 × 20 extractors).
    Sets _tradition="Islamic" and _version="1.0" on all nodes.

    Args:
        neo4j_client: Neo4jClient instance

    Returns:
        Dictionary with ingestion statistics
    """
    from data.quran.graph.neo4j_client import Neo4jClient

    if not isinstance(neo4j_client, Neo4jClient):
        raise TypeError("neo4j_client must be an instance of Neo4jClient")

    # Set up schema
    logger.info("Setting up schema...")
    neo4j_client.setup_schema()

    stats = {
        "verses_created": 0,
        "extractor_results_created": 0,
        "relationships_created": 0,
        "errors": 0,
    }

    # Load verses from verse_to_concepts.json
    verse_to_concepts_path = Path(__file__).parent.parent / "corpus_extraction" / "ontology" / "verse_to_concepts.json"

    if verse_to_concepts_path.exists():
        logger.info(f"Loading verse data from {verse_to_concepts_path}")
        try:
            with open(verse_to_concepts_path, "r") as f:
                verse_data = json.load(f)

            # Extract verse mappings
            verse_mappings = verse_data.get("verse_concept_mappings", [])
            logger.info(f"Found {len(verse_mappings)} verses to ingest")

            for mapping in verse_mappings:
                verse_id = mapping.get("verse_id")
                verse_text = mapping.get("verse_text")
                verse_text_ar = mapping.get("verse_text_ar", "")

                # Parse verse_id to get surah and ayah
                try:
                    surah, ayah = map(int, verse_id.split(":"))
                except (ValueError, AttributeError):
                    logger.warning(f"Invalid verse_id format: {verse_id}")
                    stats["errors"] += 1
                    continue

                # Create Verse node
                if neo4j_client.create_verse_node(
                    verse_key=verse_id,
                    text=verse_text or verse_text_ar,
                    surah=surah,
                    ayah=ayah,
                ):
                    stats["verses_created"] += 1
                else:
                    stats["errors"] += 1

        except Exception as e:
            logger.error(f"Failed to load verses from {verse_to_concepts_path}: {e}")
            stats["errors"] += 1

    # Load extractor results from lookup tables
    lookups_dir = Path(__file__).parent.parent / "corpus_extraction" / "data" / "lookups"

    if lookups_dir.exists():
        logger.info(f"Loading extractor results from {lookups_dir}")

        for lookup_name in LOOKUP_TABLE_NAMES:
            lookup_path = lookups_dir / f"{lookup_name}.json"

            if not lookup_path.exists():
                logger.warning(f"Lookup table not found: {lookup_path}")
                continue

            logger.info(f"Processing {lookup_name}...")

            try:
                with open(lookup_path, "r") as f:
                    lookup_data = json.load(f)

                for entry in lookup_data:
                    verse_key = entry.get("verse_key")
                    surah = entry.get("surah")
                    ayah = entry.get("ayah")
                    extraction_result = entry.get("extraction_result", {})

                    if not verse_key:
                        continue

                    # Create ExtractorResult node
                    # Skip if no results
                    if extraction_result.get("status") == "skipped":
                        continue

                    if neo4j_client.create_extractor_result_node(
                        verse_key=verse_key,
                        extractor_id=lookup_name,
                        results=extraction_result,
                        scholarly_tier=1,
                        source="lookup_table",
                        tradition="Islamic",
                        version="1.0",
                    ):
                        stats["extractor_results_created"] += 1
                    else:
                        stats["errors"] += 1

            except Exception as e:
                logger.error(f"Failed to load lookup table {lookup_name}: {e}")
                stats["errors"] += 1

    logger.info(f"Data loading completed. Stats: {stats}")
    return stats


def load_verse_to_concepts_json(neo4j_client: "Neo4jClient", json_path: str) -> Dict[str, Any]:
    """Load verse-to-concepts mapping from JSON file.

    Args:
        neo4j_client: Neo4jClient instance
        json_path: Path to verse_to_concepts.json file

    Returns:
        Dictionary with ingestion statistics
    """
    from data.quran.graph.neo4j_client import Neo4jClient

    if not isinstance(neo4j_client, Neo4jClient):
        raise TypeError("neo4j_client must be an instance of Neo4jClient")

    stats = {
        "verses_created": 0,
        "concepts_created": 0,
        "relationships_created": 0,
        "errors": 0,
    }

    json_path = Path(json_path)
    if not json_path.exists():
        logger.error(f"JSON file not found: {json_path}")
        return stats

    try:
        with open(json_path, "r") as f:
            data = json.load(f)

        verse_mappings = data.get("verse_concept_mappings", [])
        logger.info(f"Loading {len(verse_mappings)} verses from {json_path}")

        for mapping in verse_mappings:
            verse_id = mapping.get("verse_id")
            verse_text = mapping.get("verse_text", "")

            try:
                surah, ayah = map(int, verse_id.split(":"))
            except (ValueError, AttributeError):
                logger.warning(f"Invalid verse_id: {verse_id}")
                stats["errors"] += 1
                continue

            # Create Verse node
            if neo4j_client.create_verse_node(
                verse_key=verse_id,
                text=verse_text,
                surah=surah,
                ayah=ayah,
            ):
                stats["verses_created"] += 1
            else:
                stats["errors"] += 1

        logger.info(f"Verse-to-concepts loading completed. Stats: {stats}")
        return stats

    except Exception as e:
        logger.error(f"Failed to load verse-to-concepts JSON: {e}")
        return stats

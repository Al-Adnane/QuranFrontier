#!/usr/bin/env python3
"""Bridge: concept_sources_real.json → source_cache.json

Synchronizes sources discovered in real format (source_api field)
to the cache format (source field), preventing data loss in the pipeline.
"""

import json
import sys
from pathlib import Path
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

SOURCES_DIR = Path(__file__).parent
REAL_SOURCES = SOURCES_DIR / "concept_sources_real.json"
CACHE_FILE = SOURCES_DIR / "source_cache.json"


def normalize_source(raw):
    """
    Convert source from discovered format to cache schema.

    Discovered format uses 'source_api' field.
    Cache format uses 'source' field.
    This function bridges the two formats.
    """
    return {
        "doi": raw.get("doi"),
        "title": raw.get("title", ""),
        "year": raw.get("year"),
        "authors": raw.get("authors", []),
        "source": raw.get("source_api", raw.get("source", "unknown")),
        "quality_score": raw.get("quality_score", 0.0),
        "relevance_to_quran": raw.get("relevance_to_quran", ""),
        "validated": raw.get("validated", False),
    }


def main():
    """Main sync operation."""
    if not REAL_SOURCES.exists():
        print(f"ERROR: {REAL_SOURCES} not found")
        log.error(f"Real sources file not found: {REAL_SOURCES}")
        return 2

    log.info(f"Loading sources from {REAL_SOURCES}")

    try:
        with open(REAL_SOURCES) as f:
            real_data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR: JSON parse error in {REAL_SOURCES}: {e}")
        log.error(f"JSON parse error: {e}")
        return 2
    except Exception as e:
        print(f"ERROR: Could not read {REAL_SOURCES}: {e}")
        log.error(f"File read error: {e}")
        return 2

    # Extract concepts and build cache
    cache = {}
    concepts_list = real_data.get("concepts", [])

    if not concepts_list:
        print(f"WARNING: No 'concepts' array found in {REAL_SOURCES}")
        log.warning("No concepts found in real sources")

    for concept in concepts_list:
        concept_id = concept.get("concept_id")
        if not concept_id:
            continue

        # Normalize all sources for this concept
        normalized = [normalize_source(s) for s in concept.get("sources", [])]
        cache[concept_id] = normalized
        log.info(f"  {concept_id}: {len(normalized)} sources")

    # Build output with metadata
    output = {
        "metadata": {
            "total_concepts": 400,
            "covered_concepts": len([c for c in cache.values() if c]),
            "total_papers": sum(len(v) for v in cache.values()),
            "discovery_date": datetime.now().isoformat(),
        },
        "concept_sources": cache,
    }

    # Validation checkpoints
    covered = output['metadata']['covered_concepts']
    total_papers = output['metadata']['total_papers']

    if covered == 0:
        print(f"ERROR: No concepts loaded!")
        log.error("Data loss detected: zero concepts covered")
        return 2

    if total_papers == 0:
        print(f"ERROR: No papers loaded!")
        log.error("Data loss detected: zero papers total")
        return 2

    # Write cache
    try:
        with open(CACHE_FILE, 'w') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        log.info(f"Cache written to {CACHE_FILE}")
    except Exception as e:
        print(f"ERROR: Could not write cache: {e}")
        log.error(f"Cache write error: {e}")
        return 2

    # Success message
    print(f"✓ Synced {covered} concepts, {total_papers} papers → {CACHE_FILE}")
    log.info(f"Sync complete: {covered} concepts, {total_papers} papers")
    return 0


if __name__ == "__main__":
    sys.exit(main())

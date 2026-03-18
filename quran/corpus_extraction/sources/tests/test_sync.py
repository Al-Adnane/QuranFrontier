"""Tests for ETL pipeline source sync."""

import json
from pathlib import Path
import pytest


SOURCES_DIR = Path(__file__).parent.parent
CACHE_FILE = SOURCES_DIR / "source_cache.json"
REAL_SOURCES = SOURCES_DIR / "concept_sources_real.json"


def test_cache_file_exists():
    """Cache file must be created by sync script."""
    assert CACHE_FILE.exists(), f"Cache file not created: {CACHE_FILE}"


def test_cache_not_empty():
    """Cache must have sources."""
    if not CACHE_FILE.exists():
        pytest.skip("Cache file not created")

    with open(CACHE_FILE) as f:
        data = json.load(f)

    assert "metadata" in data, "Cache missing 'metadata' field"
    assert "concept_sources" in data, "Cache missing 'concept_sources' field"
    assert data["metadata"]["covered_concepts"] > 0, "No concepts in cache"


def test_covered_concepts_correct():
    """Cache must cover exactly 20 concepts (from current real_sources)."""
    if not CACHE_FILE.exists():
        pytest.skip("Cache file not created")

    with open(CACHE_FILE) as f:
        data = json.load(f)

    covered = data["metadata"]["covered_concepts"]
    # Should be 20 based on the current real sources data
    assert covered == 20, f"Expected 20 concepts, got {covered}"


def test_total_papers_correct():
    """Cache must have exactly 89 papers (from current real_sources)."""
    if not CACHE_FILE.exists():
        pytest.skip("Cache file not created")

    with open(CACHE_FILE) as f:
        data = json.load(f)

    total = data["metadata"]["total_papers"]
    # Should be 89 based on the current real sources data
    assert total == 89, f"Expected 89 papers, got {total}"


def test_no_data_loss():
    """All sources from real_sources must be in cache."""
    if not CACHE_FILE.exists() or not REAL_SOURCES.exists():
        pytest.skip("Required files not found")

    with open(REAL_SOURCES) as f:
        real = json.load(f)
    with open(CACHE_FILE) as f:
        cache = json.load(f)

    # Count sources in real file
    real_total = sum(
        len(concept.get("sources", []))
        for concept in real.get("concepts", [])
    )

    # Count sources in cache
    cache_total = cache["metadata"]["total_papers"]

    assert cache_total >= real_total, \
        f"Data loss detected: real={real_total}, cache={cache_total}"


def test_field_normalization():
    """source_api must be normalized to source field."""
    if not CACHE_FILE.exists():
        pytest.skip("Cache file not created")

    with open(CACHE_FILE) as f:
        data = json.load(f)

    for concept_id, sources in data["concept_sources"].items():
        for src in sources:
            # source field must exist
            assert "source" in src, \
                f"{concept_id}: source field missing"
            # source_api field must NOT exist
            assert "source_api" not in src, \
                f"{concept_id}: source_api field should be normalized"


def test_no_source_api_leakage():
    """Ensure source_api field is completely removed (no leakage)."""
    if not CACHE_FILE.exists():
        pytest.skip("Cache file not created")

    with open(CACHE_FILE) as f:
        data = json.load(f)

    for concept_id, sources in data["concept_sources"].items():
        for src in sources:
            assert "source_api" not in src, \
                f"{concept_id}: source_api field leaked into cache"


def test_all_sources_have_source():
    """All sources must have non-empty source field."""
    if not CACHE_FILE.exists():
        pytest.skip("Cache file not created")

    with open(CACHE_FILE) as f:
        data = json.load(f)

    known_sources = {
        "semantic_scholar",
        "crossref",
        "pubmed",
        "nasa",
        "unknown"
    }

    for concept_id, sources in data["concept_sources"].items():
        for src in sources:
            assert "source" in src, \
                f"{concept_id}: Missing source field"
            assert isinstance(src["source"], str), \
                f"{concept_id}: source must be string"
            assert len(src["source"]) > 0, \
                f"{concept_id}: source field is empty"

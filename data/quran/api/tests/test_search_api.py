"""
Tests for quran/api/search_api.py.

The VerseSimilarityEngine is mocked so that no 128 MB embeddings files are
read during the test run.  All network and disk I/O is avoided.
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import numpy as np
import pytest
from fastapi.testclient import TestClient

# ---------------------------------------------------------------------------
# Helpers – build a realistic mock engine
# ---------------------------------------------------------------------------

_SAMPLE_VERSE_IDS = ["1:1", "1:2", "1:3", "2:1", "2:255", "36:38", "55:1", "112:1"]
_DIM = 768


def _make_mock_engine() -> MagicMock:
    """Return a MagicMock that behaves like VerseSimilarityEngine."""
    from data.quran.search.verse_similarity_engine import SearchResult as EngineSearchResult

    engine = MagicMock()
    engine.verse_count = len(_SAMPLE_VERSE_IDS)
    engine.embedding_dim = _DIM

    def _fake_search_by_verse_id(verse_id: str, top_k: int = 10):
        # Normalise to the public format that the real engine uses
        v = verse_id.lstrip("Q")
        if v not in _SAMPLE_VERSE_IDS:
            raise KeyError(f"Verse '{verse_id}' not found in embeddings.")
        results = []
        for rank, vid in enumerate(
            [vid for vid in _SAMPLE_VERSE_IDS if vid != v][:top_k], start=1
        ):
            sim = round(1.0 - rank * 0.05, 4)
            results.append(
                EngineSearchResult(verse_id=vid, similarity=max(sim, 0.0), rank=rank)
            )
        return results[:top_k]

    def _fake_search_by_embedding(query_vector: np.ndarray, top_k: int = 10):
        results = []
        for rank, vid in enumerate(_SAMPLE_VERSE_IDS[:top_k], start=1):
            sim = round(1.0 - rank * 0.05, 4)
            results.append(
                EngineSearchResult(verse_id=vid, similarity=max(sim, 0.0), rank=rank)
            )
        return results[:top_k]

    engine.search_by_verse_id.side_effect = _fake_search_by_verse_id
    engine.search_by_embedding.side_effect = _fake_search_by_embedding
    return engine


# ---------------------------------------------------------------------------
# Sample concept embeddings (tiny — no disk I/O)
# ---------------------------------------------------------------------------

_SAMPLE_CONCEPTS = {
    "God": [0.1] * _DIM,
    "mercy": [0.2] * _DIM,
    "astronomy": [0.3] * _DIM,
    "water": [0.4] * _DIM,
}


# ---------------------------------------------------------------------------
# Fixture: TestClient with mocked state
# ---------------------------------------------------------------------------


@pytest.fixture()
def client():
    """
    Provide a TestClient whose app state is pre-populated with mock data.

    Strategy: patch the lifespan so it injects mock objects instead of loading
    real 128 MB files from disk.  We also patch ``Path.exists`` for the
    embeddings paths so the lifespan body itself does not attempt any file I/O.
    """
    from contextlib import asynccontextmanager
    from data.quran.api import search_api

    mock_engine = _make_mock_engine()

    @asynccontextmanager
    async def _mock_lifespan(application):
        search_api._state.engine = mock_engine
        search_api._state.concept_embeddings = dict(_SAMPLE_CONCEPTS)
        yield
        search_api._state.engine = None
        search_api._state.concept_embeddings = {}

    with patch.object(search_api.app.router, "lifespan_context", _mock_lifespan):
        with TestClient(search_api.app, raise_server_exceptions=True) as c:
            yield c


@pytest.fixture()
def client_no_engine():
    """TestClient with engine set to None to simulate missing embeddings."""
    from contextlib import asynccontextmanager
    from data.quran.api import search_api

    @asynccontextmanager
    async def _mock_lifespan_no_engine(application):
        search_api._state.engine = None
        search_api._state.concept_embeddings = {}
        yield
        search_api._state.engine = None
        search_api._state.concept_embeddings = {}

    with patch.object(search_api.app.router, "lifespan_context", _mock_lifespan_no_engine):
        with TestClient(search_api.app, raise_server_exceptions=True) as c:
            yield c


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestHealthEndpoint:
    def test_health_returns_200(self, client: TestClient):
        """Health endpoint should return HTTP 200."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_response_has_status_ok(self, client: TestClient):
        """Health response body should contain status: ok."""
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "ok"


class TestSearchSimilarVerses:
    def test_known_verse_returns_200(self, client: TestClient):
        """A valid verse_id should return HTTP 200."""
        response = client.get("/search/similar/1:1")
        assert response.status_code == 200

    def test_response_structure(self, client: TestClient):
        """Response must contain query, query_type, results list, and total."""
        response = client.get("/search/similar/1:1")
        data = response.json()
        assert "query" in data
        assert "query_type" in data
        assert "results" in data
        assert "total" in data

    def test_result_items_have_correct_fields(self, client: TestClient):
        """Each result item must have verse_id, similarity, and rank."""
        response = client.get("/search/similar/1:1")
        results = response.json()["results"]
        assert len(results) > 0
        for item in results:
            assert "verse_id" in item
            assert "similarity" in item
            assert "rank" in item

    def test_unknown_verse_returns_404(self, client: TestClient):
        """An unknown verse_id must return HTTP 404."""
        response = client.get("/search/similar/99:99")
        assert response.status_code == 404

    def test_top_k_parameter_limits_results(self, client: TestClient):
        """Passing top_k=3 should return at most 3 results."""
        response = client.get("/search/similar/1:1?top_k=3")
        assert response.status_code == 200
        results = response.json()["results"]
        assert len(results) <= 3

    def test_top_k_default_is_ten(self, client: TestClient):
        """Default top_k should return at most 10 results."""
        response = client.get("/search/similar/2:255")
        assert response.status_code == 200
        results = response.json()["results"]
        assert len(results) <= 10

    def test_similarity_scores_are_in_valid_range(self, client: TestClient):
        """All similarity scores must be within [0, 1]."""
        response = client.get("/search/similar/1:1")
        results = response.json()["results"]
        for item in results:
            assert 0.0 <= item["similarity"] <= 1.0, (
                f"similarity {item['similarity']} out of [0, 1]"
            )

    def test_similarity_scores_are_non_increasing(self, client: TestClient):
        """Results must be ordered from highest to lowest similarity."""
        response = client.get("/search/similar/1:1")
        sims = [item["similarity"] for item in response.json()["results"]]
        assert sims == sorted(sims, reverse=True), "Results are not in descending order"

    def test_top_k_out_of_range_returns_422(self, client: TestClient):
        """top_k=0 and top_k=101 must both return HTTP 422."""
        response_zero = client.get("/search/similar/1:1?top_k=0")
        assert response_zero.status_code == 422, (
            f"Expected 422 for top_k=0, got {response_zero.status_code}"
        )
        response_over = client.get("/search/similar/1:1?top_k=101")
        assert response_over.status_code == 422, (
            f"Expected 422 for top_k=101, got {response_over.status_code}"
        )

    def test_503_when_engine_not_loaded(self, client_no_engine: TestClient):
        """Both search endpoints must return 503 when the engine is None."""
        response_verse = client_no_engine.get("/search/similar/1:1")
        assert response_verse.status_code == 503, (
            f"Expected 503 for verse search without engine, got {response_verse.status_code}"
        )
        response_concept = client_no_engine.get("/search/concept/God")
        assert response_concept.status_code == 503, (
            f"Expected 503 for concept search without engine, got {response_concept.status_code}"
        )

    def test_query_type_field_in_response(self, client: TestClient):
        """Verse search returns query_type='verse'; concept search returns query_type='concept'."""
        verse_response = client.get("/search/similar/1:1")
        assert verse_response.status_code == 200
        assert verse_response.json()["query_type"] == "verse"

        concept_response = client.get("/search/concept/God")
        assert concept_response.status_code == 200
        assert concept_response.json()["query_type"] == "concept"


class TestSearchByConcept:
    def test_known_concept_returns_200(self, client: TestClient):
        """A valid concept_id should return HTTP 200."""
        response = client.get("/search/concept/God")
        assert response.status_code == 200

    def test_response_has_results(self, client: TestClient):
        """Concept search response must contain a non-empty results list."""
        response = client.get("/search/concept/mercy")
        data = response.json()
        assert len(data["results"]) > 0

    def test_unknown_concept_returns_404(self, client: TestClient):
        """An unknown concept_id must return HTTP 404."""
        response = client.get("/search/concept/nonexistent_concept_xyz")
        assert response.status_code == 404

    def test_concept_top_k_parameter(self, client: TestClient):
        """Passing top_k=2 should return at most 2 results for a concept."""
        response = client.get("/search/concept/astronomy?top_k=2")
        assert response.status_code == 200
        assert len(response.json()["results"]) <= 2

    def test_concept_similarity_in_range(self, client: TestClient):
        """Concept search similarity scores must be within [0, 1]."""
        response = client.get("/search/concept/water")
        for item in response.json()["results"]:
            assert 0.0 <= item["similarity"] <= 1.0

    def test_concept_results_descending(self, client: TestClient):
        """Concept search results must be ordered from highest to lowest similarity."""
        response = client.get("/search/concept/God")
        sims = [item["similarity"] for item in response.json()["results"]]
        assert sims == sorted(sims, reverse=True), "Concept results are not in descending order"

    def test_top_k_out_of_range_returns_422(self, client: TestClient):
        """top_k=0 and top_k=101 must both return HTTP 422 for concept search."""
        response_zero = client.get("/search/concept/God?top_k=0")
        assert response_zero.status_code == 422, (
            f"Expected 422 for top_k=0, got {response_zero.status_code}"
        )
        response_over = client.get("/search/concept/God?top_k=101")
        assert response_over.status_code == 422, (
            f"Expected 422 for top_k=101, got {response_over.status_code}"
        )

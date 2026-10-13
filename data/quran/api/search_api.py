"""
FastAPI search endpoint for QuranFrontier verse and concept similarity.

Endpoints
---------
GET /health
    Health check.

GET /search/similar/{verse_id}?top_k=10
    Find verses semantically similar to the given verse (e.g. "1:1", "2:255").

GET /search/concept/{concept_id}?top_k=10
    Find verses related to a scientific/Quranic concept
    (e.g. "God", "mercy", "astronomy").
"""

from __future__ import annotations

import asyncio
import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Dict, List, Literal, Optional

import numpy as np
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from data.quran.search.verse_similarity_engine import VerseSimilarityEngine

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

_HERE = Path(__file__).resolve().parent
_REPO_ROOT = _HERE.parent.parent  # <repo>/quran/api -> <repo>

_DEFAULT_EMBEDDINGS_PATH = _REPO_ROOT / "quran" / "embeddings" / "arabert_embeddings.json"
_DEFAULT_CONCEPT_EMBEDDINGS_PATH = (
    _REPO_ROOT / "quran" / "embeddings" / "concept_embeddings_extended.json"
)

EMBEDDINGS_PATH = Path(os.environ.get("ARABERT_EMBEDDINGS_PATH", str(_DEFAULT_EMBEDDINGS_PATH)))
CONCEPT_EMBEDDINGS_PATH = Path(
    os.environ.get("CONCEPT_EMBEDDINGS_PATH", str(_DEFAULT_CONCEPT_EMBEDDINGS_PATH))
)


# ---------------------------------------------------------------------------
# Application state
# ---------------------------------------------------------------------------


class _AppState:
    engine: Optional[VerseSimilarityEngine] = None
    concept_embeddings: Dict[str, List[float]] = {}


_state = _AppState()


# ---------------------------------------------------------------------------
# Sync helpers for blocking I/O
# ---------------------------------------------------------------------------


def _load_concept_json(path: Path) -> dict:
    """Load concept embeddings JSON from disk (sync, run in thread pool)."""
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------------------
# Lifespan: load heavy resources once at startup
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Load embeddings and build the search index at startup."""
    if EMBEDDINGS_PATH.exists():
        # VerseSimilarityEngine reads a 128 MB JSON file — run in thread pool
        _state.engine = await asyncio.to_thread(VerseSimilarityEngine, str(EMBEDDINGS_PATH))
    else:
        # Allow the app to start without embeddings (tests may mock the engine)
        _state.engine = None

    if CONCEPT_EMBEDDINGS_PATH.exists():
        raw = await asyncio.to_thread(_load_concept_json, CONCEPT_EMBEDDINGS_PATH)
        if isinstance(raw, dict) and "data" in raw:
            _state.concept_embeddings = raw["data"]
        elif isinstance(raw, dict):
            _state.concept_embeddings = raw
    else:
        _state.concept_embeddings = {}

    yield

    # Cleanup (nothing needed, but kept for symmetry)
    _state.engine = None
    _state.concept_embeddings = {}


# ---------------------------------------------------------------------------
# FastAPI application
# ---------------------------------------------------------------------------

app = FastAPI(
    title="QuranFrontier Search API",
    version="1.0.0",
    description=(
        "REST API for semantic similarity search over Quranic verse embeddings "
        "and concept embeddings from the QuranFrontier project."
    ),
    lifespan=lifespan,
)

# CORS — open for all origins (research API); credentials not required
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Pydantic response models
# ---------------------------------------------------------------------------


class SearchResult(BaseModel):
    verse_id: str
    similarity: float
    rank: int


class SearchResponse(BaseModel):
    query: str
    query_type: Literal["verse", "concept"]
    results: List[SearchResult]
    total: int


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@app.get("/health")
async def health():
    """Health check — returns 200 when the service is up."""
    return {
        "status": "ok",
        "engine_loaded": _state.engine is not None,
        "concept_count": len(_state.concept_embeddings),
    }


@app.get("/search/similar/{verse_id}", response_model=SearchResponse)
async def search_similar_verses(
    verse_id: str,
    top_k: int = Query(default=10, ge=1, le=100),
) -> SearchResponse:
    """
    Find verses semantically similar to the given verse.

    Parameters
    ----------
    verse_id:
        Verse identifier in ``surah:ayah`` format, e.g. ``1:1`` or ``2:255``.
        The ``Q`` prefix is also accepted (``Q1:1``).
    top_k:
        Number of results to return (1 – 100, default 10).

    Raises
    ------
    404:
        When *verse_id* is not found in the embedding index.
    503:
        When the similarity engine has not been loaded (missing embeddings file).
    """
    if _state.engine is None:
        raise HTTPException(
            status_code=503,
            detail="Similarity engine not available — embeddings file not found.",
        )

    try:
        results = await asyncio.to_thread(
            _state.engine.search_by_verse_id, verse_id, top_k=top_k
        )
    except KeyError:
        raise HTTPException(
            status_code=404,
            detail=f"Verse '{verse_id}' not found in embeddings.",
        )

    return SearchResponse(
        query=verse_id,
        query_type="verse",
        results=[
            SearchResult(verse_id=r.verse_id, similarity=r.similarity, rank=r.rank)
            for r in results
        ],
        total=len(results),
    )


@app.get("/search/concept/{concept_id}", response_model=SearchResponse)
async def search_by_concept(
    concept_id: str,
    top_k: int = Query(default=10, ge=1, le=100),
) -> SearchResponse:
    """
    Find verses related to a scientific or Quranic concept.

    Parameters
    ----------
    concept_id:
        Concept name as stored in ``concept_embeddings_extended.json``,
        e.g. ``God``, ``mercy``, ``astronomy``, ``entropy``.
    top_k:
        Number of results to return (1 – 100, default 10).

    Raises
    ------
    404:
        When *concept_id* is not found in the concept embeddings.
    503:
        When the similarity engine or concept embeddings have not been loaded.
    """
    if _state.engine is None:
        raise HTTPException(
            status_code=503,
            detail="Similarity engine not available — embeddings file not found.",
        )

    if not _state.concept_embeddings:
        raise HTTPException(
            status_code=503,
            detail="Concept embeddings not available.",
        )

    if concept_id not in _state.concept_embeddings:
        raise HTTPException(
            status_code=404,
            detail=f"Concept '{concept_id}' not found in concept embeddings.",
        )

    concept_vector = np.array(_state.concept_embeddings[concept_id], dtype=np.float32)
    results = await asyncio.to_thread(
        _state.engine.search_by_embedding, concept_vector, top_k=top_k
    )

    return SearchResponse(
        query=concept_id,
        query_type="concept",
        results=[
            SearchResult(verse_id=r.verse_id, similarity=r.similarity, rank=r.rank)
            for r in results
        ],
        total=len(results),
    )

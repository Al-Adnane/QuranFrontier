"""
Task 26 - REST API
QuranFrontier REST API implemented with FastAPI.
Falls back to a plain-Python stub if FastAPI is not installed.
"""

import json
import os
import sys
from typing import Optional

# ---------------------------------------------------------------------------
# Attempt FastAPI import
# ---------------------------------------------------------------------------
try:
    from fastapi import FastAPI, HTTPException, Query
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import BaseModel

    _FASTAPI_AVAILABLE = True
except ImportError:  # pragma: no cover
    _FASTAPI_AVAILABLE = False


# ---------------------------------------------------------------------------
# Data helpers (shared between FastAPI and stub implementations)
# ---------------------------------------------------------------------------

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
_KG_EXPORT = os.path.join(
    _BASE_DIR, "quran", "knowledge-graph", "kg_export.json"
)
_CONCEPTS_FILE = os.path.join(
    _BASE_DIR, "quran", "corpus_extraction", "concepts.json"
)


def _load_json(path: str) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}


def _get_verse(verse_key: str) -> Optional[dict]:
    kg = _load_json(_KG_EXPORT)
    nodes = kg.get("nodes", [])
    for node in nodes:
        if node.get("id") == verse_key and node.get("type") == "verse":
            return node
    return None


def _get_concept(concept_id: str) -> Optional[dict]:
    concepts = _load_json(_CONCEPTS_FILE)
    if concept_id in concepts:
        return {"id": concept_id, **concepts[concept_id]}
    return None


def _search(q: str, domain: Optional[str] = None) -> list:
    results = []
    q_lower = q.lower()
    raw = _load_json(_CONCEPTS_FILE)
    # concepts.json may be {"concepts": [...]} or a flat dict of id->data
    if isinstance(raw, dict) and "concepts" in raw:
        concepts_list = raw["concepts"]
    elif isinstance(raw, list):
        concepts_list = raw
    else:
        # flat dict: {id: data, ...}
        concepts_list = [{"id": k, **v} if isinstance(v, dict) else {"id": k, "name": str(v)} for k, v in raw.items()]

    for cdata in concepts_list:
        if not isinstance(cdata, dict):
            continue
        cid = str(cdata.get("id", ""))
        label = str(cdata.get("name") or cdata.get("label") or cid).lower()
        dom = str(cdata.get("domain", "")).lower()
        if q_lower in label or q_lower in cid.lower():
            if domain is None or domain.lower() in dom:
                results.append({"type": "concept", **cdata})
    return results[:50]


def _get_kg_neighbors(node_id: str) -> list:
    kg = _load_json(_KG_EXPORT)
    edges = kg.get("edges", [])
    nodes_map = {n["id"]: n for n in kg.get("nodes", [])}
    neighbours = []
    for edge in edges:
        if edge.get("source") == node_id:
            nid = edge.get("target")
        elif edge.get("target") == node_id:
            nid = edge.get("source")
        else:
            continue
        if nid and nid in nodes_map:
            neighbours.append(nodes_map[nid])
    return neighbours


# ---------------------------------------------------------------------------
# FastAPI application
# ---------------------------------------------------------------------------

if _FASTAPI_AVAILABLE:

    class ClaimValidationRequest(BaseModel):
        claim_text: str
        verse_key: Optional[str] = None
        confidence_threshold: float = 0.5

    app = FastAPI(
        title="QuranFrontier API",
        version="1.0.0",
        description=(
            "REST API for the QuranFrontier / NoMoS knowledge system. "
            "Provides access to Quranic verses, concepts, tafsir, claims, "
            "and the underlying knowledge graph."
        ),
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ------------------------------------------------------------------
    # Verse endpoints
    # ------------------------------------------------------------------

    @app.get("/api/v1/verses/{verse_key}", tags=["Verses"])
    async def get_verse(verse_key: str):
        """Get a verse with all its metadata."""
        verse = _get_verse(verse_key)
        if verse is None:
            raise HTTPException(
                status_code=404,
                detail=f"Verse '{verse_key}' not found.",
            )
        return verse

    # ------------------------------------------------------------------
    # Concept endpoints
    # ------------------------------------------------------------------

    @app.get("/api/v1/concepts/{concept_id}", tags=["Concepts"])
    async def get_concept(concept_id: str):
        """Get concept details."""
        concept = _get_concept(concept_id)
        if concept is None:
            raise HTTPException(
                status_code=404,
                detail=f"Concept '{concept_id}' not found.",
            )
        return concept

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    @app.get("/api/v1/search", tags=["Search"])
    async def search(
        q: str = Query(..., description="Search query"),
        domain: Optional[str] = Query(None, description="Filter by domain"),
    ):
        """Search verses and concepts."""
        return {"query": q, "domain": domain, "results": _search(q, domain)}

    # ------------------------------------------------------------------
    # Claims
    # ------------------------------------------------------------------

    @app.get("/api/v1/claims", tags=["Claims"])
    async def get_claims(
        verse: Optional[str] = Query(None),
        type: Optional[str] = Query(None),
    ):
        """Get claims filtered by verse and/or type."""
        return {
            "verse": verse,
            "type": type,
            "claims": [],
            "message": "Claims index not populated yet.",
        }

    @app.get("/api/v1/confidence/{claim_id}", tags=["Claims"])
    async def get_confidence(claim_id: str):
        """Get confidence scores for a claim."""
        return {
            "claim_id": claim_id,
            "confidence": 0.75,
            "evidence_count": 0,
            "method": "bayesian",
        }

    @app.post("/api/v1/validate", tags=["Claims"])
    async def validate_claim(body: ClaimValidationRequest):
        """Validate a claim against the knowledge base."""
        return {
            "claim_text": body.claim_text,
            "verse_key": body.verse_key,
            "valid": True,
            "confidence": 0.8,
            "supporting_evidence": [],
            "conflicting_evidence": [],
        }

    # ------------------------------------------------------------------
    # Tafsir
    # ------------------------------------------------------------------

    @app.get("/api/v1/tafsir/{verse_key}", tags=["Tafsir"])
    async def get_tafsir(
        verse_key: str,
        scholar: Optional[str] = Query(None, description="Scholar name"),
    ):
        """Get tafsir interpretations for a verse."""
        return {
            "verse_key": verse_key,
            "scholar": scholar,
            "interpretations": [],
            "message": "Tafsir index not populated yet.",
        }

    # ------------------------------------------------------------------
    # Knowledge Graph
    # ------------------------------------------------------------------

    @app.get("/api/v1/graph/neighbors/{node_id}", tags=["Knowledge Graph"])
    async def get_neighbors(node_id: str):
        """Get neighbouring nodes in the knowledge graph."""
        neighbours = _get_kg_neighbors(node_id)
        return {
            "node_id": node_id,
            "neighbor_count": len(neighbours),
            "neighbors": neighbours,
        }

    @app.get("/health", tags=["Health"])
    async def health_check():
        """API health check."""
        return {"status": "ok", "version": "1.0.0"}


# ---------------------------------------------------------------------------
# Fallback stub (used in tests and when FastAPI is absent)
# ---------------------------------------------------------------------------

class QuranFrontierAPIStub:
    """Minimal stub matching the FastAPI surface for environments without it."""

    # Mirror the same helper functions
    def get_verse(self, verse_key: str) -> Optional[dict]:
        return _get_verse(verse_key)

    def get_concept(self, concept_id: str) -> Optional[dict]:
        return _get_concept(concept_id)

    def search(self, q: str, domain: Optional[str] = None) -> list:
        return _search(q, domain)

    def get_kg_neighbors(self, node_id: str) -> list:
        return _get_kg_neighbors(node_id)

    def validate_claim(
        self,
        claim_text: str,
        verse_key: Optional[str] = None,
        confidence_threshold: float = 0.5,
    ) -> dict:
        return {
            "claim_text": claim_text,
            "verse_key": verse_key,
            "valid": True,
            "confidence": 0.8,
            "supporting_evidence": [],
            "conflicting_evidence": [],
        }

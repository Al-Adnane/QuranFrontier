"""
Task 27 - GraphQL API
GraphQL API for the QuranFrontier / NoMoS knowledge system.

Uses strawberry if available, falls back to a plain-Python resolver dict
that matches the schema defined in graphql_schema.graphql.

Schema (from graphql_schema.graphql):
  Query { concepts, sources, claims, uncertainty(claimId) }
  Concept { id, name, domain }
  Source { id, doi, title }
  Claim { id, text, confidence }
  Uncertainty { claimId, confidence, evidence[] }

Extended types (added here for richer API):
  Verse { id, surah, ayah, text, translation }
  Scholar { id, name, works[] }
"""

import json
import os
from typing import Any, List, Optional

# ---------------------------------------------------------------------------
# Attempt strawberry import (preferred)
# ---------------------------------------------------------------------------
_STRAWBERRY = False
_GRAPHENE = False

try:
    import strawberry  # type: ignore
    _STRAWBERRY = True
except ImportError:
    pass

# ---------------------------------------------------------------------------
# Data loading helpers (shared)
# ---------------------------------------------------------------------------

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
_CONCEPTS_FILE = os.path.join(
    _BASE_DIR, "quran", "corpus-extraction", "concepts.json"
)


def _load_json(path: str) -> Any:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, json.JSONDecodeError):
        return {}


def _resolve_concepts() -> list:
    raw = _load_json(_CONCEPTS_FILE)
    # Handle {"concepts": [...]} structure
    if isinstance(raw, dict) and "concepts" in raw:
        concepts_list = raw["concepts"]
    elif isinstance(raw, list):
        concepts_list = raw
    elif isinstance(raw, dict):
        # flat dict: {id: data}
        concepts_list = [
            {"id": k, **(v if isinstance(v, dict) else {"name": str(v)})}
            for k, v in raw.items()
        ]
    else:
        return []
    result = []
    for cdata in concepts_list:
        if not isinstance(cdata, dict):
            continue
        result.append({
            "id": str(cdata.get("id", "")),
            "name": str(cdata.get("name") or cdata.get("label") or cdata.get("id", "")),
            "domain": str(cdata.get("domain", "general")),
        })
    return result


def _resolve_sources() -> list:
    return []  # Populated from hadith/sources index in a full deployment


def _resolve_claims() -> list:
    return []  # Populated from uncertainty layer in a full deployment


def _resolve_uncertainty(claim_id: str) -> dict:
    return {
        "claimId": claim_id,
        "confidence": 0.75,
        "evidence": [],
    }


# ---------------------------------------------------------------------------
# Strawberry schema (when available)
# ---------------------------------------------------------------------------

if _STRAWBERRY:
    @strawberry.type
    class ConceptType:
        id: str
        name: str
        domain: str

    @strawberry.type
    class SourceType:
        id: str
        doi: str
        title: str

    @strawberry.type
    class ClaimType:
        id: str
        text: str
        confidence: float

    @strawberry.type
    class EvidenceType:
        id: str
        text: str
        source_id: str

    @strawberry.type
    class UncertaintyType:
        claim_id: str
        confidence: float
        evidence: List[EvidenceType]

    @strawberry.type
    class VerseType:
        id: str
        surah: int
        ayah: int
        text: str
        translation: str

    @strawberry.type
    class ScholarType:
        id: str
        name: str
        works: List[str]

    @strawberry.type
    class QueryType:
        @strawberry.field
        def concepts(self) -> List[ConceptType]:
            return [
                ConceptType(id=c["id"], name=c["name"], domain=c["domain"])
                for c in _resolve_concepts()
            ]

        @strawberry.field
        def sources(self) -> List[SourceType]:
            return [
                SourceType(id=s["id"], doi=s.get("doi", ""), title=s.get("title", ""))
                for s in _resolve_sources()
            ]

        @strawberry.field
        def claims(self) -> List[ClaimType]:
            return [
                ClaimType(id=c["id"], text=c.get("text", ""), confidence=c.get("confidence", 0.0))
                for c in _resolve_claims()
            ]

        @strawberry.field
        def uncertainty(self, claim_id: str) -> UncertaintyType:
            u = _resolve_uncertainty(claim_id)
            return UncertaintyType(
                claim_id=u["claimId"],
                confidence=u["confidence"],
                evidence=[],
            )

        @strawberry.field
        def get_verse(self, verse_id: str) -> Optional[VerseType]:
            parts = verse_id.split(":")
            if len(parts) == 2:
                try:
                    return VerseType(
                        id=verse_id,
                        surah=int(parts[0]),
                        ayah=int(parts[1]),
                        text="",
                        translation="",
                    )
                except ValueError:
                    pass
            return None

        @strawberry.field
        def search(self, query: str, domain: Optional[str] = None) -> List[ConceptType]:
            q = query.lower()
            results = []
            for c in _resolve_concepts():
                if q in c["name"].lower() or q in c["id"].lower():
                    if domain is None or domain.lower() in c["domain"].lower():
                        results.append(
                            ConceptType(id=c["id"], name=c["name"], domain=c["domain"])
                        )
            return results[:20]

    schema = strawberry.Schema(query=QueryType)


# ---------------------------------------------------------------------------
# Plain-Python resolver dict (fallback and always available for tests)
# ---------------------------------------------------------------------------

class GraphQLResolverRegistry:
    """
    Minimal GraphQL resolver registry that matches the schema.
    Can be used without any GraphQL library installed.
    """

    def __init__(self) -> None:
        self._resolvers: dict = {
            "Query": {
                "concepts": self._resolve_concepts,
                "sources": self._resolve_sources,
                "claims": self._resolve_claims,
                "uncertainty": self._resolve_uncertainty,
                "getVerse": self._resolve_get_verse,
                "search": self._resolve_search,
            }
        }

    # ------------------------------------------------------------------
    # Public execute method
    # ------------------------------------------------------------------

    def execute(self, operation: str, variables: Optional[dict] = None) -> dict:
        """Execute a named resolver and return the result dict."""
        variables = variables or {}
        resolver = self._resolvers["Query"].get(operation)
        if resolver is None:
            return {"errors": [{"message": f"Unknown operation: {operation}"}]}
        try:
            result = resolver(**variables)
            return {"data": {operation: result}}
        except Exception as exc:  # noqa: BLE001
            return {"errors": [{"message": str(exc)}]}

    # ------------------------------------------------------------------
    # Resolvers
    # ------------------------------------------------------------------

    def _resolve_concepts(self) -> list:
        return _resolve_concepts()

    def _resolve_sources(self) -> list:
        return _resolve_sources()

    def _resolve_claims(self) -> list:
        return _resolve_claims()

    def _resolve_uncertainty(self, claimId: str = "") -> dict:
        return _resolve_uncertainty(claimId)

    def _resolve_get_verse(self, verseId: str = "") -> Optional[dict]:
        parts = verseId.split(":")
        if len(parts) == 2:
            try:
                return {
                    "id": verseId,
                    "surah": int(parts[0]),
                    "ayah": int(parts[1]),
                    "text": "",
                    "translation": "",
                }
            except ValueError:
                pass
        return None

    def _resolve_search(
        self, query: str = "", domain: Optional[str] = None
    ) -> list:
        q = query.lower()
        results = []
        for c in _resolve_concepts():
            if q in c["name"].lower() or q in c["id"].lower():
                if domain is None or domain.lower() in c.get("domain", "").lower():
                    results.append(c)
        return results[:20]

    # ------------------------------------------------------------------
    # Schema introspection helper
    # ------------------------------------------------------------------

    def get_schema_definition(self) -> str:
        """Return the SDL schema definition string."""
        schema_file = os.path.join(os.path.dirname(__file__), "graphql_schema.graphql")
        try:
            with open(schema_file, "r", encoding="utf-8") as fh:
                return fh.read()
        except OSError:
            return ""


# Module-level instance for convenience
resolver_registry = GraphQLResolverRegistry()

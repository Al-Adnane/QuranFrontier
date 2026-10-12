"""
Task 29 - API Documentation Generator
Generates OpenAPI 3.0 specifications, usage examples, and SDK templates.
"""

import json
import os
from datetime import datetime
from typing import Optional


class APIDocumentationGenerator:
    """Generates API documentation."""

    _API_VERSION = "1.0.0"
    _BASE_URL = "https://api.quranfrontier.org"
    _SUPPORTED_LANGUAGES = ["python", "javascript", "typescript", "curl"]

    # ---------------------------------------------------------------------------
    # OpenAPI 3.0 specification
    # ---------------------------------------------------------------------------

    def generate_openapi_spec(self) -> dict:
        """Generate OpenAPI 3.0 specification."""
        return {
            "openapi": "3.0.3",
            "info": {
                "title": "QuranFrontier API",
                "version": self._API_VERSION,
                "description": (
                    "REST API for the QuranFrontier / NoMoS knowledge system. "
                    "Provides programmatic access to Quranic verses, concepts, "
                    "tafsir, scholarly claims, and the underlying knowledge graph."
                ),
                "contact": {
                    "name": "QuranFrontier Team",
                    "url": "https://quranfrontier.org",
                    "email": "api@quranfrontier.org",
                },
                "license": {
                    "name": "MIT",
                    "url": "https://opensource.org/licenses/MIT",
                },
            },
            "servers": [
                {"url": f"{self._BASE_URL}/api/v1", "description": "Production"},
                {"url": "http://localhost:8000/api/v1", "description": "Local development"},
            ],
            "tags": [
                {"name": "Verses", "description": "Quranic verse data"},
                {"name": "Concepts", "description": "Ontology concept data"},
                {"name": "Search", "description": "Full-text and semantic search"},
                {"name": "Claims", "description": "Knowledge claims and confidence"},
                {"name": "Tafsir", "description": "Scholarly tafsir interpretations"},
                {"name": "Knowledge Graph", "description": "Graph traversal endpoints"},
                {"name": "Health", "description": "Service health"},
            ],
            "paths": self._build_paths(),
            "components": {
                "schemas": self._build_schemas(),
                "responses": self._build_common_responses(),
                "parameters": self._build_common_parameters(),
            },
        }

    # ---------------------------------------------------------------------------
    # Usage examples
    # ---------------------------------------------------------------------------

    def generate_usage_examples(self) -> dict:
        """Generate usage examples for each endpoint."""
        base = f"{self._BASE_URL}/api/v1"
        return {
            "get_verse": {
                "endpoint": "GET /verses/{verse_key}",
                "description": "Retrieve a single verse with metadata",
                "curl": f'curl "{base}/verses/2:255"',
                "python": (
                    "import requests\n"
                    f'response = requests.get("{base}/verses/2:255")\n'
                    "verse = response.json()"
                ),
                "javascript": (
                    f'const response = await fetch("{base}/verses/2:255");\n'
                    "const verse = await response.json();"
                ),
                "example_response": {
                    "id": "2:255",
                    "type": "verse",
                    "data": {
                        "surah": 2,
                        "ayah": 255,
                        "text_arabic": "اللَّهُ لَا إِلَٰهَ إِلَّا هُوَ ...",
                        "translation": "Allah - there is no deity except Him ...",
                    },
                },
            },
            "search": {
                "endpoint": "GET /search?q=...&domain=...",
                "description": "Search for concepts and verses",
                "curl": f'curl "{base}/search?q=tawhid&domain=theology"',
                "python": (
                    "import requests\n"
                    f'response = requests.get("{base}/search", params={{"q": "tawhid", "domain": "theology"}})\n'
                    "results = response.json()['results']"
                ),
                "javascript": (
                    f'const response = await fetch("{base}/search?q=tawhid&domain=theology");\n'
                    "const {{ results }} = await response.json();"
                ),
            },
            "get_concept": {
                "endpoint": "GET /concepts/{concept_id}",
                "description": "Get concept details",
                "curl": f'curl "{base}/concepts/tawhid"',
                "python": (
                    "import requests\n"
                    f'response = requests.get("{base}/concepts/tawhid")\n'
                    "concept = response.json()"
                ),
                "javascript": (
                    f'const response = await fetch("{base}/concepts/tawhid");\n'
                    "const concept = await response.json();"
                ),
            },
            "validate_claim": {
                "endpoint": "POST /validate",
                "description": "Validate a claim against the knowledge base",
                "curl": (
                    f'curl -X POST "{base}/validate" '
                    '-H "Content-Type: application/json" '
                    '-d \'{"claim_text": "The Quran was revealed over 23 years", "confidence_threshold": 0.7}\''
                ),
                "python": (
                    "import requests\n"
                    f'response = requests.post("{base}/validate",\n'
                    '    json={"claim_text": "The Quran was revealed over 23 years",\n'
                    '          "confidence_threshold": 0.7})\n'
                    "result = response.json()"
                ),
                "javascript": (
                    f'const response = await fetch("{base}/validate", {{\n'
                    '  method: "POST",\n'
                    '  headers: {"Content-Type": "application/json"},\n'
                    '  body: JSON.stringify({claimText: "The Quran was revealed over 23 years"})\n'
                    "});\n"
                    "const result = await response.json();"
                ),
            },
            "get_kg_neighbors": {
                "endpoint": "GET /graph/neighbors/{node_id}",
                "description": "Get knowledge graph neighbors of a node",
                "curl": f'curl "{base}/graph/neighbors/tawhid"',
                "python": (
                    "import requests\n"
                    f'response = requests.get("{base}/graph/neighbors/tawhid")\n'
                    "data = response.json()"
                ),
                "javascript": (
                    f'const response = await fetch("{base}/graph/neighbors/tawhid");\n'
                    "const data = await response.json();"
                ),
            },
        }

    # ---------------------------------------------------------------------------
    # SDK template generation
    # ---------------------------------------------------------------------------

    def generate_sdk_template(self, language: str) -> str:
        """Generate SDK template for Python/JavaScript."""
        lang = language.lower()
        if lang == "python":
            return self._python_sdk_template()
        elif lang in ("javascript", "js"):
            return self._javascript_sdk_template()
        elif lang in ("typescript", "ts"):
            return self._typescript_sdk_template()
        elif lang == "curl":
            return self._curl_examples()
        else:
            supported = ", ".join(self._SUPPORTED_LANGUAGES)
            raise ValueError(
                f"Unsupported language '{language}'. Supported: {supported}"
            )

    # ---------------------------------------------------------------------------
    # Private helpers - paths, schemas, responses
    # ---------------------------------------------------------------------------

    def _build_paths(self) -> dict:
        return {
            "/verses/{verse_key}": {
                "get": {
                    "tags": ["Verses"],
                    "summary": "Get verse by key",
                    "operationId": "getVerse",
                    "parameters": [
                        {
                            "name": "verse_key",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string", "example": "2:255"},
                            "description": "Verse key in surah:ayah format",
                        }
                    ],
                    "responses": {
                        "200": {"description": "Verse data", "$ref": "#/components/responses/VerseResponse"},
                        "404": {"$ref": "#/components/responses/NotFound"},
                    },
                }
            },
            "/concepts/{concept_id}": {
                "get": {
                    "tags": ["Concepts"],
                    "summary": "Get concept by ID",
                    "operationId": "getConcept",
                    "parameters": [
                        {
                            "name": "concept_id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string", "example": "tawhid"},
                        }
                    ],
                    "responses": {
                        "200": {"description": "Concept data"},
                        "404": {"$ref": "#/components/responses/NotFound"},
                    },
                }
            },
            "/search": {
                "get": {
                    "tags": ["Search"],
                    "summary": "Search verses and concepts",
                    "operationId": "search",
                    "parameters": [
                        {"name": "q", "in": "query", "required": True, "schema": {"type": "string"}},
                        {"name": "domain", "in": "query", "required": False, "schema": {"type": "string"}},
                    ],
                    "responses": {"200": {"description": "Search results"}},
                }
            },
            "/claims": {
                "get": {
                    "tags": ["Claims"],
                    "summary": "Get claims",
                    "operationId": "getClaims",
                    "parameters": [
                        {"name": "verse", "in": "query", "required": False, "schema": {"type": "string"}},
                        {"name": "type", "in": "query", "required": False, "schema": {"type": "string"}},
                    ],
                    "responses": {"200": {"description": "Claims list"}},
                }
            },
            "/tafsir/{verse_key}": {
                "get": {
                    "tags": ["Tafsir"],
                    "summary": "Get tafsir for verse",
                    "operationId": "getTafsir",
                    "parameters": [
                        {"name": "verse_key", "in": "path", "required": True, "schema": {"type": "string"}},
                        {"name": "scholar", "in": "query", "required": False, "schema": {"type": "string"}},
                    ],
                    "responses": {"200": {"description": "Tafsir data"}},
                }
            },
            "/confidence/{claim_id}": {
                "get": {
                    "tags": ["Claims"],
                    "summary": "Get confidence for claim",
                    "operationId": "getConfidence",
                    "parameters": [
                        {"name": "claim_id", "in": "path", "required": True, "schema": {"type": "string"}}
                    ],
                    "responses": {"200": {"description": "Confidence scores"}},
                }
            },
            "/graph/neighbors/{node_id}": {
                "get": {
                    "tags": ["Knowledge Graph"],
                    "summary": "Get graph neighbors",
                    "operationId": "getNeighbors",
                    "parameters": [
                        {"name": "node_id", "in": "path", "required": True, "schema": {"type": "string"}}
                    ],
                    "responses": {"200": {"description": "Neighboring nodes"}},
                }
            },
            "/validate": {
                "post": {
                    "tags": ["Claims"],
                    "summary": "Validate a claim",
                    "operationId": "validateClaim",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ClaimValidationRequest"}
                            }
                        },
                    },
                    "responses": {"200": {"description": "Validation result"}},
                }
            },
        }

    def _build_schemas(self) -> dict:
        return {
            "Verse": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "type": {"type": "string", "enum": ["verse"]},
                    "data": {
                        "type": "object",
                        "properties": {
                            "surah": {"type": "integer"},
                            "ayah": {"type": "integer"},
                            "text_arabic": {"type": "string"},
                            "translation": {"type": "string"},
                        },
                    },
                },
            },
            "Concept": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "label": {"type": "string"},
                    "domain": {"type": "string"},
                    "tier": {"type": "string"},
                    "confidence": {"type": "number", "format": "float"},
                },
            },
            "ClaimValidationRequest": {
                "type": "object",
                "required": ["claim_text"],
                "properties": {
                    "claim_text": {"type": "string"},
                    "verse_key": {"type": "string"},
                    "confidence_threshold": {"type": "number", "default": 0.5},
                },
            },
            "Error": {
                "type": "object",
                "properties": {
                    "detail": {"type": "string"},
                    "status_code": {"type": "integer"},
                },
            },
        }

    def _build_common_responses(self) -> dict:
        return {
            "NotFound": {
                "description": "Resource not found",
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/Error"}
                    }
                },
            },
            "VerseResponse": {
                "description": "Verse resource",
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/Verse"}
                    }
                },
            },
        }

    def _build_common_parameters(self) -> dict:
        return {
            "PageLimit": {
                "name": "limit",
                "in": "query",
                "schema": {"type": "integer", "default": 20, "maximum": 100},
            },
            "PageOffset": {
                "name": "offset",
                "in": "query",
                "schema": {"type": "integer", "default": 0},
            },
        }

    # ---------------------------------------------------------------------------
    # SDK templates
    # ---------------------------------------------------------------------------

    def _python_sdk_template(self) -> str:
        return '''\
"""QuranFrontier Python SDK - auto-generated template."""
import requests
from typing import Optional, List


class QuranFrontierClient:
    """Client for the QuranFrontier REST API."""

    BASE_URL = "https://api.quranfrontier.org/api/v1"

    def __init__(self, base_url: Optional[str] = None, api_key: Optional[str] = None):
        self.base_url = base_url or self.BASE_URL
        self.session = requests.Session()
        if api_key:
            self.session.headers["Authorization"] = f"Bearer {api_key}"

    def get_verse(self, verse_key: str) -> dict:
        """Get a Quranic verse by surah:ayah key."""
        return self.session.get(f"{self.base_url}/verses/{verse_key}").json()

    def get_concept(self, concept_id: str) -> dict:
        """Get concept details."""
        return self.session.get(f"{self.base_url}/concepts/{concept_id}").json()

    def search(self, query: str, domain: Optional[str] = None) -> List[dict]:
        """Search verses and concepts."""
        params = {"q": query}
        if domain:
            params["domain"] = domain
        return self.session.get(f"{self.base_url}/search", params=params).json()["results"]

    def validate_claim(self, claim_text: str, verse_key: Optional[str] = None,
                       confidence_threshold: float = 0.5) -> dict:
        """Validate a claim against the knowledge base."""
        payload = {
            "claim_text": claim_text,
            "verse_key": verse_key,
            "confidence_threshold": confidence_threshold,
        }
        return self.session.post(f"{self.base_url}/validate", json=payload).json()

    def get_graph_neighbors(self, node_id: str) -> List[dict]:
        """Get knowledge graph neighbors of a node."""
        return self.session.get(f"{self.base_url}/graph/neighbors/{node_id}").json()["neighbors"]
'''

    def _javascript_sdk_template(self) -> str:
        return '''\
// QuranFrontier JavaScript SDK - auto-generated template

class QuranFrontierClient {
  constructor(baseUrl = "https://api.quranfrontier.org/api/v1", apiKey = null) {
    this.baseUrl = baseUrl;
    this.headers = { "Content-Type": "application/json" };
    if (apiKey) this.headers["Authorization"] = `Bearer ${apiKey}`;
  }

  async _get(path, params = {}) {
    const url = new URL(`${this.baseUrl}${path}`);
    Object.entries(params).forEach(([k, v]) => v !== undefined && url.searchParams.set(k, v));
    const res = await fetch(url.toString(), { headers: this.headers });
    if (!res.ok) throw new Error(`API error ${res.status}: ${await res.text()}`);
    return res.json();
  }

  async _post(path, body) {
    const res = await fetch(`${this.baseUrl}${path}`, {
      method: "POST", headers: this.headers, body: JSON.stringify(body)
    });
    if (!res.ok) throw new Error(`API error ${res.status}: ${await res.text()}`);
    return res.json();
  }

  getVerse(verseKey) { return this._get(`/verses/${verseKey}`); }
  getConcept(conceptId) { return this._get(`/concepts/${conceptId}`); }
  search(query, domain) { return this._get("/search", { q: query, domain }); }
  validateClaim(claimText, verseKey, confidenceThreshold = 0.5) {
    return this._post("/validate", { claim_text: claimText, verse_key: verseKey, confidence_threshold: confidenceThreshold });
  }
  getGraphNeighbors(nodeId) { return this._get(`/graph/neighbors/${nodeId}`); }
}

// ESM / CommonJS export
if (typeof module !== "undefined") module.exports = { QuranFrontierClient };
'''

    def _typescript_sdk_template(self) -> str:
        return '''\
// QuranFrontier TypeScript SDK - auto-generated template

export interface Verse { id: string; type: "verse"; data: { surah: number; ayah: number; text_arabic: string; translation: string; }; }
export interface Concept { id: string; label: string; domain: string; tier?: string; confidence?: number; }
export interface ValidationResult { claim_text: string; verse_key?: string; valid: boolean; confidence: number; supporting_evidence: any[]; conflicting_evidence: any[]; }

export class QuranFrontierClient {
  private baseUrl: string;
  private headers: Record<string, string>;

  constructor(baseUrl = "https://api.quranfrontier.org/api/v1", apiKey?: string) {
    this.baseUrl = baseUrl;
    this.headers = { "Content-Type": "application/json" };
    if (apiKey) this.headers["Authorization"] = `Bearer ${apiKey}`;
  }

  private async get<T>(path: string, params: Record<string, string> = {}): Promise<T> {
    const url = new URL(`${this.baseUrl}${path}`);
    Object.entries(params).forEach(([k, v]) => url.searchParams.set(k, v));
    const res = await fetch(url.toString(), { headers: this.headers });
    if (!res.ok) throw new Error(`API ${res.status}`);
    return res.json() as T;
  }

  async getVerse(verseKey: string): Promise<Verse> { return this.get(`/verses/${verseKey}`); }
  async getConcept(conceptId: string): Promise<Concept> { return this.get(`/concepts/${conceptId}`); }
  async search(query: string, domain?: string): Promise<Concept[]> {
    const p: Record<string, string> = { q: query };
    if (domain) p.domain = domain;
    const r = await this.get<{ results: Concept[] }>("/search", p);
    return r.results;
  }
  async validateClaim(claimText: string, verseKey?: string, confidenceThreshold = 0.5): Promise<ValidationResult> {
    const res = await fetch(`${this.baseUrl}/validate`, {
      method: "POST", headers: this.headers,
      body: JSON.stringify({ claim_text: claimText, verse_key: verseKey, confidence_threshold: confidenceThreshold }),
    });
    return res.json() as ValidationResult;
  }
}
'''

    def _curl_examples(self) -> str:
        base = f"{self._BASE_URL}/api/v1"
        return f"""\
# QuranFrontier cURL Examples

# Get verse
curl "{base}/verses/2:255"

# Get concept
curl "{base}/concepts/tawhid"

# Search
curl "{base}/search?q=prayer&domain=ibadah"

# Get tafsir
curl "{base}/tafsir/2:255?scholar=ibn_kathir"

# Get confidence
curl "{base}/confidence/claim_001"

# Get graph neighbors
curl "{base}/graph/neighbors/tawhid"

# Validate claim
curl -X POST "{base}/validate" \\
  -H "Content-Type: application/json" \\
  -d '{{"claim_text": "Salah is obligatory 5 times daily", "confidence_threshold": 0.8}}'

# Health check
curl "{self._BASE_URL}/health"
"""

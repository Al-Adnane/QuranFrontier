# QuranFrontier System Architecture

## System Overview

QuranFrontier is a research platform for computational Islamic studies. It ingests
the Quran corpus, extracts structured knowledge, applies multiple analytical layers
(uncertainty quantification, scholarly discourse analysis, knowledge-graph
construction), and exposes the results through a REST/GraphQL API.

The project is intended for academic exploration. All modules require theological
review and Ansari approval before any production or public-facing use.

---

## Layer Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          API Layer                                  │
│         REST API (FastAPI / stub)   GraphQL API (Ariadne)           │
└────────────────────────────┬────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────────┐
│                    Integration Layer                                │
│   LayerIntegrator  ·  KnowledgeGraphBuilder  ·  RDF / JSON export  │
└──────┬─────────────────────┬──────────────────────────────┬─────────┘
       │                     │                              │
┌──────▼───────┐  ┌──────────▼──────────┐  ┌──────────────▼──────────┐
│  Uncertainty │  │   Discourse Layer   │  │   Verse Extraction      │
│  Layer       │  │                     │  │   (Phase 3)             │
│              │  │ ClaimExtractor      │  │                         │
│ Confidence   │  │ DiscourseAnalyzer   │  │ VerseExtractor          │
│ Calibration  │  │ TafsirIntegration   │  │ verse_key_to_index()    │
│ Propagation  │  │ ArgumentMapper      │  │ index_to_verse_key()    │
│ Evidence     │  │ DiscourseExporter   │  │                         │
└──────┬───────┘  └──────────┬──────────┘  └──────────────┬──────────┘
       │                     │                              │
┌──────▼─────────────────────▼──────────────────────────────▼─────────┐
│                        Integrity Layer                              │
│   ModuleRegistry  ·  ComplianceScanner  ·  ConsensusSchema          │
│   PolicyGate      ·  integrity decorators  ·  CitationTracker       │
└─────────────────────────────────────────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────────────┐
│                   Science Modules (58 total)                        │
│   Tier 1: information_geometry_iman  ·  qadar_causal_inference      │
│           algebraic_topology_salah   ·  bayesian_fiqh_network …     │
│   Tier 2: geometric_langlands_fiqh  ·  spectral_graph_quran …       │
│   Tier 3: speculative / exploratory modules                         │
└─────────────────────────────────────────────────────────────────────┘
```

---

## How Layers Connect

### 1. Verse Extraction → Discourse → Uncertainty

```
VerseExtractor.extract_verse("2:255")
    └─▶ ClaimExtractor.extract_claims(verse_text)
            └─▶ ConfidenceCalculator.calculate(claim)
                    └─▶ ConfidenceCalculator.classify_confidence(score)
```

1. `VerseExtractor` resolves a `surah:ayah` key to a sequential index via
   `verse_key_to_index`, then returns a structured verse record.
2. `ClaimExtractor` segments the verse text into individual claims and
   classifies each as `scientific`, `theological`, `historical`, `legal`, or
   `ethical`.
3. `ConfidenceCalculator` applies a weighted Bayesian model across four
   components (`factual_accuracy`, `source_attribution`,
   `uncertainty_calibration`, `consistency`) to produce a score in [0, 1].

### 2. Claims → Integration Layer → Knowledge Graph

```
LayerIntegrator.integrate_all_layers()
    └─▶ KnowledgeGraphBuilder.add_node(...)
    └─▶ KnowledgeGraphBuilder.add_edge(...)
    └─▶ KnowledgeGraphBuilder.export_to_json(path)
```

`LayerIntegrator` pulls structured output from all seven layers (quran,
hadith, tafsir, fiqh, uncertainty, discourse, knowledge_graph), resolves
cross-layer conflicts, and feeds the unified model into
`KnowledgeGraphBuilder`.  The graph is then exported to
`quran/knowledge-graph/kg_export.json`.

### 3. Integrity Gate

Every module and claim passes through the `integrity` layer before it is
registered or served:

- `ModuleRegistry` tracks 58 science modules with tier, status, and
  `ansari_approved` flags.
- `PolicyGate` blocks research-only and speculative modules from appearing
  in production API responses.
- `ComplianceScanner` detects false ijma claims, missing decorators, and
  misattributed citations.

### 4. API Layer

`QuranFrontierAPIStub` (plain Python fallback) and the FastAPI application
(when FastAPI is installed) expose:

| Endpoint                    | Description                            |
|-----------------------------|----------------------------------------|
| `GET /verse/{key}`          | Retrieve verse metadata from KG        |
| `GET /concept/{id}`         | Retrieve concept from corpus           |
| `GET /search?q=...`         | Search concepts by keyword             |
| `POST /claims/extract`      | Extract claims from submitted text     |
| `GET /health`               | Liveness probe                         |

GraphQL introspection is available via `nomos/api/graphql_api.py`.

---

## Getting Started

### Prerequisites

```bash
python3 -m pip install pytest pytest-asyncio fastapi
```

### Run the Test Suite

```bash
cd /Users/mac/Desktop/QuranFrontier
python3 -m pytest tests/ -q
```

### Run a Subset (integration tests only)

```bash
python3 -m pytest tests/test_integration_complete.py -v
```

### Use Key Classes

```python
# Map a verse reference to a sequential index
from quran.verse_extraction.verse_mapping import verse_key_to_index
idx = verse_key_to_index(2, 255)   # → 262

# Extract a verse record (stub mode — no corpus reader required)
from quran.verse_extraction.verse_extractor import VerseExtractor
verse = VerseExtractor().extract_verse("2:255")

# Extract claims from text
from nomos.discourse.claim_extractor import ClaimExtractor
claims = ClaimExtractor().extract_claims("Allah created the heavens and earth")

# Score a claim
from nomos.uncertainty.confidence import ConfidenceCalculator
score = ConfidenceCalculator().calculate(claims[0])   # float in [0, 1]

# Build a knowledge graph
from nomos.integration.knowledge_graph import KnowledgeGraphBuilder
kg = KnowledgeGraphBuilder()
kg.add_node("verse_2:255", "verse", {"surah": 2, "ayah": 255})
```

---

## API Overview

The REST API can be run with:

```bash
uvicorn nomos.api.rest_api:app --reload
```

Without FastAPI installed, import `QuranFrontierAPIStub` directly for
programmatic access:

```python
from nomos.api.rest_api import QuranFrontierAPIStub
stub = QuranFrontierAPIStub()
stub.get_verse("1:1")    # returns verse dict or None
stub.search("water")     # returns list of concept dicts
```

GraphQL schema is defined in `nomos/api/graphql_schema.graphql`.

---

## Directory Structure

```
QuranFrontier/
├── quran/
│   ├── verse_extraction/       # Phase 3 — VerseExtractor, verse_mapping
│   ├── knowledge-graph/        # Exported KG JSON files
│   └── verification/           # Scholarly consensus validation
├── nomos/
│   ├── uncertainty/            # Tasks 14-18: confidence, calibration, evidence
│   ├── discourse/              # Tasks 19-23: claim extraction, tafsir, discourse
│   ├── integration/            # Tasks 24-25: layer integration, KG builder
│   └── api/                   # Tasks 26-27: REST and GraphQL APIs
├── integrity/
│   ├── module_registry.py      # 58-module registry with tier metadata
│   ├── policy_gate.py          # Production access control
│   ├── decorators.py           # @requires_ansari_approval, @research_only
│   ├── audit/scanner.py        # ComplianceScanner
│   └── consensus/schema.py     # ConsensusLevel enum + ConsensusRecord
├── science/                    # 58 science modules
├── tests/                      # All test files
└── docs/                       # Documentation
```

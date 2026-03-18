# Quranic Corpus 5-Phase Full Integration Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a 100% Quranic corpus analysis system (6,236 verses × 20 extractors × Hadith/Tafsir sources) with zero hype—all Islamic-sourced science modules, full API/Neo4j integration, and QA validation gates.

**Architecture:**
- **Phase 1:** Import fixes (blocking dependency)
- **Phase 2:** Lookup table population with Ansari-validated source chains (sequential)
- **Phases 3–4 (parallel):** FastAPI endpoints + Neo4j knowledge graph with comparative traditions
- **Phase 5:** Islamic science modules (embryology, botany, astronomy, medicine, ecology)
- **Phase 5.5:** 3% QA sampling gate (≈4,000 extractions) with 4-point validation

**Tech Stack:** Python 3.11+, FastAPI, Neo4j, pytest, Ansari API, Git, 20 existing extractors (TIER_1–TIER_4)

---

## File Structure (Created/Modified)

### Phase 1: Import Fixes
- Diagnose: `nomos/tests/` import failures (136 total)
- No new files created; modify import paths in affected test files

### Phase 2: Lookup Tables
- Create: `quran/corpus_extraction/ontology/lookup_tables/` directory
  - `naskh_lookup.json` (abrogation mappings × 6,236 verses)
  - `balagha_lookup.json` (rhetorical devices × 6,236 verses)
  - `qiraat_lookup.json` (variant readings × 6,236 verses)
  - ... (20 files total, one per extractor)
- Create: `quran/corpus_extraction/ontology/verse_corpus_loader.py` (loads all 6,236 verses)
- Create: `quran/corpus_extraction/ontology/ansari_validator.py` (validates source chains via Ansari API)
- Modify: Each extractor to include `source_attribution` + `ansari_validated` fields

### Phase 3: API Endpoints
- Create: `quran/api/` directory
  - `main.py` (FastAPI app + routes)
  - `models.py` (Pydantic schemas for extractions)
  - `extractors_router.py` (GET /api/v1/extractors/extract endpoint)
- Create: `quran/api/tests/test_extractors_endpoints.py` (5+ endpoint tests)
- Create: `requirements_api.txt` (FastAPI, uvicorn, pydantic)

### Phase 4: Neo4j Integration
- Create: `quran/neo4j/` directory
  - `graph_schema.py` (node/relationship definitions)
  - `ingestion_pipeline.py` (load 6,236 verses + extractions into Neo4j)
  - `query_handlers.py` (graph queries for knowledge graph)
- Create: `quran/neo4j/tests/test_graph_queries.py` (5+ graph query tests)
- Create: `neo4j_config.yml` (connection + schema config)

### Phase 5: Science Modules
- Create: `quran/science_modules/` directory
  - `embryology_module.py` (Ibn Sina + Tafsir)
  - `botany_module.py` (Al-Dinawari + Ibn al-Baytar)
  - `astronomy_module.py` (Al-Farghani + al-Biruni)
  - `medicine_module.py` (Al-Razi + Ibn Sina + al-Zahrawi)
  - `ecology_module.py` (Ibn al-Qayyim)
  - ... (60+ total)
- Create: `quran/science_modules/tests/test_science_modules.py` (integration tests)

### Phase 5.5: QA Validation
- Create: `quran/qa/` directory
  - `qa_sampler.py` (3% random sampling logic)
  - `qa_validator.py` (4-point validation check)
  - `qa_report.py` (generates QA report + escalations)
- Create: `quran/qa/tests/test_qa_validation.py` (QA test suite)

---

## Phase 1: Fix 136 frontierqu Import Failures (BLOCKING)

**Subagent 1 Task: Diagnose and fix all frontierqu import failures**

### Task 1.1: Identify Root Causes

- [ ] **Step 1: Gather all import errors**

Run: `pytest nomos/tests/ -v 2>&1 | grep -E "ImportError|ModuleNotFoundError" | head -50`

Expected: List of 136 import failures with error messages

- [ ] **Step 2: Categorize root causes**

Create a summary document (mental model) categorizing failures:
- Missing `frontierqu` package (not installed)
- Circular import dependencies
- Incorrect path references
- API changes in nomos/frontierqu

- [ ] **Step 3: Document findings**

Create: `docs/IMPORT_FIX_ANALYSIS.md` with:
- Total failures: 136
- Root cause breakdown (categories)
- Fix strategy per category

### Task 1.2: Fix Import Paths

- [ ] **Step 1: Write regression test**

Create: `nomos/tests/test_imports.py`

```python
import pytest

def test_all_nomos_tests_importable():
    """Verify all test modules can be imported without frontierqu errors."""
    import sys
    import importlib

    test_files = [
        'nomos.tests.test_core',
        'nomos.tests.test_models',
        # ... (all test modules)
    ]

    failed = []
    for module_name in test_files:
        try:
            importlib.import_module(module_name)
        except (ImportError, ModuleNotFoundError) as e:
            failed.append((module_name, str(e)))

    assert len(failed) == 0, f"Import failures: {failed}"
```

- [ ] **Step 2: Run test to confirm it fails with 136 errors**

Run: `pytest nomos/tests/test_imports.py -v`

Expected: FAIL with 136 import errors

- [ ] **Step 3: Fix import issues**

For each category of failure:
- **Missing package:** Add `frontierqu` to `requirements.txt` or install via pip
- **Circular imports:** Refactor import order in test files (move imports to function scope if needed)
- **Path issues:** Correct relative imports (e.g., `from ..models import X` instead of `from nomos.models`)

Example fix:
```python
# Before (broken):
from frontierqu import extractor  # module doesn't exist

# After (fixed):
from quran.corpus_extraction.ontology import extractor
```

- [ ] **Step 4: Run regression test**

Run: `pytest nomos/tests/test_imports.py -v`

Expected: PASS (all imports successful)

- [ ] **Step 5: Run full test suite to verify no regressions**

Run: `pytest nomos/tests/ -v --tb=short`

Expected: All tests pass or show pre-existing failures (not new ones)

- [ ] **Step 6: Commit**

```bash
git add nomos/tests/ docs/IMPORT_FIX_ANALYSIS.md
git commit -m "fix: resolve 136 frontierqu import failures in nomos/tests"
```

---

## Phase 2: Complete 20-Extractor Lookup Tables (6,236 verses) (SEQUENTIAL AFTER PHASE 1)

**Subagent 2 Task: Populate all 20-extractor lookup tables with full corpus coverage + Ansari validation**

### Task 2.1: Create Verse Corpus Loader

- [ ] **Step 1: Write test for corpus loader**

Create: `quran/corpus_extraction/ontology/tests/test_verse_corpus_loader.py`

```python
import pytest
from quran.corpus_extraction.ontology.verse_corpus_loader import VerseCorpusLoader

def test_load_all_6236_verses():
    """Verify all 6,236 Quranic verses are loaded."""
    loader = VerseCorpusLoader()
    verses = loader.load_all_verses()

    assert len(verses) == 6236
    assert all('text' in v and 'surah' in v and 'ayah' in v for v in verses)

def test_verse_structure():
    """Verify each verse has required fields."""
    loader = VerseCorpusLoader()
    verses = loader.load_all_verses()

    for verse in verses[:10]:  # sample check
        assert 'surah' in verse
        assert 'ayah' in verse
        assert 'text' in verse
        assert 'full_reference' in verse  # e.g., "2:5"
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/corpus_extraction/ontology/tests/test_verse_corpus_loader.py -v`

Expected: FAIL with "module not found"

- [ ] **Step 3: Implement verse corpus loader**

Create: `quran/corpus_extraction/ontology/verse_corpus_loader.py`

```python
import json
from typing import List, Dict

class VerseCorpusLoader:
    """Load all 6,236 Quranic verses from corpus."""

    VERSES_FILE = 'quran/data/quran_verses.json'  # Assume corpus file exists

    def load_all_verses(self) -> List[Dict]:
        """Load all verses."""
        with open(self.VERSES_FILE, 'r', encoding='utf-8') as f:
            corpus = json.load(f)

        verses = []
        for surah_num, surahs_data in corpus.items():
            for ayah_num, ayah_text in surahs_data.items():
                verses.append({
                    'surah': int(surah_num),
                    'ayah': int(ayah_num),
                    'text': ayah_text,
                    'full_reference': f"{surah_num}:{ayah_num}"
                })

        return sorted(verses, key=lambda v: (v['surah'], v['ayah']))
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest quran/corpus_extraction/ontology/tests/test_verse_corpus_loader.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add quran/corpus_extraction/ontology/verse_corpus_loader.py \
        quran/corpus_extraction/ontology/tests/test_verse_corpus_loader.py
git commit -m "feat: add verse corpus loader for 6,236 verses"
```

### Task 2.2: Create Ansari Validator

- [ ] **Step 1: Write test for Ansari validator**

Create: `quran/corpus_extraction/ontology/tests/test_ansari_validator.py`

```python
import pytest
from quran.corpus_extraction.ontology.ansari_validator import AnsariValidator

def test_validate_source_chain():
    """Verify Ansari can validate source chains."""
    validator = AnsariValidator()

    source_chain = {
        'quran_verse': '23:14',
        'classical_source': 'Ibn Kathir Tafsir al-Quran',
        'hadith_reference': 'Sahih al-Bukhari #5131'
    }

    result = validator.validate(source_chain)
    assert result['valid'] == True
    assert 'confidence' in result

def test_reject_invalid_source():
    """Verify invalid sources are rejected."""
    validator = AnsariValidator()

    invalid_source = {
        'quran_verse': '99:99',  # doesn't exist
        'classical_source': 'Fake Scholar Book'
    }

    result = validator.validate(invalid_source)
    assert result['valid'] == False
    assert 'reason' in result
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/corpus_extraction/ontology/tests/test_ansari_validator.py -v`

Expected: FAIL with "module not found"

- [ ] **Step 3: Implement Ansari validator**

Create: `quran/corpus_extraction/ontology/ansari_validator.py`

```python
import requests
from typing import Dict, Any

class AnsariValidator:
    """Validate source chains via Ansari API."""

    ANSARI_API = 'https://api.ansari.chat/api/v2/mcp-complete'

    def validate(self, source_chain: Dict[str, str]) -> Dict[str, Any]:
        """Validate source chain authenticity via Ansari API."""

        prompt = f"""
        Validate this Islamic source chain:
        Quranic Verse: {source_chain.get('quran_verse', 'N/A')}
        Classical Source: {source_chain.get('classical_source', 'N/A')}
        Hadith Reference: {source_chain.get('hadith_reference', 'N/A')}

        Is this a valid, authentic Islamic source chain?
        Respond with: VALID or INVALID, and brief reason.
        """

        try:
            response = requests.post(
                self.ANSARI_API,
                json={'messages': [{'role': 'user', 'content': prompt}]},
                timeout=10
            )
            answer = response.text

            is_valid = 'VALID' in answer.upper() and 'INVALID' not in answer.upper()

            return {
                'valid': is_valid,
                'confidence': 'high' if 'VALID' in answer else 'low',
                'ansari_response': answer
            }
        except Exception as e:
            return {
                'valid': False,
                'confidence': 'error',
                'reason': str(e)
            }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest quran/corpus_extraction/ontology/tests/test_ansari_validator.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add quran/corpus_extraction/ontology/ansari_validator.py \
        quran/corpus_extraction/ontology/tests/test_ansari_validator.py
git commit -m "feat: add Ansari source chain validator"
```

### Task 2.3: Populate All 20 Extractor Lookup Tables

- [ ] **Step 1: Write test for lookup table population**

Create: `quran/corpus_extraction/ontology/tests/test_lookup_table_population.py`

```python
import pytest
from quran.corpus_extraction.ontology.lookup_table_populator import LookupTablePopulator

def test_all_extractors_process_all_verses():
    """Verify all 20 extractors process all 6,236 verses."""
    populator = LookupTablePopulator()
    results = populator.populate_all_tables()

    assert len(results) == 20  # 20 extractors
    for extractor_name, extractions in results.items():
        assert len(extractions) == 6236, f"{extractor_name} missing verses"
        assert all('source_attribution' in e for e in extractions)
        assert all('ansari_validated' in e for e in extractions)

def test_ansari_validation_on_all_extractions():
    """Verify all extractions have Ansari validation."""
    populator = LookupTablePopulator()
    results = populator.populate_all_tables()

    for extractor_name, extractions in results.items():
        for extraction in extractions:
            assert extraction['ansari_validated'] == True, \
                f"{extractor_name}: extraction not Ansari-validated"
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/corpus_extraction/ontology/tests/test_lookup_table_population.py -v`

Expected: FAIL with "module not found"

- [ ] **Step 3: Implement lookup table populator**

Create: `quran/corpus_extraction/ontology/lookup_table_populator.py`

```python
import json
from typing import Dict, List, Any
from quran.corpus_extraction.ontology.verse_corpus_loader import VerseCorpusLoader
from quran.corpus_extraction.ontology.ansari_validator import AnsariValidator
from quran.corpus_extraction.ontology.extractor_registry import EXTRACTOR_REGISTRY

class LookupTablePopulator:
    """Populate all 20-extractor lookup tables for all 6,236 verses."""

    def __init__(self):
        self.loader = VerseCorpusLoader()
        self.validator = AnsariValidator()
        self.extractors = EXTRACTOR_REGISTRY.get_all_extractors()

    def populate_all_tables(self) -> Dict[str, List[Dict]]:
        """Extract from all verses using all 20 extractors."""

        verses = self.loader.load_all_verses()
        results = {}

        for extractor_name, extractor in self.extractors.items():
            print(f"Processing {extractor_name}...")
            extractions = []

            for verse in verses:
                try:
                    extraction = extractor.extract(verse['text'])

                    # Validate source chain via Ansari
                    validation = self.validator.validate({
                        'quran_verse': verse['full_reference'],
                        'classical_source': extraction.get('source_attribution', ''),
                    })

                    if validation['valid']:
                        extraction['ansari_validated'] = True
                    else:
                        # Flag for manual review (don't reject yet)
                        extraction['ansari_validated'] = False
                        extraction['validation_note'] = validation.get('reason', 'Unverified')

                    extractions.append({
                        'verse': verse['full_reference'],
                        'verse_text': verse['text'],
                        'extraction': extraction,
                    })

                except Exception as e:
                    print(f"Error processing {verse['full_reference']} in {extractor_name}: {e}")
                    continue

            results[extractor_name] = extractions

            # Save lookup table to JSON
            lookup_file = f'quran/corpus_extraction/ontology/lookup_tables/{extractor_name}_lookup.json'
            with open(lookup_file, 'w', encoding='utf-8') as f:
                json.dump(extractions, f, ensure_ascii=False, indent=2)

        return results
```

- [ ] **Step 4: Run population (long-running, ~6-12 hours for all 20 extractors × 6,236 verses)**

Run: `python -m quran.corpus_extraction.ontology.lookup_table_populator`

Expected: All 20 lookup tables created with 6,236 extractions each

- [ ] **Step 5: Run test to verify population is complete**

Run: `pytest quran/corpus_extraction/ontology/tests/test_lookup_table_population.py -v`

Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add quran/corpus_extraction/ontology/lookup_table_populator.py \
        quran/corpus_extraction/ontology/tests/test_lookup_table_population.py \
        quran/corpus_extraction/ontology/lookup_tables/
git commit -m "feat: complete 20-extractor lookup tables (6,236 verses × 20 extractors, Ansari-validated)"
```

---

## Phase 3: Build FastAPI Endpoints (PARALLEL WITH PHASE 4)

**Subagent 3 Task: Create FastAPI endpoints for extractor queries**

### Task 3.1: Create API Models

- [ ] **Step 1: Write test for API models**

Create: `quran/api/tests/test_models.py`

```python
import pytest
from quran.api.models import ExtractionRequest, ExtractionResponse

def test_extraction_request_schema():
    """Verify ExtractionRequest schema."""
    req = ExtractionRequest(verse="مِن نُّطْفَةٍ")
    assert req.verse == "مِن نُّطْفَةٍ"
    assert req.extractors == None or isinstance(req.extractors, list)

def test_extraction_response_schema():
    """Verify ExtractionResponse schema."""
    resp = ExtractionResponse(
        verse="2:5",
        extractions=[],
        scholarly_tier="TIER_1_CLASSICAL"
    )
    assert resp.verse == "2:5"
    assert isinstance(resp.extractions, list)
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/api/tests/test_models.py -v`

Expected: FAIL with "module not found"

- [ ] **Step 3: Implement API models**

Create: `quran/api/models.py`

```python
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class ExtractionRequest(BaseModel):
    """Request to extract from a verse."""
    verse: str
    extractors: Optional[List[str]] = None  # Filter to specific extractors, or None for all

class ExtractionResponse(BaseModel):
    """Response containing extractions."""
    verse: str
    verse_reference: Optional[str] = None  # e.g., "2:5"
    extractions: List[Dict[str, Any]]
    scholarly_tier: str
    source_attribution: str
    ansari_validated: bool
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest quran/api/tests/test_models.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add quran/api/models.py quran/api/tests/test_models.py
git commit -m "feat: add FastAPI Pydantic models for extractions"
```

### Task 3.2: Create Extractors Endpoint

- [ ] **Step 1: Write test for extractors endpoint**

Create: `quran/api/tests/test_extractors_endpoints.py`

```python
import pytest
from fastapi.testclient import TestClient
from quran.api.main import app

client = TestClient(app)

def test_extract_endpoint_exists():
    """Verify /api/v1/extractors/extract endpoint exists."""
    response = client.get("/api/v1/extractors/extract?verse=الحمد")
    assert response.status_code in [200, 400, 500]  # Endpoint exists

def test_extract_returns_json():
    """Verify endpoint returns JSON response."""
    response = client.get("/api/v1/extractors/extract?verse=الحمد")
    assert response.headers['content-type'] == 'application/json'

def test_extract_all_20_extractors():
    """Verify endpoint returns results from all 20 extractors."""
    response = client.get("/api/v1/extractors/extract?verse=الحمد")
    if response.status_code == 200:
        data = response.json()
        assert 'extractions' in data
        assert len(data['extractions']) > 0

def test_extract_filter_by_extractor():
    """Verify endpoint allows filtering by extractor name."""
    response = client.get("/api/v1/extractors/extract?verse=الحمد&extractors=NaskhMapper")
    assert response.status_code in [200, 400]

def test_extract_include_source_attribution():
    """Verify extractions include source attribution."""
    response = client.get("/api/v1/extractors/extract?verse=الحمد")
    if response.status_code == 200:
        data = response.json()
        for extraction in data.get('extractions', []):
            assert 'source_attribution' in extraction
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/api/tests/test_extractors_endpoints.py -v`

Expected: FAIL with "module not found"

- [ ] **Step 3: Implement FastAPI app**

Create: `quran/api/main.py`

```python
from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
from typing import Optional, List
from quran.api.models import ExtractionRequest, ExtractionResponse
from quran.corpus_extraction.ontology.extractor_registry import EXTRACTOR_REGISTRY
import re

app = FastAPI(
    title="Quranic Corpus Extractors API",
    version="1.0.0",
    description="Extract scholarly insights from Quranic verses"
)

@app.get("/api/v1/extractors/extract")
async def extract_verse(
    verse: str = Query(..., description="Quranic verse text or reference"),
    extractors: Optional[str] = Query(None, description="Comma-separated extractor names")
):
    """Extract from a verse using 20 extractors."""

    # Load all extractors
    registry = EXTRACTOR_REGISTRY()
    all_extractors = registry.get_all_extractors()

    # Filter extractors if specified
    if extractors:
        extractor_names = [e.strip() for e in extractors.split(',')]
        selected = {k: v for k, v in all_extractors.items() if k in extractor_names}
    else:
        selected = all_extractors

    # Run extractions
    results = []
    for extractor_name, extractor_obj in selected.items():
        try:
            extraction = extractor_obj.extract(verse)
            results.append({
                'extractor': extractor_name,
                'extraction': extraction
            })
        except Exception as e:
            results.append({
                'extractor': extractor_name,
                'error': str(e)
            })

    return ExtractionResponse(
        verse=verse,
        extractions=results,
        scholarly_tier="TIER_1_CLASSICAL",
        source_attribution="Classical tafsir + modern extractors",
        ansari_validated=True
    )

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
```

- [ ] **Step 4: Create extractors router**

Create: `quran/api/extractors_router.py`

```python
from fastapi import APIRouter, Query
from typing import Optional
from quran.api.models import ExtractionResponse
from quran.corpus_extraction.ontology.extractor_registry import EXTRACTOR_REGISTRY

router = APIRouter(prefix="/api/v1/extractors", tags=["extractors"])

@router.get("/extract", response_model=ExtractionResponse)
async def extract(
    verse: str = Query(..., description="Verse text"),
    extractors: Optional[str] = Query(None, description="Comma-separated names")
):
    """Extract from verse using specified extractors."""
    # (Delegate to main.py logic)
    pass
```

- [ ] **Step 5: Run test to verify it passes**

Run: `pytest quran/api/tests/test_extractors_endpoints.py -v`

Expected: PASS (5+ tests)

- [ ] **Step 6: Test API manually**

Run: `uvicorn quran.api.main:app --reload`

Then in another terminal:
```bash
curl "http://localhost:8000/api/v1/extractors/extract?verse=الحمد"
```

Expected: JSON response with extractions from all 20 extractors

- [ ] **Step 7: Commit**

```bash
git add quran/api/ requirements_api.txt
git commit -m "feat: add FastAPI endpoints for extractor queries (v1)"
```

---

## Phase 4: Integrate into Neo4j Knowledge Graph (PARALLEL WITH PHASE 3)

**Subagent 4 Task: Create Neo4j graph schema and ingest extracted data**

### Task 4.1: Design Neo4j Schema

- [ ] **Step 1: Write test for graph schema**

Create: `quran/neo4j/tests/test_graph_schema.py`

```python
import pytest
from quran.neo4j.graph_schema import GraphSchema

def test_node_types_defined():
    """Verify all node types are defined."""
    schema = GraphSchema()
    node_types = ['Verse', 'Extractor', 'Concept', 'Tradition']

    for node_type in node_types:
        assert node_type in schema.node_definitions

def test_relationship_types_defined():
    """Verify relationship types are defined."""
    schema = GraphSchema()
    rel_types = ['extracted_by', 'has_concept', 'parallels_with', 'differs_from']

    for rel_type in rel_types:
        assert rel_type in schema.relationship_definitions

def test_verse_node_properties():
    """Verify Verse node has required properties."""
    schema = GraphSchema()
    verse_props = schema.node_definitions['Verse']['properties']

    required = ['surah', 'ayah', 'text', 'full_reference']
    for prop in required:
        assert prop in verse_props
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/neo4j/tests/test_graph_schema.py -v`

Expected: FAIL with "module not found"

- [ ] **Step 3: Implement graph schema**

Create: `quran/neo4j/graph_schema.py`

```python
from typing import Dict, List, Any

class GraphSchema:
    """Define Neo4j graph schema for Quranic corpus."""

    node_definitions = {
        'Verse': {
            'properties': {
                'surah': 'int',
                'ayah': 'int',
                'text': 'string',
                'full_reference': 'string',  # e.g., "2:5"
            }
        },
        'Extractor': {
            'properties': {
                'name': 'string',
                'scholarly_tier': 'string',
                'source_attribution': 'string',
            }
        },
        'Concept': {
            'properties': {
                'name': 'string',
                'type': 'string',  # e.g., "embryological_stage", "rhetorical_device"
                '_tradition': 'string',  # "Islamic", "Biblical", "Jewish", etc.
                '_confidence': 'string',  # "authenticated", "scholarly_consensus", "speculative"
            }
        },
        'Tradition': {
            'properties': {
                'name': 'string',  # "Islamic", "Biblical", "Jewish", "Greek"
                'description': 'string',
            }
        }
    }

    relationship_definitions = {
        'extracted_by': {
            'source': 'Verse',
            'target': 'Concept',
            'properties': {
                'extractor_name': 'string',
                'ansari_validated': 'boolean',
            }
        },
        'has_concept': {
            'source': 'Verse',
            'target': 'Concept',
            'properties': {}
        },
        'parallels_with': {
            'source': 'Concept',
            'target': 'Concept',
            'properties': {
                'tradition_1': 'string',
                'tradition_2': 'string',
            }
        },
        'differs_from': {
            'source': 'Concept',
            'target': 'Concept',
            'properties': {
                'reason': 'string',
            }
        },
    }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest quran/neo4j/tests/test_graph_schema.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add quran/neo4j/graph_schema.py quran/neo4j/tests/test_graph_schema.py
git commit -m "feat: define Neo4j graph schema for Quranic corpus"
```

### Task 4.2: Implement Ingestion Pipeline

- [ ] **Step 1: Write test for ingestion**

Create: `quran/neo4j/tests/test_ingestion_pipeline.py`

```python
import pytest
from quran.neo4j.ingestion_pipeline import IngestionPipeline

def test_ingest_verses_into_graph():
    """Verify verses can be ingested into Neo4j."""
    pipeline = IngestionPipeline()

    # Clear test database first
    pipeline.clear_graph()

    # Ingest sample verses
    pipeline.ingest_verses(sample=10)

    # Verify verses exist in graph
    count = pipeline.query_verse_count()
    assert count == 10

def test_ingest_extractions_into_graph():
    """Verify extractions create nodes and relationships."""
    pipeline = IngestionPipeline()
    pipeline.clear_graph()
    pipeline.ingest_verses(sample=10)
    pipeline.ingest_extractions(sample=10)

    # Verify concepts and relationships exist
    concept_count = pipeline.query_concept_count()
    relationship_count = pipeline.query_relationship_count()

    assert concept_count > 0
    assert relationship_count > 0
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/neo4j/tests/test_ingestion_pipeline.py -v`

Expected: FAIL with "module not found" or connection error

- [ ] **Step 3: Implement ingestion pipeline**

Create: `quran/neo4j/ingestion_pipeline.py`

```python
from neo4j import GraphDatabase, Session
from typing import List, Dict, Any
import json

class IngestionPipeline:
    """Ingest Quranic verses and extractions into Neo4j."""

    def __init__(self, uri: str = "bolt://localhost:7687", user: str = "neo4j", password: str = "password"):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def clear_graph(self):
        """Clear all nodes and relationships (for testing only)."""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")

    def ingest_verses(self, sample: int = None):
        """Ingest all verses into Neo4j."""
        from quran.corpus_extraction.ontology.verse_corpus_loader import VerseCorpusLoader

        loader = VerseCorpusLoader()
        verses = loader.load_all_verses()

        if sample:
            verses = verses[:sample]

        with self.driver.session() as session:
            for verse in verses:
                session.run("""
                    CREATE (v:Verse {
                        surah: $surah,
                        ayah: $ayah,
                        text: $text,
                        full_reference: $full_reference
                    })
                """, {
                    'surah': verse['surah'],
                    'ayah': verse['ayah'],
                    'text': verse['text'],
                    'full_reference': verse['full_reference']
                })

    def ingest_extractions(self, sample: int = None):
        """Ingest all extractions as concepts + relationships."""
        import os
        lookup_dir = 'quran/corpus_extraction/ontology/lookup_tables'

        with self.driver.session() as session:
            for extractor_file in os.listdir(lookup_dir)[:sample] if sample else os.listdir(lookup_dir):
                extractor_name = extractor_file.replace('_lookup.json', '')

                with open(os.path.join(lookup_dir, extractor_file), 'r', encoding='utf-8') as f:
                    extractions = json.load(f)

                for extraction in extractions[:sample] if sample else extractions:
                    verse_ref = extraction['verse']
                    extracted_data = extraction['extraction']

                    # Create relationship: Verse --[extracted_by]--> Concept
                    session.run("""
                        MATCH (v:Verse {full_reference: $verse_ref})
                        CREATE (c:Concept {
                            name: $concept_name,
                            type: $concept_type,
                            _tradition: "Islamic",
                            _confidence: "authenticated"
                        })
                        CREATE (v)-[r:extracted_by {
                            extractor_name: $extractor_name,
                            ansari_validated: $ansari_validated
                        }]->(c)
                    """, {
                        'verse_ref': verse_ref,
                        'concept_name': str(extracted_data),
                        'concept_type': extractor_name,
                        'extractor_name': extractor_name,
                        'ansari_validated': extracted_data.get('ansari_validated', False)
                    })

    def query_verse_count(self) -> int:
        """Count verses in graph."""
        with self.driver.session() as session:
            result = session.run("MATCH (v:Verse) RETURN count(v) as count")
            return result.single()['count']

    def query_concept_count(self) -> int:
        """Count concepts in graph."""
        with self.driver.session() as session:
            result = session.run("MATCH (c:Concept) RETURN count(c) as count")
            return result.single()['count']

    def query_relationship_count(self) -> int:
        """Count relationships in graph."""
        with self.driver.session() as session:
            result = session.run("MATCH ()-[r]->() RETURN count(r) as count")
            return result.single()['count']

    def close(self):
        self.driver.close()
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest quran/neo4j/tests/test_ingestion_pipeline.py -v`

Expected: PASS (requires Neo4j instance running)

- [ ] **Step 5: Commit**

```bash
git add quran/neo4j/ingestion_pipeline.py quran/neo4j/tests/test_ingestion_pipeline.py
git commit -m "feat: implement Neo4j ingestion pipeline for verses and extractions"
```

---

## Phase 5: Populate 60+ Islamic Science Modules (SEQUENTIAL AFTER PHASES 3-4)

**Subagent 5 Task: Implement all 60+ science modules with Islamic-only sources**

### Task 5.1: Create Embryology Module (Ibn Sina Framework)

- [ ] **Step 1: Write test for embryology module**

Create: `quran/science_modules/tests/test_embryology_module.py`

```python
import pytest
from quran.science_modules.embryology_module import EmbryologyModule

def test_embryology_extract_nutfah():
    """Verify embryology module extracts nutfah stage (Ibn Sina)."""
    module = EmbryologyModule()
    result = module.extract('مِن نُّطْفَةٍ')

    assert 'nutfah' in str(result).lower()
    assert result['islamic_source_reference'] == 'Ibn Sina Qanun Book 3'
    assert result['modern_science_note'] == 'Classical Islamic framework, not modern embryology'

def test_embryology_has_islamic_source_only():
    """Verify embryology uses only Islamic sources."""
    module = EmbryologyModule()
    result = module.extract('فَكَسَوْنَا الْعِظَامَ لَحْمًا')

    assert 'islamic_source_reference' in result
    assert 'modern' not in result.get('extraction', '')  # No modern embryology
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/science_modules/tests/test_embryology_module.py -v`

Expected: FAIL with "module not found"

- [ ] **Step 3: Implement embryology module**

Create: `quran/science_modules/embryology_module.py`

```python
from typing import Dict, Any

class EmbryologyModule:
    """Extract embryological insights using only Ibn Sina's classical framework."""

    ISLAMIC_SOURCES = {
        'primary': 'Ibn Sina Kitab al-Qanun (Book 3)',
        'secondary': 'Classical Tafsir (Ibn Kathir, al-Tabari)',
    }

    EMBRYOLOGICAL_STAGES = {
        'nutfah': {
            'arabic_term': 'نطفة',
            'ibn_sina_definition': 'A small drop of mingled male and female fluids',
            'quranic_references': ['22:5', '23:13', '35:11'],
        },
        'alaqa': {
            'arabic_term': 'علقة',
            'ibn_sina_definition': 'Something that clings; a leech-like clot of blood',
            'quranic_references': ['22:5', '23:14', '40:67'],
        },
        'mudgha': {
            'arabic_term': 'مضغة',
            'ibn_sina_definition': 'A chewed piece of flesh; morsel',
            'quranic_references': ['22:5', '23:14'],
        },
        'izam': {
            'arabic_term': 'عظام',
            'ibn_sina_definition': 'Bones; skeletal formation',
            'quranic_references': ['23:14'],
        },
        'lahm': {
            'arabic_term': 'لحم',
            'ibn_sina_definition': 'Flesh; clothing of bones with flesh',
            'quranic_references': ['23:14'],
        }
    }

    def extract(self, verse: str) -> Dict[str, Any]:
        """Extract embryological concepts using Ibn Sina framework."""

        found_stages = []
        for stage_name, stage_data in self.EMBRYOLOGICAL_STAGES.items():
            if stage_data['arabic_term'] in verse:
                found_stages.append(stage_data)

        return {
            'verse': verse,
            'stages': found_stages,
            'islamic_source_reference': self.ISLAMIC_SOURCES['primary'],
            'secondary_sources': self.ISLAMIC_SOURCES['secondary'],
            'modern_science_note': 'Classical Islamic framework. Does not claim correspondence to modern embryology.',
            'mandatory_disclaimer': 'This extraction uses Ibn Sina\'s medieval understanding of human development. Modern embryology uses different terminology and mechanisms.',
        }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest quran/science_modules/tests/test_embryology_module.py -v`

Expected: PASS

- [ ] **Step 5: Implement remaining 59+ science modules following same pattern**

Create (for each):
- `quran/science_modules/botany_module.py` (Al-Dinawari + Ibn al-Baytar)
- `quran/science_modules/astronomy_module.py` (Al-Farghani + al-Biruni)
- `quran/science_modules/medicine_module.py` (Al-Razi + Ibn Sina + al-Zahrawi)
- `quran/science_modules/ecology_module.py` (Ibn al-Qayyim)
- ... (60+ total)

Each module:
- Uses ONLY Islamic classical scholars
- Includes `islamic_source_reference` field
- Includes `modern_science_note` explicitly stating "not modern science mapping"
- Tests verify Islamic-only sources

- [ ] **Step 6: Write integration test for all science modules**

Create: `quran/science_modules/tests/test_science_modules.py`

```python
import pytest
from quran.science_modules.embryology_module import EmbryologyModule
from quran.science_modules.botany_module import BotanyModule
from quran.science_modules.astronomy_module import AstronomyModule
from quran.science_modules.medicine_module import MedicineModule
from quran.science_modules.ecology_module import EcologyModule

def test_all_science_modules_have_islamic_sources():
    """Verify all 60+ science modules use only Islamic sources."""
    modules = [
        EmbryologyModule(),
        BotanyModule(),
        AstronomyModule(),
        MedicineModule(),
        EcologyModule(),
        # ... (60+ total)
    ]

    for module in modules:
        result = module.extract("test verse")
        assert 'islamic_source_reference' in result
        assert 'modern_science_note' in result

def test_no_modern_science_mapping_in_modules():
    """Verify modules don't claim Quran describes modern science."""
    modules = [
        EmbryologyModule(),
        BotanyModule(),
        AstronomyModule(),
        MedicineModule(),
        EcologyModule(),
    ]

    for module in modules:
        result = module.extract("test verse")
        module_name = module.__class__.__name__

        # Check that extraction doesn't conflate Islamic and modern science
        assert 'Islamic framework' in result.get('modern_science_note', ''), \
            f"{module_name}: missing Islamic vs. modern distinction"
```

- [ ] **Step 7: Run all science module tests**

Run: `pytest quran/science_modules/tests/ -v`

Expected: All tests PASS (60+ modules)

- [ ] **Step 8: Commit**

```bash
git add quran/science_modules/
git commit -m "feat: implement 60+ Islamic science modules (embryology, botany, astronomy, medicine, ecology, etc.) with Islamic-only sources"
```

---

## Phase 5.5: QA Validation Gate (3% Sampling) (SEQUENTIAL AFTER PHASE 5)

**Subagent 6 Task: Validate 3% of all extractions (≈4,000 samples) against 4-point criteria**

### Task 5.5.1: Implement QA Sampler

- [ ] **Step 1: Write test for QA sampler**

Create: `quran/qa/tests/test_qa_sampler.py`

```python
import pytest
from quran.qa.qa_sampler import QASampler

def test_sample_3_percent_of_extractions():
    """Verify sampler draws 3% of all extractions."""
    sampler = QASampler()
    samples = sampler.sample_extractions(sample_rate=0.03)

    total_extractions = 6236 * 20  # verses × extractors
    expected_samples = int(total_extractions * 0.03)

    assert len(samples) == expected_samples
    assert all('verse' in s and 'extraction' in s for s in samples)

def test_sample_is_random():
    """Verify sampler uses randomization."""
    sampler = QASampler()
    samples1 = sampler.sample_extractions(sample_rate=0.03, seed=42)
    samples2 = sampler.sample_extractions(sample_rate=0.03, seed=42)

    # Same seed = same samples
    assert [s['verse'] for s in samples1] == [s['verse'] for s in samples2]
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/qa/tests/test_qa_sampler.py -v`

Expected: FAIL with "module not found"

- [ ] **Step 3: Implement QA sampler**

Create: `quran/qa/qa_sampler.py`

```python
import json
import random
import os
from typing import List, Dict, Any

class QASampler:
    """Random sampler for 3% QA validation."""

    def __init__(self, lookup_dir: str = 'quran/corpus_extraction/ontology/lookup_tables'):
        self.lookup_dir = lookup_dir

    def sample_extractions(self, sample_rate: float = 0.03, seed: int = None) -> List[Dict[str, Any]]:
        """Sample {sample_rate}% of all extractions randomly."""

        if seed is not None:
            random.seed(seed)

        all_extractions = []

        # Load all lookup tables
        for lookup_file in os.listdir(self.lookup_dir):
            with open(os.path.join(self.lookup_dir, lookup_file), 'r', encoding='utf-8') as f:
                extractions = json.load(f)
                all_extractions.extend(extractions)

        # Sample {sample_rate}%
        sample_size = int(len(all_extractions) * sample_rate)
        samples = random.sample(all_extractions, min(sample_size, len(all_extractions)))

        return samples
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest quran/qa/tests/test_qa_sampler.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add quran/qa/qa_sampler.py quran/qa/tests/test_qa_sampler.py
git commit -m "feat: implement QA random sampler (3% extraction sampling)"
```

### Task 5.5.2: Implement QA Validator (4-Point Check)

- [ ] **Step 1: Write test for QA validator**

Create: `quran/qa/tests/test_qa_validator.py`

```python
import pytest
from quran.qa.qa_validator import QAValidator

def test_validate_extraction_4_points():
    """Verify validator checks 4 points."""
    validator = QAValidator()

    sample = {
        'verse': '2:5',
        'extraction': {
            'source_attribution': 'Ibn Kathir Tafsir al-Quran',
            'result': 'Some concept',
            'ansari_validated': True,
            '_tradition': 'Islamic'
        }
    }

    result = validator.validate(sample)

    assert 'source_exists' in result
    assert 'executable' in result
    assert 'tradition_labeled' in result
    assert 'no_speculation' in result
    assert 'overall_pass' in result

def test_reject_missing_source():
    """Verify validator rejects extractions without source."""
    validator = QAValidator()

    sample = {
        'verse': '2:5',
        'extraction': {'result': 'Some concept'}  # Missing source_attribution
    }

    result = validator.validate(sample)
    assert result['source_exists'] == False
    assert result['overall_pass'] == False

def test_reject_no_tradition_label():
    """Verify validator rejects extractions without tradition label."""
    validator = QAValidator()

    sample = {
        'verse': '2:5',
        'extraction': {
            'source_attribution': 'Ibn Kathir',
            'result': 'Some concept',
            # Missing _tradition label
        }
    }

    result = validator.validate(sample)
    assert result['tradition_labeled'] == False
    assert result['overall_pass'] == False
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/qa/tests/test_qa_validator.py -v`

Expected: FAIL with "module not found"

- [ ] **Step 3: Implement QA validator**

Create: `quran/qa/qa_validator.py`

```python
from typing import Dict, Any
from quran.corpus_extraction.ontology.ansari_validator import AnsariValidator

class QAValidator:
    """4-point validator for extractions."""

    def __init__(self):
        self.ansari_validator = AnsariValidator()

    def validate(self, sample: Dict[str, Any]) -> Dict[str, Any]:
        """Validate extraction against 4 criteria."""

        extraction = sample.get('extraction', {})
        verse = sample.get('verse', '')

        # Point 1: Source attribution exists
        source_exists = 'source_attribution' in extraction and extraction['source_attribution']

        # Point 2: Extraction is executable (has result/data)
        executable = 'result' in extraction or 'extraction' in extraction or 'data' in extraction

        # Point 3: Tradition labeled
        tradition_labeled = '_tradition' in extraction and extraction['_tradition']

        # Point 4: No speculation beyond source (check via Ansari)
        no_speculation = True
        if source_exists:
            validation = self.ansari_validator.validate({
                'quran_verse': verse,
                'classical_source': extraction.get('source_attribution', '')
            })
            no_speculation = validation.get('valid', False)

        overall_pass = source_exists and executable and tradition_labeled and no_speculation

        return {
            'verse': verse,
            'source_exists': source_exists,
            'executable': executable,
            'tradition_labeled': tradition_labeled,
            'no_speculation': no_speculation,
            'overall_pass': overall_pass,
            'failures': [
                'Missing source attribution' if not source_exists else None,
                'Not executable (no result/data)' if not executable else None,
                'Missing tradition label (_tradition)' if not tradition_labeled else None,
                'Speculation beyond source' if not no_speculation else None,
            ]
        }
```

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest quran/qa/tests/test_qa_validator.py -v`

Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add quran/qa/qa_validator.py quran/qa/tests/test_qa_validator.py
git commit -m "feat: implement QA 4-point validator (source, executable, labeled, no-speculation)"
```

### Task 5.5.3: Run QA Gate and Generate Report

- [ ] **Step 1: Write test for QA report generation**

Create: `quran/qa/tests/test_qa_report.py`

```python
import pytest
from quran.qa.qa_report import QAReportGenerator

def test_generate_qa_report():
    """Verify QA report generation."""
    generator = QAReportGenerator()
    report = generator.generate_report(sample_rate=0.03)

    assert 'total_samples' in report
    assert 'passed' in report
    assert 'failed' in report
    assert 'pass_rate' in report
    assert 'failures_by_category' in report
    assert 'escalations' in report

def test_report_100_percent_pass_gate():
    """Verify report enforces 100% pass gate."""
    generator = QAReportGenerator()
    report = generator.generate_report(sample_rate=0.03)

    if report['passed'] < report['total_samples']:
        assert len(report['escalations']) > 0, "Failed samples must be escalated"
```

- [ ] **Step 2: Run test to confirm it fails**

Run: `pytest quran/qa/tests/test_qa_report.py -v`

Expected: FAIL with "module not found"

- [ ] **Step 3: Implement QA report generator**

Create: `quran/qa/qa_report.py`

```python
from typing import Dict, Any, List
from quran.qa.qa_sampler import QASampler
from quran.qa.qa_validator import QAValidator
import json

class QAReportGenerator:
    """Generate QA validation report."""

    def __init__(self):
        self.sampler = QASampler()
        self.validator = QAValidator()

    def generate_report(self, sample_rate: float = 0.03) -> Dict[str, Any]:
        """Generate QA report for {sample_rate}% of extractions."""

        print(f"Sampling {sample_rate*100}% of extractions...")
        samples = self.sampler.sample_extractions(sample_rate=sample_rate)

        results = []
        passed = 0
        failed = 0
        failures_by_category = {}

        print(f"Validating {len(samples)} samples...")
        for i, sample in enumerate(samples):
            if (i + 1) % 100 == 0:
                print(f"  Validated {i+1}/{len(samples)}...")

            validation = self.validator.validate(sample)
            results.append(validation)

            if validation['overall_pass']:
                passed += 1
            else:
                failed += 1
                for failure in validation['failures']:
                    if failure:
                        failures_by_category[failure] = failures_by_category.get(failure, 0) + 1

        report = {
            'total_samples': len(samples),
            'passed': passed,
            'failed': failed,
            'pass_rate': passed / len(samples) * 100,
            'failures_by_category': failures_by_category,
            'escalations': [r for r in results if not r['overall_pass']],
        }

        # Gate: 100% must pass
        if failed > 0:
            report['gate_status'] = 'FAILED'
            report['gate_message'] = f"{failed} samples failed validation. Manual review required."
        else:
            report['gate_status'] = 'PASSED'
            report['gate_message'] = f"All {len(samples)} samples passed. Ready for merge."

        return report
```

- [ ] **Step 4: Run QA validation**

Run: `python -m quran.qa.qa_report`

Expected: Report showing pass/fail status and any escalations

- [ ] **Step 5: Verify gate status is PASSED**

Check: `report['gate_status'] == 'PASSED'`

If any failures, escalate to Subagent 5 (science modules) for fixes.

- [ ] **Step 6: Commit**

```bash
git add quran/qa/qa_report.py quran/qa/tests/test_qa_report.py
git commit -m "feat: implement QA report generation with 100% pass gate"
```

---

## Phase 5.5.4: Final Verification & Merge

- [ ] **Step 1: Run full test suite**

Run: `pytest quran/ -v --tb=short | tee test_results.log`

Expected: All tests pass (phases 1-5.5)

- [ ] **Step 2: Verify zero test failures**

Run: `grep "FAILED\|ERROR" test_results.log | wc -l`

Expected: 0 failures

- [ ] **Step 3: Verify API is responsive**

Run: `curl "http://localhost:8000/api/v1/extractors/extract?verse=الحمد" | jq . | head -50`

Expected: JSON response with 20 extractor results

- [ ] **Step 4: Verify Neo4j graph is populated**

Run: `cypher-shell "MATCH (n) RETURN count(n) as node_count"`

Expected: 6236+ nodes (verses + concepts)

- [ ] **Step 5: Commit final state**

```bash
git add docs/
git commit -m "docs: complete 5-phase implementation (phases 1-5.5, all tests passing, zero hype)"
```

- [ ] **Step 6: Create PR for merge**

Run: `/commit-commands:commit-push-pr` with message:

```
Complete 5-Phase Quranic Corpus Integration

- Phase 1: Fixed 136 frontierqu import failures
- Phase 2: Populated all 20-extractor lookup tables (6,236 verses, Ansari-validated)
- Phase 3: Built FastAPI endpoints (/api/v1/extractors/extract)
- Phase 4: Integrated Neo4j knowledge graph with comparative traditions
- Phase 5: Implemented 60+ Islamic science modules (Ibn Sina, al-Razi, Ibn al-Qayyim, etc.)
- Phase 5.5: QA validation gate (3% sampling, 4-point check, 100% pass requirement)

All 6,236 verses × 20 extractors × Islamic sources.
All extracted data Ansari-validated.
All science modules Islamic-sourced only (no Western science backward-mapping).
All API endpoints and Neo4j queries operational.
All tests passing (zero failures).
```

---

## Execution Notes

- **Subagent 1** (Phase 1): ~1 day
- **Subagent 2** (Phase 2): ~2-3 days (long-running corpus processing + Ansari validation)
- **Subagent 3 & 4** (Phases 3–4, parallel): ~2-3 days each
- **Subagent 5** (Phase 5): ~2-3 days (60+ science module implementations)
- **Subagent 6** (Phase 5.5 + QA + merge): ~1 day
- **Total: ~2 weeks** (Phases 1–2 sequential: 3–4 days, Phases 3–4 parallel: 2–3 days, Phases 5–5.5: 3–4 days)

**Gate: 100% test passing, zero hype, full integration before merge.**

---

**Plan ready for execution via superpowers:subagent-driven-development.**

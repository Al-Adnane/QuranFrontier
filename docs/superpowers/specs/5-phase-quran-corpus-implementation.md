# 5-Phase Quran Corpus Implementation Spec
## Approach A+: Subagent Waterfall with Islamic Source Validation

**Status:** Ready for Execution
**Version:** 1.0
**Date:** 2026-03-18
**Execution Model:** C without 0 errors (Phases 1-2 sequential, 3-4 parallel, Phase 5 sequential, Phase 5.5 QA gate)

---

## Executive Summary

Build a comprehensive Quranic corpus system with:
- **6,236 verses** processed through **20 scholarly extractors**
- **5 Islamic science modules** (Embryology, Botany, Medicine, Astronomy, Ecology) grounded in classical Islamic sources only
- **FastAPI v1 endpoints** for extractor queries
- **Neo4j knowledge graph** with comparative tradition labeling
- **Ansari-validated extraction pipeline** with zero speculation beyond authenticated sources
- **QA gate:** 100% pass rate on 4-point validation (3% random sample)

**Outcome:** Production-ready system ready for deployment.

---

## Phase 1: Import Fix (Sequential, Blocking)

### Scope
Fix all **136 frontierqu package import failures** in `nomos/tests/`

### Acceptance Criteria
- [ ] All 136 import paths resolved (diagnostics complete)
- [ ] Root causes documented (missing package, circular import, bad path, version conflict)
- [ ] Regression tests written for each fixed import
- [ ] `pytest nomos/tests/ -v` returns 100% pass rate
- [ ] Zero import failures remain

### Implementation Strategy
1. **Diagnosis:** Map all 136 failures to root causes
2. **Fix:** Resolve each root cause (update paths, add missing deps, break circular imports)
3. **TDD:** Write minimal regression tests per import (verify import path works + required symbols available)
4. **Verification:** Run full test suite; confirm no new failures introduced

### Handoff Criteria
- All `nomos/tests/` imports passing
- Git commit: `fix: resolve 136 frontierqu import failures`
- Ready for Phase 2

### Rollback Plan
- If >5 failures remain after fixes: revert commit, escalate for manual review
- If new failures introduced: revert, investigate root cause, retry

---

## Phase 2: Lookup Tables (Sequential, depends on Phase 1)

### Scope
Complete all **20-extractor lookup tables** for full **6,236-verse corpus coverage**

### Extraction Pipeline
```
Input: All 6,236 Quranic verses (from corpus)
  ↓
For each verse:
  - Run through all 20 extractors (Naskh, Balagha, Qiraat, etc.)
  - Each extractor returns JSON with: results, scholarly_tier, source_attribution
  - Validate via Ansari API if tier >= TIER_2_MODERATE
  - Aggregate into lookup tables (one JSON file per extractor)
  ↓
Output: 20 lookup files, each with 6,236 verse entries (zero nulls)
```

### Data Structure (per extractor)
```json
{
  "verse_key": "1:1",
  "verse_text": "الحمد لله...",
  "extraction_results": [...],
  "scholarly_tier": "TIER_X_[CATEGORY]",
  "source_attribution": "[Classical source]",
  "ansari_validated": true,
  "extraction_timestamp": "2026-03-18T12:34:56Z"
}
```

### Acceptance Criteria
- [ ] All 20 extractors have complete lookup tables
- [ ] Each table contains exactly 6,236 verse entries
- [ ] Zero null/empty results per extractor
- [ ] All TIER_2+ extractions Ansari-validated
- [ ] TDD: Integration tests validate 100% coverage per extractor
- [ ] No data loss/corruption from Phase 1 → Phase 2

### Implementation Strategy
1. **Data preparation:** Extract all 6,236 verses into memory
2. **Extraction loop:** Run each verse through all 20 extractors
3. **Validation:** For each TIER_2+ result, call Ansari API; flag failures for manual review
4. **Aggregation:** Write lookup tables (JSON per extractor)
5. **TDD:** Write tests verifying coverage, data integrity, Ansari validation

### Handoff Criteria
- All 20 lookup tables complete and validated
- 100% verse coverage per extractor
- Git commit: `feat: complete 20-extractor lookup tables — 6,236 verses × 20 extractors`
- Ready for Phases 3–4 (parallel)

### Rollback Plan
- If Ansari validation rate <95%: escalate failed extractions for manual review before proceeding
- If data corruption detected: rollback, audit extraction pipeline, retry

---

## Phase 3: API Endpoints (Parallel with Phase 4, depends on Phase 2)

### Scope
Build **FastAPI v1 endpoints** for extractor queries

### Endpoint Specification

**`GET /api/v1/extractors/extract`**
```
Query Parameters:
  - verse: string (Arabic text or verse key "1:1")
  - extractors: string (comma-separated list or "all")

Response (200):
{
  "verse": "الحمد لله...",
  "verse_key": "1:1",
  "results": {
    "naskh": { "results": [...], "tier": "TIER_1_CLASSICAL", "source": "..." },
    "balagha": { "results": [...], "tier": "TIER_2_MODERATE", "source": "..." },
    ...
  },
  "metadata": {
    "total_extractors": 20,
    "extractors_run": 20,
    "api_version": "v1",
    "timestamp": "2026-03-18T12:34:56Z"
  }
}
```

**`GET /api/v1/extractors/list`**
```
Returns: List of all 20 extractors with metadata (tier, source, description)
```

**`GET /api/v1/docs`**
```
Swagger/OpenAPI documentation (auto-generated)
```

### Acceptance Criteria
- [ ] All 3+ endpoints operational and tested
- [ ] `/extract` returns results for all 20 extractors
- [ ] Versioning in URL path (`/v1/`) allows future schema changes without breaking clients
- [ ] 5+ endpoint tests passing (happy path, edge cases, error handling)
- [ ] Swagger docs auto-generated and accurate
- [ ] No breaking changes to existing API contracts

### Implementation Strategy
1. **Endpoint design:** Define request/response schemas (Pydantic models)
2. **Data access:** Load Phase 2 lookup tables into memory or database
3. **Query logic:** Match verse input against lookup data; return results
4. **Versioning:** Use `/v1/` in path; document version upgrade strategy
5. **Testing:** Write integration tests for all endpoints

### Handoff Criteria
- API running on `localhost:8000`
- 5+ endpoint tests passing
- Swagger docs accessible at `/api/v1/docs`
- Git commit: `feat: add FastAPI extractors endpoint (v1)`
- Ready for Phase 5 integration

### Rollback Plan
- If endpoint fails >10% of requests: revert, debug response handling, retry
- If schema change breaks downstream: maintain `/v1/` + create `/v2/` for future changes

---

## Phase 4: Neo4j Integration (Parallel with Phase 3, depends on Phase 2)

### Scope
**Integrate extractors into Neo4j knowledge graph** with comparative tradition support

### Neo4j Schema

**Node Types:**
```
(Verse {
  verse_key: "1:1",
  text: "الحمد لله...",
  surah: 1,
  ayah: 1
})

(Concept {
  name: "Divine Names",
  category: "extractor",
  _tradition: "Islamic",
  _confidence_level: "authenticated"
})

(ExtractorResult {
  extractor_id: "asmaul_husna",
  verse_key: "1:1",
  results: [...],
  scholarly_tier: "TIER_1_CLASSICAL",
  source: "...",
  _version: "1.0",
  _tradition: "Islamic"
})
```

**Relationship Types:**
```
(Verse) -[:EXTRACTED_BY]-> (ExtractorResult)
(ExtractorResult) -[:REVEALS]-> (Concept)
(Concept) -[:DEFINED_IN]-> (Source)
```

### Data Ingestion Pipeline
```
Input: Phase 2 lookup tables (20 extractors × 6,236 verses)
  ↓
For each verse:
  1. Create (Verse) node if not exists
  2. For each extractor result:
     a. Create (ExtractorResult) node with _tradition="Islamic"
     b. Create (Concept) nodes for extracted concepts
     c. Link (Verse) -[:EXTRACTED_BY]-> (ExtractorResult)
     d. Link (ExtractorResult) -[:REVEALS]-> (Concept)
  ↓
Output: Neo4j instance with ~6.2M relationships
```

### Acceptance Criteria
- [ ] Neo4j instance populated with all 6,236 verses
- [ ] All 20 extractors' results loaded as (ExtractorResult) nodes
- [ ] All extracted concepts linked to source verses
- [ ] `_tradition` property set to "Islamic" on all extractor nodes
- [ ] `_confidence_level` populated (authenticated/scholarly_consensus/speculative)
- [ ] 5+ Neo4j query tests passing (e.g., "find verses with Divine Names AND ecological ethics")
- [ ] No duplicate nodes or orphaned relationships
- [ ] Graph traversal performance acceptable (<1s for 10K-node subgraph)

### Sample Queries (for validation)
```cypher
// Query 1: Find all verses with Divine Names
MATCH (v:Verse)-[:EXTRACTED_BY]->(er:ExtractorResult)
WHERE er.extractor_id = "asmaul_husna"
RETURN COUNT(v)
// Expected: >4,000

// Query 2: Find concepts mentioned in Surah 1
MATCH (v:Verse {surah: 1})-[:EXTRACTED_BY]->(er:ExtractorResult)-[:REVEALS]->(c:Concept)
RETURN c.name, COUNT(*) AS frequency
// Expected: Comprehensive concept map for Fatiha

// Query 3: Find verses addressing Believers (addressee classification)
MATCH (v:Verse)-[:EXTRACTED_BY]->(er:ExtractorResult)
WHERE er.extractor_id = "addressee_classifier" AND er.results CONTAINS "Believers"
RETURN COUNT(v)
// Expected: ~1,500
```

### Implementation Strategy
1. **Schema design:** Define node types, relationship types, properties
2. **Data loader:** Read Phase 2 lookup tables; batch-insert into Neo4j
3. **Versioning:** Use `_version` property on nodes to allow schema evolution
4. **Testing:** Write Cypher query tests for common use cases

### Handoff Criteria
- Neo4j instance running (local or docker)
- 6,236 verses loaded with complete extractor results
- 5+ Cypher query tests passing
- Graph integrity verified (no orphaned nodes, property validation)
- Git commit: `feat: integrate extractors into Neo4j knowledge graph (v1)`
- Ready for Phase 5 integration

### Rollback Plan
- If data ingestion rate <1K verses/min: optimize batch size, retry
- If query performance poor (>5s): add indexes on (Verse.verse_key), (ExtractorResult.extractor_id), retry

---

## Phase 5: Science Modules (Sequential after Phases 3–4)

### Scope
**Populate 60+ stub science modules** with actual extraction logic grounded in **Islamic sources only**

### Science Module Categories

1. **Embryology** — 5-stage development (Nutfah, Alaqa, Mudgha, Izam, Lahm) per Ibn Sina & 23:14
2. **Botany** — Plant taxonomy & medicinal properties per al-Dinawari & al-Baytar
3. **Medicine** — Humoral theory & treatments per Ibn Sina's Qanun
4. **Astronomy** — Celestial bodies & Islamic cosmology (pre-Copernican)
5. **Ecology** — Khalifah, Mizan, Israf principles per Ibn al-Qayyim

### Mandatory Data Structure (per module)
```json
{
  "module_id": "embryology",
  "verse_key": "23:14",
  "extraction": {
    "stage": "mudgha",
    "islamic_definition": "A chewed lump of flesh, formed from the alaqa stage",
    "quranic_reference": "23:14",
    "classical_source_references": [
      "Ibn Sina Kitab al-Qanun, Book 1, Section 3",
      "Tafsir Ibn Kathir 23:14",
      "al-Razi Mafatih al-Ghayb 23:14"
    ]
  },
  "no_modern_mapping": true,
  "islamic_source_reference": "Ibn Sina Qanun + Tafsir Ibn Kathir 23:14",
  "validated_by_ansari": true,
  "caveat": "Classical Islamic understanding. Modern embryology uses different terminology.",
  "tier": "TIER_1_CLASSICAL",
  "source_attribution": "[Classical source citations]"
}
```

### Extraction Logic Requirements
- [ ] Each module extract() method returns mandatory `islamic_source_reference` field
- [ ] No modern science terminology mapped to Islamic terms (e.g., don't say "nutfah = zygote")
- [ ] All sources traceable to classical Islamic scholars (Ibn Sina, al-Dinawari, al-Razi, Ibn al-Qayyim, etc.)
- [ ] Ansari validation mandatory before extraction results accepted
- [ ] Caveats/disclaimers included if tier >= TIER_2_MODERATE

### Integration with Phases 3–4
1. **API integration:** Each science module accessible via `/api/v1/extractors/extract?verse=...`
2. **Neo4j integration:** Science module results linked as (ExtractorResult) nodes with `_tradition="Islamic"`

### Acceptance Criteria
- [ ] All 60+ science modules populated with working extraction logic
- [ ] Each module has mandatory `islamic_source_reference` field
- [ ] All TIER_1+ modules Ansari-validated
- [ ] 100% of extractions avoid modern science mapping
- [ ] TDD: Unit tests for each module validating extraction format & source attribution
- [ ] Integration tests proving modules work with API + Neo4j
- [ ] Zero extraction results without traceable Islamic source

### Implementation Strategy
1. **Module implementation:** Write extraction logic for each of 60+ modules
2. **Source validation:** For each module, verify Islamic sources via Ansari API
3. **Integration:** Load module results into Phase 3 API + Phase 4 Neo4j
4. **Testing:** TDD per module; integration tests after all modules ready

### Handoff Criteria
- All 60+ science modules coded + tested
- 100% of extractions Ansari-validated
- Phase 3 API updated to serve science module results
- Phase 4 Neo4j graph includes science module (ExtractorResult) nodes
- Git commit: `feat: populate 60+ science modules with extraction logic (Islamic sources only)`
- Ready for Phase 5.5 QA gate

### Rollback Plan
- If >5% of extractions lack valid Islamic source reference: escalate to manual review before proceeding to QA gate
- If Ansari validation rate <95%: fix flagged extractions, re-validate, retry

---

## Phase 5.5: QA Validation Gate (Sequential after Phase 5)

### Scope
**4-point validation on random sample** of extractions to ensure production readiness

### QA Sample Strategy
- **Population:** All extractions from Phases 2–5 (20 extractors + 60 science modules × 6,236 verses)
- **Sample size:** 3% random sampling (≈4,000 extractions)
- **Sampling method:** Stratified random (ensure coverage across all 20 extractors + 60 modules)

### 4-Point Validation Checklist

**Point 1: Source Exists** ✓
- [ ] Extraction references valid Islamic scholar + classical work
- [ ] Scholar/work combination historically accurate
- [ ] No modern sources mistaken for classical

**Point 2: Extraction Executable** ✓
- [ ] Result queryable via Phase 3 API (`GET /api/v1/extractors/extract`)
- [ ] Result accessible via Phase 4 Neo4j (Cypher query returns node)
- [ ] JSON structure valid (parses without errors)

**Point 3: Tradition Labeled Correctly** ✓
- [ ] `_tradition: "Islamic"` property present on all nodes (Phase 4)
- [ ] No extraction labeled `_tradition: "Christian"` or other tradition
- [ ] Comparative tradition relationships documented if relevant

**Point 4: No Modern Science Mapping** ✓
- [ ] Extraction avoids modern terminology (e.g., "zygote", "embryo", "species")
- [ ] Extraction stays within classical Islamic framework
- [ ] If caveat present, caveat explicitly states "Classical Islamic understanding differs from modern science"

### Acceptance Criteria
- [ ] All 4,000 sample extractions pass ALL 4 validation points
- [ ] 100% pass rate required (zero failures)
- [ ] Failed samples documented with failure reason + recommended fix
- [ ] No extraction advances to production without passing all 4 points

### Implementation Strategy
1. **Sampling:** Randomly select 4,000 extractions (stratified by extractor/module)
2. **Validation:** For each sample, verify all 4 points via automated + manual checks
3. **Escalation:** Any failed sample → manual review → fix → re-validate
4. **Reporting:** Generate QA report with pass rates per extractor/module

### Handoff Criteria
- QA report generated (4,000 samples, 100% pass rate)
- All failed extractions resolved + re-validated
- Git commit: `test: full pipeline QA validation (100% pass rate)`
- System ready for production deployment

### Rollback Plan
- If pass rate <99%: identify root cause (extraction logic issue? source validation gap?) + fix in Phase 2 or 5, re-run QA gate
- If escalated failures >100: pause deployment, convene review team, decide rollback vs. fix timeline

---

## Git Workflow & Commits

### Phase 1
```bash
git commit -m "fix: resolve 136 frontierqu import failures

- Diagnosed root causes (missing packages, circular imports, path mismatches)
- Fixed all import paths in nomos/tests/
- Added regression tests per import
- All nomos/tests/ imports now passing"
```

### Phase 2
```bash
git commit -m "feat: complete 20-extractor lookup tables — 6,236 verses × 20 extractors

- Extracted all 6,236 Quranic verses through all 20 extractors
- Populated lookup tables (JSON per extractor)
- Ansari validated all TIER_2+ extractions
- Zero null/empty results; 100% coverage verified"
```

### Phase 3
```bash
git commit -m "feat: add FastAPI extractors endpoint (v1)

- Implemented GET /api/v1/extractors/extract endpoint
- Returns all 20 extractors' results + metadata
- Swagger docs auto-generated
- 5+ endpoint tests passing"
```

### Phase 4
```bash
git commit -m "feat: integrate extractors into Neo4j knowledge graph (v1)

- Created node types (Verse, ExtractorResult, Concept)
- Loaded 6,236 verses + 20 extractors' results
- Added _tradition, _confidence_level, _version properties
- 5+ Cypher query tests passing; graph integrity verified"
```

### Phase 5
```bash
git commit -m "feat: populate 60+ science modules with extraction logic (Islamic sources only)

- Implemented extraction logic for Embryology, Botany, Medicine, Astronomy, Ecology
- All extractions grounded in classical Islamic sources
- Mandatory islamic_source_reference field per extraction
- 100% Ansari validated; zero modern science mapping"
```

### Phase 5.5
```bash
git commit -m "test: full pipeline QA validation (100% pass rate)

- 4-point validation on 4,000 random extractions
- 100% of samples passed (source existence, executability, tradition labeling, no modern mapping)
- QA report generated
- System ready for production deployment"
```

---

## Rollback & Recovery Strategy

| Scenario | Action |
|----------|--------|
| Phase 1: >5 import failures remain | Revert commit; escalate for manual diagnostic |
| Phase 2: Ansari validation <95% | Escalate failed extractions; fix sources; re-validate before Phase 3 |
| Phase 3: API endpoint failures >10% | Revert; debug response handling; retry |
| Phase 4: Neo4j query performance >5s | Add indexes; optimize batch ingestion; retry |
| Phase 5: Extractions without Islamic source >5% | Escalate to manual review; fix extraction logic; re-validate |
| Phase 5.5: QA pass rate <99% | Identify root cause in Phases 2 or 5; fix; re-run QA |

---

## Success Criteria (Final)

✅ **Phase 1:** All 136 import failures resolved; `pytest nomos/tests/ -v` returns 100% pass
✅ **Phase 2:** 20 lookup tables complete; 6,236 verses per extractor; 95%+ Ansari validation
✅ **Phase 3:** API endpoints operational; 5+ tests passing; Swagger docs auto-generated
✅ **Phase 4:** Neo4j graph populated; 5+ Cypher queries passing; performance verified
✅ **Phase 5:** 60+ science modules populated; all Ansari-validated; zero modern science mapping
✅ **Phase 5.5:** QA gate passed (4,000 samples, 100% pass rate on 4 validation points)

**Final outcome:** Production-ready Quranic corpus system with complete Islamic scholarly validation, versioned APIs, and knowledge graph integration.

---

## Timeline Estimate

- **Phase 1:** 2 days (diagnostic + fixes + regression tests)
- **Phase 2:** 3 days (extraction + validation + lookup population)
- **Phases 3–4 (parallel):** 5 days each (concurrent execution)
- **Phase 5:** 3 days (module implementation + Ansari validation)
- **Phase 5.5:** 2 days (QA sampling + validation + reporting)

**Total:** ~14 days (Phases 1–2 sequential, 3–4 parallel, 5–5.5 sequential)

---

## Appendix: Islamic Source Registry

**Embryology:**
- Ibn Sina, *Kitab al-Qanun fi al-Tibb* (Canon of Medicine), Book 1, Section 3
- Ibn Kathir, *Tafsir al-Qur'an al-Azim*, 23:14
- Al-Razi, *Mafatih al-Ghayb*, 23:14

**Botany:**
- Al-Dinawari, *Kitab al-Nabat* (Book of Plants)
- Ibn al-Baytar, *Al-Jami li-Mufradat al-Adwiya* (Comprehensive Materia Medica)

**Medicine:**
- Ibn Sina, *Kitab al-Qanun fi al-Tibb* (Canon of Medicine)
- Al-Zahrawi, *Al-Tasrif* (Comprehensive Medical Handbook)

**Astronomy:**
- Al-Biruni, *Al-Qanun al-Mas'udi* (Mas'udi Canon)
- Ibn Sina, *Kitab al-Shifa* (Book of Healing)

**Ecology:**
- Ibn al-Qayyim, *Madarij al-Salikin* (Ranks of the Seekers)
- Al-Ghazali, *Ihya 'Ulum al-Din* (Revival of Religious Sciences)

---

**Approval Status:** Ready for execution
**Next Step:** Invoke writing-plans skill to create detailed implementation tasks

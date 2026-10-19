# QuranFrontier: Fix → Extract → Wire Design Spec
**Date:** 2026-03-17
**Approach:** D — Fix All → Extract Science → Wire to Nomos
**Status:** Approved by user
**Baseline:** 543 tests passing (confirmed by pytest run 2026-03-17)

---

## Overview

Transform QuranFrontier from a collection of partially-implemented modules into a unified autonomous reasoning engine. Sequence is strict: fix all broken/stub code first, then extract all science to `science/`, then wire everything into `nomos` as the autonomous entry point.

**No deletions.** Every existing file stays. Broken code gets implemented. Stubs get real logic. Science gets organized. Nomos becomes autonomous.

---

## Phase 1: Fix All Stubs and Broken Code

### 1.1 Failing Test

| File | Root Cause | Fix |
|---|---|---|
| `hadith/tests/test_integration.py::test_model_loading` | `complete_all_15_enhancements.py` has module-level `import pandas as pd` and `import networkx as nx` (lines 26-27). When `load_advanced_models()` imports from this module, Python hits those top-level imports and raises `ModuleNotFoundError`. The `try/except` in `load_advanced_models()` catches it, sets `models['advanced_available'] = False`, never sets `models['embedding']`, and the test assertion fails. | Two-part fix: (1) In `complete_all_15_enhancements.py`, wrap the module-level `import pandas` and `import networkx` in `try/except ImportError` blocks. (2) In `unified_integration.py`, provide a numpy-only `_FallbackEmbeddingModel` that always gets assigned to `self.models['embedding']` regardless of whether pandas is available. |

### 1.2 Stub Implementations

| File | Problem | Fix |
|---|---|---|
| `quran/quran-core/src/analysis/metaphor_extraction.py` | 6 `pass` methods | Keyword + pattern-based Arabic metaphor detector using root patterns and figurative language markers |
| `quran/algorithms/morphological_analyzer.py` | Core analysis methods are `pass` | Root extraction, trilateral pattern matching, POS tagging using rule-based Arabic morphology |
| `quran/algorithms/jurisprudential_analyzer.py` | Main analyzer is `pass` | Rule-based fiqh category classifier (ibadah, muamalat, hudud, etc.) |
| `quran/quran-core/src/q_sdk/mirah_core.py` | `get_madhab_ruling()` raises `NotImplementedError` | Madhab lookup table: Hanafi, Maliki, Shafi'i, Hanbali rulings per topic |
| `nomos/applications/` (16 skeleton files, 13-17 lines) | Each has only 1 trivial method | Each gets minimum 3 working methods with real logic beyond `nn.Linear` pass-through. See section 1.3. |
| `quran/corpus_extraction/research/science/ops/artifacts/output/neo4j_ingester.py` | 6 bare `pass` in except blocks | Log warnings via `logging.warning()` instead of silently swallowing errors |

**Note:** `quran/quran-core/src/api/graph/neo4j_service.py` is already fully implemented with Cypher queries and graceful fallback — no changes needed.

### 1.3 Nomos Applications — Non-Skeleton Files (Keep in Place)

These three files in `nomos/applications/` are already substantial and should NOT be extracted or rewritten:

| File | Lines | Status |
|---|---|---|
| `complianceos/multi_tradition.py` | 195 | Keep — already implemented, wire to nomos in Phase 3 |
| `consciousness_metrics/api.py` | 119 | Keep — already implemented, wire to nomos in Phase 3 |
| `text_profiler/api.py` | 103 | Keep — already implemented, wire to nomos in Phase 3 |

### 1.4 Skeleton Files to Expand (16 files)

| File | Domain |
|---|---|
| `business/strategy.py`, `business/market_research.py` | Business optimization |
| `legal/case_predictor.py`, `legal/contract_analyzer.py` | Legal analysis |
| `healthcare/diagnosis.py`, `healthcare/drug_discovery.py` | Healthcare |
| `finance/risk.py`, `finance/trading.py` | Finance |
| `education/grading.py`, `education/tutor.py` | Education |
| `government/crisis_response.py`, `government/policy_simulator.py` | Governance |
| `creative/music_composer.py`, `creative/art_generator.py` | Creative |
| `scientific/hypothesis.py`, `scientific/experiment.py` | Scientific |

---

## Phase 2: Extract All Science to `science/`

No files are deleted. Source files remain importable from their original locations. New canonical location is in `science/`. Each destination gets `__init__.py`, tier disclaimer, registration, and 5+ tests.

### 2.1 What Moves (22 modules)

| Source | Destination | Tier |
|---|---|---|
| `nomos/applications/business/strategy.py` + `market_research.py` | `science/business_strategy/` | Tier 2 |
| `nomos/applications/legal/case_predictor.py` + `contract_analyzer.py` | `science/legal_analysis/` | Tier 2 |
| `nomos/applications/healthcare/diagnosis.py` + `drug_discovery.py` | `science/healthcare_models/` | Tier 1 |
| `nomos/applications/finance/risk.py` + `trading.py` | `science/finance_models/` | Tier 1/2 |
| `nomos/applications/education/grading.py` + `tutor.py` | `science/education_models/` | Tier 1 |
| `nomos/applications/government/crisis_response.py` + `policy_simulator.py` | `science/governance_models/` | Tier 2 |
| `nomos/applications/creative/music_composer.py` + `art_generator.py` | `science/creative_models/` | Tier 2 |
| `nomos/applications/scientific/hypothesis.py` + `experiment.py` | `science/scientific_experiment/` | Tier 1 |
| `nomos/consciousness/main.py` | `science/consciousness_engine/` | Tier 3 |
| `quran/algorithms/morphological_analyzer.py` | `science/arabic_morphology/` | Tier 1 |
| `quran/algorithms/jurisprudential_analyzer.py` | `science/jurisprudential_analysis/` | Tier 1 |
| `quran/quran-core/src/analysis/metaphor_extraction.py` | `science/metaphor_extraction/` | Tier 2 |
| `quran/quran-core/models/balaghah_bottleneck.py` | `science/balaghah_rhetoric/` | Tier 2 |
| `quran/quran-core/models/nahw_constraint.py` | `science/nahw_grammar/` | Tier 2 |

### 2.2 Per-Module Requirements

Every new science module must have:
- `science/<module>/__init__.py` — exports main class
- `science/<module>/<module>.py` — implementation with tier disclaimer
- `science/<module>/tests/test_<module>.py` — minimum 5 passing tests
- Entry in `integrity/module_registry.py` (write-time registry)

### 2.3 Existing Science Modules — Add Individual Tests

There are approximately **137 domain-specific module directories** in `science/` (158 total dirs minus ~21 meta-directories such as `biology/`, `chemistry/`, `physics/`, `commercial_integrations/`, `sector_integrations/`, `mathematical_unifications/`, etc.). Each gets `tests/test_<module>.py` with minimum 5 tests covering:

**Registration requirement:** Before adding tests, any science module not yet in `integrity/module_registry.py` must be registered first. Currently ~59 are registered; the remaining ~78 on-disk modules must be back-filled into the registry during Phase 2 so `ModuleIndex` (Phase 3) can discover them at runtime.

**Known broken files:** `science/test_tawakkul_portfolio.py` (fails with `ModuleNotFoundError: pandas`) and `science/test_rizq_routing.py` (collects 0 tests) are currently excluded from the 543 baseline by pytest path config. Fix both during Phase 2 — move them into their respective module `tests/` directories and fix the pandas dependency.

1. Module instantiation (no errors on import and init)
2. Primary method returns correct type
3. Output has required keys/structure
4. Edge case (empty or minimal input handled gracefully)
5. Numerical output in valid range where applicable

---

## Phase 3: Wire Everything to Nomos

### 3.1 New Nomos Components

**`nomos/core/model_router.py` — QueryRouter**
- Classifies incoming query by type: theological, scientific, jurisprudential, historical, ethical
- Dispatches to correct module set
- Returns merged, ranked results

**`nomos/core/pipeline_scheduler.py` — PipelineScheduler**
- Runs background pipelines: verse extraction → claim extraction → uncertainty scoring → discourse analysis → KG update
- Configurable interval (default: on-demand + optional threaded loop)
- Thread-safe status reporting

**`nomos/core/autonomous_engine.py` — AutonomousEngine**
- Single entry point for all queries
- Orchestrates: router → modules → uncertainty layer → discourse layer → KG
- Returns synthesized answer with confidence, sources, and supporting evidence

**`nomos/registry/module_index.py` — ModuleIndex** *(new file, alongside existing `registry.py`)*
- `registry.py` already exists: handles model weight versioning (unrelated)
- `module_index.py` is a new runtime discovery index: all science modules self-register on import
- `ModuleIndex` reads from `integrity/module_registry.py` on startup as its source of truth
- Supports domain-based and tier-based filtering

### 3.2 Registry Relationship

| Registry | Location | Purpose | Authority |
|---|---|---|---|
| `integrity/module_registry.py` | `integrity/` | Write-time: defines what modules exist, their tier/status/metadata | Source of truth |
| `nomos/registry/module_index.py` | `nomos/registry/` | Runtime: loads from `module_registry.py`, enables fast lookup by domain/tier | Derived index |
| `nomos/registry/registry.py` | `nomos/registry/` | Model weight versioning — unrelated, do not modify | Separate concern |

### 3.3 Traditions Wiring

Two separate `traditions` directories exist:

| Directory | Contents | Router Branch |
|---|---|---|
| `/traditions/` | 262 files: analysis, comparative, eastern, hermeneutics, indigenous, texts, western | Full multi-tradition corpus — wired via `TraditionsAdapter` |
| `/nomos/traditions/` | 4 ethics adapters (utilitarian, etc.) | Ethical reasoning sub-branch |

The `QueryRouter` will have a `TraditionsAdapter` class that wraps both, routing ethical queries to `nomos/traditions/` and comparative/textual queries to `traditions/`.

### 3.4 Wiring Diagram

```
[Query] → AutonomousEngine
              ├── QueryRouter
              │     ├── quran/     corpus, tafsir, verse search, knowledge graph
              │     ├── hadith/    isnad, integrity, authentication
              │     ├── science/   177 modules via ModuleIndex
              │     │               (reads from integrity/module_registry.py)
              │     └── traditions/ TraditionsAdapter
              │           ├── /traditions/     (262 files, multi-tradition corpus)
              │           └── /nomos/traditions/ (ethics adapters)
              ├── UncertaintyLayer   (confidence scoring, calibration)
              ├── DiscourseLayer     (claim extraction, argument mapping)
              └── KnowledgeGraph     (store + retrieve relationships)
                        ↓
              [REST API + GraphQL] → external consumers
```

### 3.5 Autonomous Pipelines

```
engine.start():
  Background Thread: PipelineScheduler — continuous KG updates
  Optional Thread:   REST API server (if FastAPI available)
  Main Thread:       Ready to answer queries synchronously
```

---

## Testing Requirements

| Phase | Target |
|---|---|
| Phase 1: all 543 existing tests stay green | 543 passing |
| Phase 1: 1 fixed hadith test | +1 |
| Phase 2: 14 new science modules (22 source files → 14 dirs) | +70 |
| Phase 2: existing ~137 science modules get tests | +685 |
| Phase 3: nomos core (engine, router, scheduler, index, adapter) | +25 |
| **Grand total** | **~1,324 tests** |

---

## Constraints

- **No deletions** — all existing files stay
- **No breaking changes** — existing imports continue to work
- **Sequence is strict** — Phase 1 complete before Phase 2, Phase 2 complete before Phase 3
- **543 baseline must stay green** throughout all phases (confirmed 2026-03-17)
- All science modules keep tier disclaimers
- `nomos/registry/registry.py` (model weight versioning) must not be modified
- `integrity/module_registry.py` is the single source of truth for module metadata

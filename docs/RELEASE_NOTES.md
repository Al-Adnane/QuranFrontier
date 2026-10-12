# Release Notes — QuranFrontier 1.0.0-alpha

**Version:** 1.0.0-alpha
**Date:** 2026-03-17
**Branch:** main

---

## What's Included

### Layer Implementations

| Layer | Tasks | Modules |
|-------|-------|---------|
| Verse Extraction (Phase 3) | 1-13 | `VerseExtractor`, `verse_key_to_index`, `index_to_verse_key` — bidirectional O(1) mapping across all 6,236 Quranic verses |
| Uncertainty Layer | 14-18 | `ConfidenceCalculator`, `CalibrationEngine`, `UncertaintyPropagator`, `EvidenceTracker`, `UncertaintyExporter` |
| Discourse Layer | 19-23 | `ClaimExtractor`, `DiscourseAnalyzer`, `TafsirIntegration`, `ArgumentMapper`, `DiscourseExporter` |
| Integration Layer | 24-25 | `LayerIntegrator` (7-layer unified model), `KnowledgeGraphBuilder` (adjacency-list KG with RDF export) |
| API Layer | 26-27 | FastAPI REST API + GraphQL API (Ariadne), plain-Python stub for testing |
| Integrity Layer | 28-30 | `ModuleRegistry` (58 science modules), `ComplianceScanner`, `ConsensusLevel` schema, `PolicyGate`, integrity decorators |
| Integration Tests | 31-37 | 14 new integration tests covering all layers end-to-end |

### Science Modules

58 science modules registered across three tiers:

- **Tier 1** (real mathematics, novel Islamic connection): 20 modules including
  `information_geometry_iman`, `qadar_causal_inference`,
  `algebraic_topology_salah`, `bayesian_fiqh_network`.
- **Tier 2** (established mathematical frameworks): includes
  `geometric_langlands_fiqh`, `spectral_graph_quran`, and others.
- **Tier 3** (exploratory / speculative): requires additional scholarly review.

---

## Test Coverage Summary

| Test File | Tests |
|-----------|-------|
| `test_phase3.py` | Phase 3 verse extraction |
| `test_uncertainty_layer.py` | Uncertainty layer (Tasks 14-18) |
| `test_discourse_layer.py` | Discourse layer (Tasks 19-23) |
| `test_knowledge_graph.py` | Knowledge graph (Tasks 24-25) |
| `test_phase1c_integration.py` | Phase 1C integration |
| `test_integration_complete.py` | End-to-end integration (Tasks 31-37) — **new** |

**Total: 534 tests collected, all passing.**

---

## Known Limitations

1. **Ansari approval required.** All 58 science modules are currently marked
   `ansari_approved: False`. No module may be used in production or public-facing
   contexts without explicit theological review and approval. The `PolicyGate`
   enforces this at the API layer.

2. **Corpus reader stub.** `VerseExtractor` operates in stub mode by default
   (returns synthetic placeholder records). A real corpus reader backed by
   `normalized_quran.json` or a database must be injected for full verse text.

3. **KG not pre-populated.** `kg_export.json` is empty at release time. Nodes
   and edges must be built by running `LayerIntegrator.integrate_all_layers()`.

4. **FastAPI optional.** The REST API requires `fastapi` and `uvicorn`. The
   `QuranFrontierAPIStub` class provides equivalent read-only access without
   those dependencies.

5. **Science modules are research-only.** No Tier 2 or Tier 3 module has been
   peer-reviewed. Tier 1 modules carry `status: "research_only"`. Results
   produced by these modules should not be cited without independent verification.

6. **Hadith OCR pipeline incomplete.** OCR output in
   `hadith/data/books/alalbany_library/` is partially processed. Downstream
   hadith-layer modules are placeholders pending full OCR validation.

---

## How to Contribute

1. **Fork and branch.** Create a feature branch from `main`.
2. **Follow the module pattern.** New science modules must be registered in
   `infra/integrity/module_registry.py` with accurate tier, status, and
   `ansari_review_required: True`.
3. **Write tests.** All new code requires passing tests under `tests/`.
   Run `python3 -m pytest tests/ -q` before opening a pull request.
4. **Request theological review.** Any module touching Quranic
   interpretation, consensus claims, or fatwa-related content must pass
   `ComplianceScanner` checks and be submitted for Ansari review before
   the `ansari_approved` flag is set to `True`.
5. **Cite sources.** Claims in the discourse layer must include
   `classical_sources` and an accurate `consensus_level` drawn from the
   `ConsensusLevel` enum. Do not assert `ijma_unanimous` without at least
   10 classical sources and zero competing positions on record.

---

## Upgrade Path

This is an alpha release. Breaking changes to the public API surface should be
expected before 1.0.0 stable. In particular:

- `KnowledgeGraphBuilder.add_node` signature may gain a `metadata` keyword.
- The REST API `/claims/extract` endpoint is not yet implemented (returns 501).
- GraphQL resolvers are stubs returning empty lists pending KG population.

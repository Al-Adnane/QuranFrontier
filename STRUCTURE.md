# Repository structure

## Top-level layout (2026-10-12, cleaned)

13 live directories. `products/` collapsed from 121 → 9 (5 core engines +
4 live apps; 107 generated scaffolds archived, regenerable via
`products/generator.py`). `_archive/` is tarballs only. Caches purged.

```
QuranFrontier/
├── cqrf/              CQRF: corpus formalization, tools, lean, v4
├── nomos/             reasoning / consciousness architecture
├── products/          5 core engines + 4 live subpackages
│     claim_provenance/ reasoning_audit/ interpretation_scanner/
│     arabic_nlp/ analogy_engine/ claims_lab/ dashboard/ frontier/ papers/
│     + catalog.py (99-product spec) + generator.py (regenerate all 99)
├── quran/             verse text, indexes, linguistics, graph, embeddings
├── hadith/            15,152 hadith + derived NLP output
├── corpus/            primary texts, ~20 traditions (1.5 GB)
├── research/          ALL math / science / algorithmic work lives here
│   └── math_framework/  quran/ corpus/ hadith/ (guardrail test suites)
│   └── algorithms/      ALGORITHMS*.py, MASTER_ALGORITHMS_*.py
│   └── science/         QSM registry: tier1/ tier2/ tier3/ unclassified/
│         + domain hubs + frontier_neuro_symbolic/ (CANONICAL reasoning)
│         + unified_model/ mathsuite/ math_ledger/ math_content/
│         + benchmark/ uccl/ quranic_studies/ artifacts/{output,reports}/
│   └── bulma_engine/   strategic / defensibility engine
├── islamic/           jurisprudence + tradition logic
│     qf_core/  quran_core/ (reasoning/ → symlink to
│       research/science/frontier_neuro_symbolic)  traditions/
│       corpus_conversation/
├── infra/             data plumbing and integrity
│     database/  embeddings/  etl/  integrity/  verification/
│     consolidated_data/  deploy/ (docker, k8s, huggingface)
├── deliverable/       runnable apps + hardware concepts
│     apps/demo/ apps/explorer/ apps/faraid-engine/
│     physical_products/
├── docs/              52 files (top-level reports + guides)
│     reports/ (7 generated status reports)
├── _archive/          cold storage (tarballs ONLY, gitignored)
```

`_archive/` holds 11 tarballs (see `_archive/README.md` for restore):
`_archive_2026-10-12.tar.gz` (38 MB), `products_generated_2026-10-12.tar.gz`
(107 generated product scaffolds), plus `docs_data_orphaned`, `empty_shells`,
`phantom_cross_domain`, `placeholder_stubs`, `recovered`, `stale_docs`,
`vacuous_tests`, `output_obsolete`, `hadith_hadith_nested`.

Root files are project scaffolding only: `README.md`, `STRUCTURE.md`,
`CONTRIBUTING.md`, `LICENSE`, `pyproject.toml`, `requirements.txt`,
`conftest.py`, `quranfrontier.sh`, `.mcp.json`, and the Lean project files
(`lakefile.lean`, `lake-manifest.json`, `lean-toolchain`).

Imports carry the group prefix (`import research.science`,
`from islamic.qf_core import ...`).
The `cqrf`, `nomos`, `products`, `quran`, `hadith` and `corpus` packages stay
at the root because they are referenced from hundreds of path strings.

## Ownership map (who owns what — no overlaps)

| Domain | Canonical owner | Others must NOT duplicate |
|---|---|---|
| Verse text, indexes, linguistics, graph | `quran/` | `research/math_framework/quran/` holds only math primitives + guardrail tests over it |
| Math primitives + guardrail suites | `research/math_framework/{quran,corpus,hadith}/` | never verse text or corpus data |
| Neuro-symbolic reasoning modules | `research/science/frontier_neuro_symbolic/` (CANONICAL) | `islamic/quran_core/reasoning/` is a symlink to it — no second copy |
| Jurisprudence / tradition logic | `islamic/{qf_core,quran_core,traditions,corpus_conversation}/` | reasoning impl lives in research, islamic only consumes |
| Data plumbing (DB, ETL, embeddings, integrity) | `infra/` | `quran/embeddings/`, `quran/corpus_extraction/` are legacy callers, not owners |
| Generated artifacts (PDFs, ledgers, reports) | `research/science/artifacts/{output,reports}/` | `docs/reports/` holds 7 hand-written status notes only |
| Runnables (demo, explorer, faraid-engine) | `deliverable/apps/` | `products/` holds engines, not apps |
| Hardware concepts | `deliverable/physical_products/` | — |
| Engines (claim, audit, scan, nlp, analogy) | `products/{claim_provenance,reasoning_audit,interpretation_scanner,arabic_nlp,analogy_engine}/` | 99 generated variants live in `catalog.py` + `generator.py`, not as dirs |

## What each top-level entry is

What each top-level entry is, and whether it is real value or quarantined noise.
`_archive/` is now two tarballs — see `_archive/README.md` for how to restore.

## Real value (kept in place)

| Path | Kind | Notes |
|---|---|---|
| `corpus/` | data (4.1 GB) | Primary texts across ~20 traditions. The rarest asset here. |
| `islamic/traditions/` | code + data | Per-tradition principles, 23 formal-logic networks, `traditions_registry.py`. |
| `quran/` | code + data | Verse text, root/word indexes, linguistics, graph, knowledge-graph, embeddings. |
| `hadith/` | data (88 MB) | 15,152 hadith (Bukhari, Muslim) + derived NLP output. |
| `infra/consolidated_data/` | data | Consolidated verse / tafsir / hadith JSON. |
| `islamic/qf_core/` | code (1.5k LOC) | `fiqh/` (faraid, zakat, kaffara, gharar, rahn), `practice/` (qibla, adhan, fasting, tajweed), `verify/` (qiraat BFT, Quran↔Hadith linker). |
| `deliverable/apps/faraid-engine/` | TypeScript/Next.js | Inheritance calculator; broader case coverage than the Python engine. |
| `infra/database/` | code + data | `quran_frontier.db` and connectors. |
| `deliverable/apps/explorer/` | code | Root/word/verse exploration engine over the DB. |
| `products/` | code | The 5 core engines + 12 hand-written apps (see below). |
| `nomos/` | code (~30k LOC) | `reasoning/`, `consciousness/`, `core/`, `research/` are real; empty shells were removed. |
| `research/bulma_engine/` | code | Strategic / defensibility engine. |
| `tools/entrypoints/` | code | Servers, CLIs and entry points (`quranfrontier_agent.py`, `api_server.py`, `quran_mcp_server.py`, `inference_server.py`, `mythos_engine.py`, `faraid_api.py`, `quran_hadith_api.py`, `bulma_auditor_*`, `run_all_tests.py`, `quranfrontier.sh`). |
| `research/science/benchmark/` | code + data | IslamicMMLU synthesis + QFBench + eval harness. |
| `infra/embeddings/`, `infra/etl/`, `infra/integrity/`, `infra/verification/`, `research/science/uccl/` | code | Embedding, pipeline, integrity, verification, and the UCCL neuro-symbolic model. |
| `deliverable/physical_products/` | design | Hardware/product concepts (dhikr ring, e-ink mushaf, …). |
| `docs/` | docs | The repo's top-level `.md` reports only (`MATHEMATICAL_FRAMEWORK.md`, `AUDIT_REPORT.md`, `IDEA_SCAN.md`, `MATH_FRAMEWORK_CORPUS.md`, `scan_novel_frameworks.md`). |
| `tools/artifacts/reports/` | generated | Generated deliverables: math ledgers (`Math_Ledger.*`, `Math_Content_Map.json`, `Semantic_Ledger.json`, `Exhaustive_Inventory.json`) and every rendered `.md`/`.pdf`/`.html`/`.tex`. Regenerate with `research/science/math_ledger/`, `research/science/math_content/`, `research/science/unified_model/`. |
| `tools/scripts/` | code | One-off generators with no importers: `make_*`, `generate_*`, `verify_qsm_completion.sh`, plus `pipeline/` (the 23 corpus/QA/validation pipeline scripts formerly misfiled under `docs/`). |
| `tests/` | code | Top-level integration tests. |
| `infra/deploy/huggingface_space/`, `deliverable/apps/demo/`, `infra/deploy/kubernetes/` | deploy | Packaging / deployment support. |

### Root files (11) — every one has a hard requirement

| File | Why it is at the root |
|---|---|
| `README.md`, `STRUCTURE.md`, `CONTRIBUTING.md`, `LICENSE` | rendered only from the repo root |
| `pyproject.toml`, `conftest.py` | pytest loads both from the root (`conftest.py` also injects `sys.path` and the `frontierqu` alias) |
| `lakefile.lean`, `lake-manifest.json`, `lean-toolchain` | Lean/Lake require these at the project root (`srcDir` points at `research/science/mathsuite/lean`) |
| `quranfrontier.sh` | the documented launcher, run as `./quranfrontier.sh serve` |
| `requirements.txt` | conventional location (11 of its 14 entries are imported by live code; `weaviate`/`pdfplumber`/`ply` are unused) |

Nothing else lives at the root. `docker-compose.yml` and `monitoring_config.yaml`
were moved to `infra/deploy/` — the compose file references four Dockerfiles and three
mounted directories that do not exist in the repo, so it cannot build as written.

## Known data-generation gaps (not organization issues)

Running the pipelines in `infra/etl/` fixed the corpus itself:

- `corpus/merged_corpus.json` was a **9-verse placeholder**; `infra/etl/etl_pipeline.py`
  now regenerates it from `corpus/verses_raw.json` into the real **6,236-verse,
  114-chapter** corpus (44 MB). Fixing it required repairing two bugs first:
  a `KeyError: 'occasion'` (the ETL read an asbab schema that does not exist —
  the data keys are `has_specific_sabab`/`period`/`theme`) and wrong
  `parents[]` depth indices.
- `corpus/normalized_quran_searchable.json` was likewise a 9-verse stub;
  `infra/etl/update_normalized_data.py` regenerates it (5.9 MB, 6,236 verses).

Still absent (content gaps, not misplacement): tafsir entries and hadith
records are not populated in the merged corpus, so tests asserting their
presence (`test_merged_corpus_has_tafsirs`, `..._hadiths`) legitimately fail.

# Repository structure

## Pillar layout (2026-10-12, 11/10)

5 real top-level pillars. All legacy flat names are symlinks.

```
QuranFrontier/
├── data/                     # 328 py / 27 md / 110 json / 1822 MB — source corpora
│   ├── corpus/               # cross-tradition corpora (1.5 GB)
│   ├── quran/                # verse text, indexes, linguistics, graph
│   └── _archive/             # tarballs-only quarantine
├── core/                     # 681 py / 31 md / 185 json / 118 MB — production logic
│   ├── islamic/              # jurisprudence / qf_core / traditions / corpus_conversation
│   ├── nomos/                # nomos reasoning engine
│   ├── infra/                # DB/ETL/embeddings/verification plumbing
│   ├── hadith/               # hadith math models + tests + data
│   └── products/             # 9 canonical engines + catalog/generator
├── research/                 # 620 py / 22 md / 6238 json / 322 MB — science + primitives
│   ├── cqrf/                 # CQRF math-frontier (canonical)
│   ├── math_framework/       # quran/corpus/hadith guardrails
│   ├── science/              # frontier_neuro_symbolic (CANONICAL), algorithms, bulma_engine
│   └── artifacts/
├── deliverable/              # 18 py / 23 json — runnable apps + hardware concepts
│   ├── apps/                 # demo, explorer, faraid-engine
│   └── physical_products/
├── docs/                     # 17 py / 92 md — hand-written notes only
└── legacy symlinks (compat, 90-day deprecation)
    corpus -> data/corpus, quran -> data/quran, _archive -> data/_archive,
    islamic -> core/islamic, nomos -> core/nomos, products -> core/products,
    infra -> core/infra, hadith -> core/hadith, cqrf -> research/cqrf
```

## Full content scan (2026-10-12)

* Scanned 1,836 py/md files across 5 real pillars.
* Byte-identical dup groups: 4 — all boilerplate:
  2x empty-ish `__init__.py` sets (95B, 57B), 1x identical `conftest.py` in two
  research test suites. Zero business-logic duplication.
* Import coupling: cqrf<->research, islamic<->research, nomos->islamic/research,
  products->infra, quran->infra/research. No imports from data/deliverable/docs.
* Tests: research/science + core/hadith 90 passed; products 5/5 passed.

## Ownership map (pillars)

| Pillar | Canonical owner | Notes |
|---|---|---|
| data/ | corpus, quran, _archive | source corpora, never code |
| core/ | islamic, nomos, infra, products, hadith | production code |
| research/ | cqrf, math_framework, science | experiments + primitives |
| deliverable/ | apps, physical_products | runnable demos |
| docs/ | hand-written notes | no generated reports |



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
| `research/science/artifacts/reports/` | generated | Generated deliverables: math ledgers (`Math_Ledger.*`, `Math_Content_Map.json`, `Semantic_Ledger.json`, `Exhaustive_Inventory.json`) and every rendered `.md`/`.pdf`/`.html`/`.tex`. Regenerate with `research/science/math_ledger/`, `research/science/math_content/`, `research/science/unified_model/`. |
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

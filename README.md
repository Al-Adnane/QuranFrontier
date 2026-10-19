# QuranFrontier

A scripture-grounded reasoning platform: it answers questions over a primary-source
corpus, forces every answer to trace back to its sources, and audits the reasoning
chain that produced it. It carries Quran, Hadith, and a wide comparative-religion
corpus (Buddhist, Jain, Vedic, Gnostic, Norse, and ~15 more traditions), and exposes
the whole thing through OpenAI-, Anthropic-, and Google-compatible endpoints plus an
MCP server.

This repository was recently **pruned of generated content** — see `_archive/` and
`STRUCTURE.md`. Everything below is hand-written or primary-source material.

## The two things it does that are unusual

**1. Source-grounded claim auditing.** Every answer is built as a path through a
reliability-weighted DAG of sources, and returns min/avg/max confidence plus a
SHA256 tamper-detection hash (`products/claim_provenance/engine.py`). Answers also
carry epistemological tags (Thubut / Dalalah / Nasikh) and a five-dimension "Mizan"
score (Ilm, Fahm, Amanah, Adab, Bayan). Cross-domain structural analogy is done by
subgraph isomorphism, not string similarity (`products/analogy_engine/engine.py`).

**2. Comparative-scripture reasoning.** Each tradition's native logic is encoded as
a computational network — Buddhist tetralemma (`islamic/traditions/analysis/catuskoti_network.py`),
Jain seven-valued logic (`jain_seven_valued_network.py`), the I Ching, Ifá divination,
Kabbalistic sefirot, and others — behind one registry
(`islamic/traditions/traditions_registry.py`) that can compare any principle across all of them.

## What is here

| Area | Location | What it is |
|---|---|---|
| Corpus | `corpus/` (4.1 GB), `quran/`, `hadith/`, `infra/consolidated_data/` | Primary texts: 6,236 Quranic verses, 15,152 hadith, plus the comparative-religion collections |
| Comparative traditions | `islamic/traditions/` | Per-tradition principle modules + 23 formal-logic networks + a cross-tradition registry |
| Islamic jurisprudence | `islamic/qf_core/fiqh/`, `tools/entrypoints/faraid_api.py`, `deliverable/apps/faraid-engine/` | Inheritance (exact rational arithmetic: awl/radd/asaba), zakat, kaffara, gharar, rahn |
| Verification | `islamic/qf_core/verify/` | Isnad / qiraat analysis (Byzantine-fault-tolerance consensus metric), Quran↔Hadith linking |
| Core engines | `products/{claim_provenance,reasoning_audit,interpretation_scanner,analogy_engine,arabic_nlp}/` | The reusable audit/reasoning engines |
| Applications | `products/{frontier,dashboard,interfaith,education,ijaz_audit,tahrif_api,…}/` | Hand-written apps built on the engines |
| Reasoning infrastructure | `nomos/reasoning/`, `nomos/consciousness/`, `nomos/core/` | Solvers (Z3 deontic, constraint, probabilistic), multi-agent debate, consciousness architecture |
| Strategic reasoning | `research/bulma_engine/` | Defensibility and multi-archetype strategy engine |
| Evaluation | `research/science/ops/benchmark/` | IslamicMMLU-compatible synthesis + QFBench (capabilities mainstream benchmarks omit) |
| Explorer | `deliverable/apps/explorer/`, `infra/database/` | Root/word/verse exploration over the corpus DB |

## Quick start

```bash
./quranfrontier.sh serve   # multi-protocol HTTP server (default port 8788)
./quranfrontier.sh mcp     # stdio MCP server
./quranfrontier.sh chat    # interactive CLI
./quranfrontier.sh bench   # run the benchmarks
./quranfrontier.sh test    # pytest tests/
```

The MCP server is also wired up in `.mcp.json`.

## Conversation over the primary sources

`islamic/corpus_conversation/` answers questions by retrieving real passages from the
corpus (6,236 Quran verses, 15,152 hadith, 50,000 tafsir entries), auditing
them with the existing provenance engine, and returning an answer whose every
quoted line carries a citation, a confidence, and an epistemic tier. When the
corpus does not support an answer it says `UNSOURCED` rather than guessing.

```python
from corpus_conversation import ConversationEngine
print(ConversationEngine().ask("What does the Quran say about patience?").render())
```

Retrieval is lexical (TF-IDF over an inverted index, with Arabic
normalisation and light stemming). It cites sources; it does not issue
religious rulings. See `islamic/corpus_conversation/README.md` for the full list of
limitations.

## Exhaustive math ledger (every file)

`research/math/ledger/` walks **every file** in the repository and emits a mathematical
record for each — no sampling. Run:

```bash
python3 -m research.math_ledger.pipeline            # ~1 min, writes both outputs
python3 -m pytest research/math/ledger/tests -q     # 17 unit tests
```

Outputs `Math_Ledger.json` (machine, one record per file) and `Math_Ledger.md`
(merged document) into `research/science/ops/artifacts/reports/`. Nothing is executed — extraction is AST
and statistical only.

Current state of the last full run: **4,696 files, 0 errors**, comprising
4,150 Python (AST-extracted: 16,265 math functions, 58,792 expressions),
339 JSON + 1 SQLite (structural descriptors: cardinality, depth, key
entropy, numeric moments), 41 PDFs + 43 text (information-theoretic and
co-occurrence-graph measures via `pdftotext`), and 17 TS + 3 JS.

## Exhaustive mathematical compendium

`research/science/ai/unified_model/compendium.py` generates a theorem/proof document in the style
of the reference compendium — Abstract, Contents, numbered sections with
formal Definitions/Theorems/Proofs, a "What Is NOT Proven" section, and a
Symbol Table:

```bash
python3 -m research.unified_model.compendium     # -> PDF + Markdown, both in research/science/ops/artifacts/reports/
```

Every figure is computed from `Math_Ledger.json`, so the document is
reproducible rather than estimated. Current output: **12 sections, 7 pages**,
covering cardinality and total mass, the entropy bound and its deficit,
semantic totals (29,875 functions / 4,787 classes), the realised operator
alphabet (22 operators, 40 library calls, 7,028 call sites), stratification by
subsystem, 42,414 recovered equation lines, corpus Zipf exponents
(mean −1.147), data key entropies, and the extraction cost bound.

## Unified mathematical model

`research/science/ai/unified_model/` formalizes the whole repository as one layered operator
algebra over a weighted measure space: a base file measure (layer 1), nine
recurring mathematical primitives each with a proof (layer 2), every subsystem
as a typed domain operator (layer 3), and a `UnifiedMathModel` that fuses them
into one bounded, audited scalar (layer 4). See
`research/science/ai/unified_model/UNIFIED_MATH_MODEL.md`. Run `python3 -m research.unified_model.demo`.

## A note on the corpus and on epistemic status

The speculative "Quran ↔ frontier-mathematics" models that used to live in `research/science/`
(the `QSM-NNN` series) have been quarantined to `_archive/science_generated/`. They were
self-labeled *proposed* frameworks, were templated rather than authored, and are not
established science; the subset with genuine numerical content was kept in `research/science/`.

## Repository layout

The root holds project scaffolding only (11 files: `README.md`, `STRUCTURE.md`,
`CONTRIBUTING.md`, `LICENSE`, `pyproject.toml`, `requirements.txt`, `conftest.py`,
`quranfrontier.sh`, and the three Lean project files). Code is grouped into
`research/`, `islamic/`, `infra/`, `tools/entrypoints/`, `deliverable/apps/`, `infra/deploy/`,
`research/algorithms/`, alongside the top-level packages `cqrf/`, `nomos/`, `products/`,
`quran/`, `hadith/` and `corpus/`. See `STRUCTURE.md` for the full map.

Everything moved out of the live tree — the abandoned `core/research/engineering/tools`
layout, the templated `QSM-NNN` skeletons, and superseded generated artifacts — is in
`_archive/` as two restorable tarballs. See `_archive/README.md`. Version control is
intact (`git log` / `git status` / `HEAD` all resolve normally).

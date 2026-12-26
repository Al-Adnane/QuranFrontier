# Specification & Verification Document — Master Quran Model (consolidated ML)

**Date:** 2026-12-25  
**Status:** DRAFT — NOT APPROVED (revised after fact-check; do not build until approved)  
**Scope:** Consolidate Python model files under `research/cqrf/ml/` (27 files, 6,888 lines) and `research/cqrf/qmath/` (14 files, 1,298 lines) into ONE authoritative file: `research/cqrf/ml/quran_master_model.py`  
**Interpreter:** `python3.14` (z3 4.16.0 installed; bare `python3` is Homebrew 3.15 without z3)  
**Standing rules:** spec first, approval second, build third; explicit paths only; never `git add -A`; never delete files without reading + approval; conflicts carried, never resolved silently; no generated tafsīr, fatwā, or spiritual scores.

---

## 1. Deliverable, in one sentence

A single self-contained Python module `research/cqrf/ml/quran_master_model.py` containing every unique function, class, and constant from the model files across `ml/` and `qmath/`, with duplicated helpers consolidated into shared implementations of one agreed signature, and with original files left untouched (no deletions, no behavior changes).

---

## 2. Inventory (verified by `wc -l`; counts: 27 `ml` files / 6,888 lines, 14 `qmath` files / 1,298 lines)

### 27 files under `research/cqrf/ml/` (6,888 lines total)

| File | Lines | Purpose | Status in master |
|---|---|---|---|
| `fatiha_model.py` | 545 | Al-Fātiḥa model: LAYERS (31), BASMALA, RULINGS, REVELATION, build/verify/report/math_only | Keep — core |
| `fatiha_cosmic.py` | 572 | Cosmic model: Σ₀, MengerCut, IndependenceWitness, SchoolFiber, RuleSpec, ARSState, admit/shell, extension_views | Keep — core |
| `fatiha_exhaustive.py` | 232 | Cell partition EXACT/OPEN/Ω, SHA-256 digest receipt | Keep — core |
| `fatiha_math.py` | 110 | Hand-translated formulas per verse | Keep — core |
| `fatiha_sound.py` | 108 | Moraic syllable computation | Keep — core |
| `fatiha_protocol.py` | 206 | Ascending protocol Layers 0–4 | Keep — core |
| `fatiha_page.py` | 457 | HTML page generation | Keep (no logic duplication) |
| `fatiha_package.py` | 151 | Packaging into dist/ | Keep (no logic duplication) |
| `baqarah_model.py` | 1,003 | E(2) v2 object builder (V, W, S, X, F, T, A, CONF, M, Π) | Keep — core |
| `e2_sections.py` | 411 | E(2) v2 sections (L, G, R, Q, D, F, T, A, CONF, Π) | Keep — core |
| `ars_confluence.py` | 121 | ARS confluence (static vs dynamic rules) | Merge into core logic |
| `extraction_bounds.py` | 101 | Clopper-Pearson sampling bounds | Merge into core logic |
| `institution.py` | 149 | Institution morphisms with LossWitness | Merge into core logic |
| `isnad_menger.py` | 184 | Stratified Menger gate (pure-Python, no networkx) | Merge into core logic |
| `ijma_filter.py` | 46 | Ijmāʿ as filter | Merge into core logic |
| `school_quotient.py` | 61 | School granularity quotient | Merge into core logic |
| `silence_atlas.py` | 123 | Silence atlas | Merge into core logic |
| `span_certificates.py` | 88 | Span-based certificates | Merge into core logic |
| `typed_dispatch.py` | 100 | Typed dispatch with codomain checking | Merge into core logic |
| `quran_meaning_to_math.py` | 323 | Seed predicates from verse text | Merge — keep predicate data |
| `quran_semantic_interlingua.py` | 457 | Semantic interlingua model | Merge — keep predicate data |
| `quran_math_translator.py` | 473 | Trainable verse → structured model | Merge — keep sklearn logic |
| `validate_interlingua_surah.py` | 206 | Acceptance test for interlingua | Keep as test (not merged) |
| `train_quran_math_translator.py` | 54 | Training CLI | Keep as CLI (not merged) |
| `quran_corpus_object.py` | 205 | QuranCorpusObject | Merge |
| `quran_interlingua.py` | 401 | Typed attributed multigraph | Merge |
| `__init__.py` | 1 | Package init | Keep |

### 14 files under `research/cqrf/qmath/` (1,298 lines total)

| File | Lines | Purpose | Status in master |
|---|---|---|---|
| `dispute.py` | 73 | Dung semantics (Graph, Attack, preferred/stable/grounded) | Merge |
| `model.py` | 130 | Sura loading, omega() | Merge |
| `kernel.py` | 158 | Z3 Prover, Verdict, Result, theory(), cores() | Merge |
| `records.py` | 121 | Force, Basis, Status, Grade, Utterance, Claim, Cell | Merge |
| `layers.py` | 101 | Layer definitions, LAYERS tuple | Merge |
| `text.py` | 92 | SuraText, READINGS | Merge |
| `formula.py` | 187 | Signature, check, show, to_lean | Merge |
| `store.py` | 77 | Data loading, fold(), sha(), passages(), sura_records() | Merge |
| `errors.py` | 21 | SpecViolation, QMathError, ProverMissing | Merge |
| `coverage.py` | 70 | Coverage of 57 layers | Keep separate (CLI tool) |
| `render.py` | 155 | Symbol output + table | Keep separate (CLI tool) |
| `lean.py` | 64 | Lean 4 proof generation | Keep separate (CLI tool) |
| `__init__.py` | 5 | Package init | Keep |
| `__main__.py` | 44 | CLI entry | Keep |

### Core files (dependencies and superseded reference — NOT merged)

| File | Lines | Status |
|---|---|---|
| `core/fatiha.py` | 822 | Superseded by qmath (explicit in docstring) — reference only |
| `core/fatiha_citations.py` | 266 | Reference only |
| `core/fatiha_tafsir_corpus.py` | 751 | Reference only |
| `core/fatiha_theory.py` | 189 | Reference only |
| `core/fatiha_verification.py` | 200 | Reference only |
| `core/model.py` | 703 | Dependency (Parikh map, P1–P10) — imported |
| `core/models.py` | 363 | Dependency (CQRFVerseRecord) — imported |
| `core/guardrails.py` | 186 | Dependency (forbidden keys) — imported |
| `core/discipline_map.py` | 673 | Dependency (57 disciplines) — imported |
| `core/normalizer.py` | 109 | Dependency (normalize_sigma28) — imported |
| `core/record_layers.py` | 438 | Dependency (riwayat, naskh_literature) — imported |
| `core/quantum_info.py` | 174 | Dependency (quantum info math) — imported |

---

## 3. Duplicated code (corrected after fact-check)

Signatures differ across copies; consolidation requires **one agreed signature**, not blind substitution.

| Helper | Actual definition sites | Signature variants | Target |
|---|---|---|---|
| `_coin_minima` / `_coin_value` | `quran_interlingua.py:348`, `validate_interlingua_surah.py:34`, `quran_math_translator.py:72`, `quran_meaning_to_math.py:314`, `quran_corpus_object.py:146`, `quran_semantic_interlingua.py:317` | `f(d_max:int)->List[int]` (3 sites), `f(d:int)->int` (2 sites), method on class (1 site), `_coin_value(d:int)->int` (1 site) | One `_coin_minima(d_max)->List[int]` table builder + one `_coin_value(d)->int` lookup, explicitly documented as the single source |
| `_sha` / `_hash` / `sha` | `baqarah_model.py:59`, `e2_sections.py:30`, `quran_interlingua.py:46`, `span_certificates.py:42` (`_hash`), `qmath/store.py:33` (`sha`) | `hashlib.sha256(...).hexdigest()`; `_hash` truncates to 16 chars | One `_sha(text)->str` (full digest) + `_sha16(text)->str` where truncated form is needed |
| `LAYER_NAMES` | `fatiha_tafsir_corpus.py`, `e2_sections.py` | Identical 20-tuples (verified equal) | Single canonical `LAYER_NAMES` |
| `READINGS` | `fatiha_exhaustive.py:39`, `fatiha_page.py:385`, `qmath/text.py:11` | Two-reading tuple (2 sites) vs 20-reading tuple (qmath/text) | Distinct names: `READINGS_FATIHA` (2) and `READINGS_QMATH` (20); do not conflate |
| `VERSES` | `fatiha_tafsir_corpus.py` | 7-tuple | Single canonical `FATIHA_VERSES` |
| `assert_epistemologically_safe`, `SpecViolation`, `ABJAD_MASHRIQI`/`S28`, `normalize_sigma28` | Imported across many files | Identical imports | Import once from `core.guardrails`, `qmath.errors`, `core.abjad`, `core.normalizer` |

---

## 4. Conflicts and constraints (must not be silently resolved)

| # | Conflict | Resolution |
|---|---|---|
| 1 | `core/fatiha.py` marked "superseded by qmath" but still exists | Do NOT delete (standing rule). Reference only, not merged. |
| 2 | `_coin_minima` has two different return types across copies | Provide both `_coin_minima_table(d_max)->List[int]` and `_coin_value(d)->int`; callers updated explicitly, no silent coercion |
| 3 | `READINGS` means 2 readings in fatiha modules and 20 in `qmath/text.py` | Two distinct names, never merged |
| 4 | Four modules define `build()` with incompatible signatures (`fatiha_model`, `fatiha_exhaustive`, `fatiha_protocol`, `baqarah_model`) | Flat "every public symbol under its original name" is **impossible** for `build`. Master exposes namespaced builders (`build_fatiha`, `build_fatiha_exhaustive`, `build_fatiha_protocol`, `build_baqarah`) plus a `__getattr__` / namespace mapping (`master.fatiha_model.build`, etc.) so callers can reach original names without collision |
| 5 | `quran_math_translator.py` requires `joblib`, `numpy`, `scipy`, `sklearn` | Lazy imports inside functions, not at module top |
| 6 | `qmath/store.py` uses `RECORDS = HERE.parent / "data"` while ML files use `ROOT / "research" / "cqrf" / "data"` | Both resolve to the same path; master uses one canonical `ROOT` |
| 7 | Working tree moved during prior sessions (`fatiha_cosmic.py` 344→572 lines; check count 27→30) | Freeze point (§5.0) required before build; re-verify input hashes before commit |

---

## 5. Success criteria (checkable, actually exercise the master)

### 5.0 Freeze point (before build)
Record `git log -1 --format=%H`, `git status --short --untracked-files=all`, and SHA-256 of every source file being merged into `docs/MASTER_MODEL_INPUT_HASHES.json`. If any input hash differs at commit time, stop and re-verify.

### 5.1 Criteria

| # | Criterion | How checked |
|---|---|---|
| C1 | `python3.14 -c "import research.cqrf.ml.quran_master_model"` succeeds with 0 errors | Run with pinned `python3.14` (z3 4.16.0) |
| C2 | Master exposes **every** public symbol from the merged source set (no collisions unresolved) | Script enumerates `def`/`class`/top-level assignments in each merged source and asserts `hasattr(master, name)` or `hasattr(getattr(master, module_namespace), name)`; prints any gap |
| C3 | No duplicated function bodies >5 lines in the master file | AST-based duplicate-body scan over master's functions; report any identical body |
| C4 | Master's own entry points reproduce original outputs | For each of `build_fatiha`, `build_fatiha_exhaustive`, `build_fatiha_protocol`, `build_baqarah`, `isnad_menger.demo`, `ars_confluence.claim_confluence`, `extraction_bounds.certify_by_sampling`, `institution.demo`, `typed_dispatch.codomain_of`, `span_certificates.glue`, `ijma_filter.filter_extensions`, `silence_atlas.aggregate`, `school_quotient.SchoolSpace.quotient`, `dispute.Graph.preferred`, `kernel.Prover.cores`: run against master and against the original module, compare serialized output for equality |
| C5 | Full `test_qmath.py` passes under `python3.14` | `python3.14 -m pytest research/cqrf/qmath/tests/test_qmath.py -q` → **66 passed, 0 errors** (verified baseline under python3.14; under bare `python3`/Homebrew 3.15 without z3: 48 passed, 18 errors) |
| C6 | Guardrails enforced: `assert_epistemologically_safe` on all emitted records | Grep master for the call; run `scan_for_violations` on master outputs |
| C7 | `SpecViolation` raised on invalid input (same as originals) | Spot-check `typed_dispatch.validate`, `codomain_of`, `isnad_menger.tawatur_gate`, `ijma_filter.filter_extensions`, `span_certificates.glue` |
| C8 | No `networkx` import (pure-Python Menger) | Grep master for `import networkx` → 0 hits |
| C9 | Explicit paths only, never `git add -A` | `git status` shows only intended files |

---

## 6. Work plan (executed only after approval)

1. Record freeze point (§5.0).
2. Create `research/cqrf/ml/quran_master_model.py` — expected **~6,500–7,000 lines** (pre-dedup merged subset = 6,980 lines: ml 6,020 + qmath 960; deduplication saves ~100–300 lines, not 3,000). Structure:
   - Module docstring + schema version
   - All imports (lazy for joblib/numpy/scipy/sklearn)
   - Consolidated constants (`LAYER_NAMES`, `FATIHA_VERSES`, `READINGS_FATIHA`, `READINGS_QMATH`, enums)
   - Shared helpers (`_sha`, `_sha16`, `_canon`, `_coin_minima_table`, `_coin_value`, `_fold`, passages loading)
   - All classes and functions from the merged sources, deduplicated, with namespaced builders to resolve `build()` collisions
   - Namespace attributes (`master.fatiha_model`, `master.baqarah_model`, etc.) holding simple namespace objects with original symbol names
3. Run C1–C9; fix any failure before proceeding.
4. Commit only `docs/SPEC_MASTER_QURAN_MODEL.md`, `research/cqrf/ml/quran_master_model.py`, and `docs/MASTER_MODEL_INPUT_HASHES.json` — explicit paths, never `git add -A`.

---

## 7. Explicitly out of scope

- Deleting or modifying any existing file (master is additive; originals untouched)
- Merging the five superseded `core/fatiha*.py` files or the seven core dependency files
- Adding new functionality beyond consolidation
- Rewriting original tests (existing tests still test originals; C4 directly tests the master)

---

## 8. Approval model

Approve → freeze point, build, verify C1–C9, commit explicit paths.  
Do not approve → spec remains DRAFT; no code changes.

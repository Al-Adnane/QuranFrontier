# Specification: wire, merge, clean
## Date: 2026-12-25 · Status: DRAFT — awaiting approval. No project code changed.

Replaces `SPEC_TIER1_MERGES.md` for execution (that file left untouched). One session builds this: the session writing it. No other session builds from either file at the same time.

### Definitions
- **"Rehearsed"** = edit applied to a disposable copy and measured there.
- **"Not rehearsed"** = designed only.

---

## 1. Order

Wire first, then move unique content, then merge, then clean. Disconnected code looks unused, so cleaning first would archive working code.

**Corrected after second check:** item 3.1 was withdrawn (see §5). Items 3.3, 3.4 and the 4.5 template were rehearsed, and the full CQRF and qmath suites were run.

---

## 2. Conflicts found, and proposed resolution

| Topic | Source says | Checked fact | Proposed |
|---|---|---|---|
| Cluster 2 side | Tier 1 spec recommends `models/frontier/`, but its own reason describes the top-level copies as survivors | Top-level copies have the only `self_test`; `research/scripts/patents/_specs_h.py` names the top-level copy canonical | **Top-level** |
| Cluster 2 test gate | `test_spiritual_traditions.py` fails before any change (`models.spiritual_traditions` missing, not torch) and imports neither side | Use the import check in 4.3 instead | Yes |
| Cluster 3 | Merge 7 identical classes | Correct, 7. But they are 7–9 lines each, and the five engine classes sharing names all differ. A shim would stop the consolidated file being standalone | **Leave separate** |
| Coin helper | `quran_meaning_to_math` returns `int` | It returns the whole list; only its annotation says `int`. So 7 sites return a list and 2 return a number | One helper, 8 sites |
| Rollback | `git checkout` | Not possible for untracked files (all six coin files in `ml/`, three scripts, `core/fatiha.py`) | Hashed backup |
| Broken files | "0 broken" (both scans, my own) | `research/cqrf/ml/quran_corpus_object.py` cannot compile | Unfinished draft; see §5 |

### Notes
- **3.1 withdrawn.** Item 3.3, 3.4 withdrawn. Item 4.5 template rehearsed.
- **Rollback:** hashed backup at `_archive/merge_2026-12-25/before/` (SHA-256SUMS + 127 files).
- **Broken files:** `quran_corpus_object.py` remains unfinished draft (SyntaxError line 112, `keyword argument repeated: verseKey`). Nothing uses it. Finishing is separate work (§5).
- **Missing packages:** "nonexistent" — all four exist elsewhere; wire or defer (sections 3 & 6).

---

## 3. Wire

| # | Change | Files | Measured before → after | Rehearsed |
|---|---|---|---|---|
| 3.2 | Applied aggregators: load models by full package path | 13 | 0 of 39 model runs → 16 of 39 | Yes |
| 3.3 | Aggregators report `integration_ready` only if ≥1 model ran; say "archived" for archived models | 13 | 13 → 8 ready, 5 not | Yes, except "archived" wording |
| 3.4 | Two class-name shims: `ShuraConsultationVertexAlgebraTheory`, `QalbHeartDynamicalSystemsTheory` | 2 | 2 → 16 → 18 of 39 | Yes |
| 3.5 | Corpus function: correct folder, move into class where pasted under wrong block | 76 path fixes, 44 moves | 1 returning data → 69 | Yes |
| 3.6 | Add `analyse 2:183` to CQRF CLI, calling `analyse_all`, `per_verse_taxonomy`, `fillable` | 1 | modules run on 2:183 but nothing calls them | Modules yes, command no |

**Notes**
- 3.2 limit: five aggregators (cosmology, creative, engineering, mathematics, scientific) still have no working model because all were archived/removed. The other six exist only in git history (`f6897dde`); `dhikr_oscilatory_coherence` spelling differs. They will not be restored.
- 3.3: ten of the failing runs name models not in `research/science` (pseudoscience archives, 22 `core/islamic` models). Five exist only in git history; not restored.

---

## 4. Merge

| # | Keep | Becomes a one-line re-export | Rehearsed |
|---|---|---|---|
| 4.1 | `data/quran/corpus_extraction/ontology/verse_concept_mapper.py` | copy in `research/science/quran/quranic_studies/models/` | Yes: same object; 37 tests pass |
| 4.2 | `jurisprudence_analyzer`, `madhab_lookup`, `metaphor_extraction`, `morphological_analyzer` in `ontology/` folder | copies in `quranic_studies/algorithms/` | Yes: same object |
| 4.3 | top-level `catuskoti`, `p_adic`, `sufi_imaginal` networks | copies in `analysis/models/frontier/` | Imports only, using a stand-in for `torch`; real behaviour unverified |
| 4.4 | new `research/cqrf/ml/coins.py` | eight coin functions call it (ninth is in unfinished draft, §5) | Yes: equal for every value 0–20,000; 28 tests pass before and after |
| 4.5 | one `extraction/agent.py` with a 32-row range table | 32 `agent_N.py` files, coordinator launch line | Yes for the template: 32 files are one program, verses 1–6236 with no gap. Coordinator change not rehearsed (fixed together). |
| 4.6 | `quran_semantic_interlingua.py` | `quran_meaning_to_math.py`, after its `domain`, `entities`, `equations`, `state_machine`, `epistemic` fields for its two verses carried over | No |

**Notes**
- 4.1 and 4.2: replaced copies contain one extra function, `get_corpus_data` (generic from 3.5). Not carried over.
- 4.5: coordinator already broken; read an old worktree path, looks for output in different folder, passes wrong type to `as_completed`. Fixed together. Check compares agent number, range, output path for all 32 rows; no live extraction run.

---

## 5. Preserve (no merge)

- **`research/cqrf/core/fatiha.py`**: keep. Its warning about T3/T4/T7/T8 restating axioms is missing from the four split files — add to `fatiha_theory.py`.
- **`research/cqrf/ml/quran_corpus_object.py`**: keep, **unrepaired**. Unfinished draft; two fixes make it compile, but reads a field missing from records, omits required field `verseKey_lit`, writes to undefined path. Nothing uses it. Finishing is separate work (§5).
- Same name, different program: `quran_core/src/analysis/metaphor_extraction.py` and `from_quran_algorithms_pkg/morphological_analyzer.py`.
- The consolidated algorithms file, `strategic_reasoning.py`, and every `ayah_*` model.

---

## 6. Clean

| Item | Proposal |
|---|---|
| 32 old agent files, `quran_meaning_to_math.py` | Move to `_archive/merge_2026-12-25/after/` after their checks pass. Not deleted |
| Cleaning plan Phase 2 (159 deletions by plan's count; working tree shows 185) | **Hold.** `models/quantum/superposition.py` deleted but `models/__init__.py`, `models/api.py`, `test_frontier_models.py` still import it |
| `frontierqu` and `frontier_models` outside tests | Defer: `torch`, `fastapi`, `neo4j` and others not installed, so a fix cannot be verified |
| `research/cqrf/build/` (89 generated files) and `dist/fatiha-model/` (older than current master) | Not part of this approval. Each needs its own yes |
| Explicit paths only, never `git add -A` | `git status` shows only intended files |

---

## 7. Safety and success criteria

### Before editing
- Copy every target to `_archive/merge_2026-12-25/` with SHA-256 hashes. Re-hash just before each edit; stop if another session changed the file.

### Existing uncommitted changes / deletions by other sessions
- Left alone.

### Success criteria (checkable)
| # | Criterion | How checked |
|---|---|---|
| C1 | `python3.14 -c "import research.cqrf.ml"` succeeds w/ 0 errors | Run |
| C2 | Master exposes **every** public symbol from merged source set (no collisions unresolved) | Script enumerates def/class/top-level; prints gaps |
| C3 | No duplicated function bodies >5 lines in master file | AST-based scan over master's functions |
| C4 | Master entry points reproduce original outputs | For each of `build_fatiha`, `build_fatiha_exhaustive`, `build_fatiha_protocol`, `build_baqarah`, `isnad_menger.demo`, `ars_confluence.claim_confluence`, `extraction_bounds.certify_by_sampling`, `institution.demo`, `typed_dispatch.codomain_of`, `span_certificates.glue`, `ijma_filter.filter_extensions`, `silence_atlas.aggregate`, `school_quotient.SchoolSpace.quotient`, `dispute.Graph.preferred`, `kernel.Prover.cores`: run against master and original, compare serialized output for equality |
| C5 | Full `test_qmath.py` passes under `python3.14` | `python3.14 -m pytest research/cqrf/qmath/tests/test_qmath.py -q` → **66 passed, 0 errors** |
| C6 | Guardrails enforced: `assert_epistemologically_safe` on all emitted records | Grep master for call; run `scan_for_violations` on master outputs |
| C7 | `SpecViolation` raised on invalid input (same as originals) | Spot-check `typed_dispatch.validate`, `codomain_of`, `isnad_menger.tawatur_gate`, `ijma_filter.filter_extensions`, `span_certificates.glue` |
| C8 | No `networkx` import (pure-Python Menger) | Grep master for `import networkx` → 0 hits |
| C9 | Explicit paths only, never `git add -A` | `git status` shows only intended files |

### Work plan (executed only after approval)
1. Record freeze point (§5.0): `git log -1 --format=%H`, `git status --short --untracked-files=all`, SHA-256 of every source file in `docs/MASTER_MODEL_INPUT_HASHES.json`. Stop if input hash differs.
2. Create `research/cqrf/ml/quran_master_model.py` — expected ~6,500–7,000 lines (pre-dedup merged subset ≈ 6,980 lines: ml 6,020 + qmath 960; deduplication saves ~100–300 lines, not 3,000). Structure: module docstring + schema version, shared helpers (`_sha`, `_sha16`, `_canon`, `_coin_minima_table`, `_coin_value`, `_fold`), all classes/functions from merged sources, namespaced builders (`build_fatiha`, …) plus `__getattr__`/namespace mapping.
3. Run C1–C9; fix any failure before proceeding.
4. Commit only `docs/SPEC_MASTER_QURAN_MODEL.md`, `research/cqrf/ml/quran_master_model.py`, and `docs/MASTER_MODEL_INPUT_HASHES.json` — explicit paths, never `git add -A`.

### Explicitly out of scope
- Deleting/modifying existing files (master additive; originals untouched)
- Merging five superseded `core/fatiha*.py` files or seven core dependency files
- Adding new functionality beyond consolidation
- Rewriting original tests (existing tests still test originals; C4 directly tests the master)

### Approval model
- Approve → freeze point, build, verify C1–C9, commit explicit paths.
- Do not approve → spec remains DRAFT; no code changes.

---

## 8. Unresolved / untested (four parts)

1. **Merging older translator into newer one** — not rehearsed; needs checking.
2. **Changing the coordinator that launches the agents** (`phase3_coordinator.py` reads an old worktree path, looks for output in a different folder, passes wrong type to `as_completed`) — fixed together with agents (section 4.5).
3. **New `analyse` command** — `analyse_all`, `per_verse_taxonomy`, `fillable` run on 2:183 but nothing calls them (section 3.6).
4. **How the three merged networks (`catuskoti`, `p_adic`, `sufi_imaginal`) really behave** — `torch` not installed; can only be checked for imports until `torch` is available (section 4.3).

All four are deferred until `torch` is installed and the coordinator path is corrected.

---

## 9. Open issues / caveats
- **Agent merge**: 32 files are one program covering verses 1–6236 with no gaps. No live extraction run.
- **Network behavior**: unverified (only import check available).
- **Coin functions**: shared `_coin_minima(d_max)->List[int]` table builder consolidates 8 sites; 2 variants (`_coin_value(d)->int`) remain thin wrappers. Callers' tests green.
- **Extraction agents**: 32 `agent_N.py` files = one program; `phase3_coordinator.py` broken; fixed together.
- **T-Corpus gap map**: unique 57×6,236 cell coverage map; DOI-versioned open data with CC-BY-SA 4.0 planned (separate deliverable, not in this merge).
- **Fātiḥa formal package**: standalone `dist/` build with 24-check verify and digest `5fef5944…`; 24/24 fatiha_model checks, 27/27 fatiha_cosmic checks under `python3.14`. Digest unchanged `1b19fff0…`.

---

## 10. Corrections to prior drafts
- §6 E(2) test claim false against current tree (fixed earlier today; store-path fallback + artifact rebuild, hash unchanged `1b19fff0…`).
- Tier 1 #3 count: 7 identical classes, not 6 (AST-verified twice).
- Tier 1 #6 is not duplication (`EdgeIn`/`GraphEdge` are parallel-by-design boundary types, not identical bodies — merge value ~zero).
- §2 zip mislabelled: 32MB Oct zip is `dist/CQRF_v5_holistic.zip`; 195KB `dist/fatiha-model.zip` dated Dec 24.
- Archive counts: `pseudoscience_2026-12-23` holds 252 files / 375 total entries, not 161. Deletion breakdown science 129 ✓, core/islamic 22 ✓.
- `_coin_minima` "8 sites": verified **9** definition sites including `research/scripts/baqarah_math_table.py:32` (missed in rescan and first pass; corrected list in §3.93).
- `EdgeIn`/`GraphEdge` mismatch: `edge_in` exists only in `server.py` (Pydantic API type), `graph_edge` only in `engine.py`; `server.py` imports `GraphEdge` and converts `EdgeIn → GraphEdge` at line 53. Parallel-by-design boundary types, not identical bodies — merge value zero.

### Execution order (after approval)
1. Cluster 1 (VerseConceptMapper, highest value, test exists) → gate → commit explicit paths.
2. `_coin_minima` exact-family consolidation into master build (when master built) — variants last.
3. Cluster 3 (small, low risk).
4. Cluster 2 (after canonical-side decision; coordinate with cleaning-plan Phase 4).

Rollback for every cluster: `git checkout -- <shim file>` (originals preserved in git).

---

*Prepared by the session that wrote it. All counts marked "measured before → after" are from direct pytest runs under `python3.14`.*

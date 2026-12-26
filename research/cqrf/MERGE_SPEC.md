# Merge Specification: Master al-Fatiha Model

Date: 2026-12-25
Interpreter: `.venv/bin/python` (3.15.2, z3 4.16.0)
Baseline: 66 tests passed, 0 errors, 1 warning (SyntaxWarning in docstring escape)

## Goal
Merge all al-Fatiha model files and standalone modules into ONE authoritative file.
Remove duplicates. Keep one entry point: `.venv/bin/python -m research.cqrf.ml.fatiha_master`.

## Inventory (verified by `wc -l`)

ml/ contains **27 Python files** (6,888 lines total).
qmath/ contains **16 Python files** including tests/ (1,814 lines total).

## Target file
`research/cqrf/ml/fatiha_master.py`

**Honest size estimate**: The 15 source files total **2,746 lines** pre-merge (verified by `wc -l`).
After deduplication (two Menger implementations, two IndependenceWitness, shared imports),
expect **~2,400–2,600 lines**. NOT 3,000-4,000.

## What goes in (15 source files, 2,746 lines pre-merge)

| # | Section | Source file | Exact lines | Notes |
|---|---------|-------------|-------------|-------|
| 0 | Imports | all | — | Deduplicated stdlib + qmath imports |
| 1 | Protocol | fatiha_protocol.py | 206 | Physics, claims C1-C23, OMEGA |
| 2 | Sound | fatiha_sound.py | 108 | Syllables, weight |
| 3 | Formulas | fatiha_math.py | 110 | Hand-authored verse formulas |
| 4 | Core model | fatiha_model.py | 545 | Layers, basmala, rulings, build/verify/report |
| 5 | Cosmic model | fatiha_cosmic.py | 572 | Sigma0, fibres, extensions, metamorphic (Menger moved to §6) |
| 6 | Isnad & Menger | isnad_menger.py + cosmic's Menger | 184 | **Combined**: see deduplication below |
| 7 | Ijma filter | ijma_filter.py | 46 | FilterResult with dropped tracking |
| 8 | School quotient | school_quotient.py | 61 | GranularityVerdict |
| 9 | Span certificates | span_certificates.py | 88 | Certificate, glue (sheaf condition) |
| 10 | Typed dispatch | typed_dispatch.py | 100 | Codomain enum, validation |
| 11 | Silence atlas | silence_atlas.py | 123 | Deontic opposition, strict precedence |
| 12 | ARS confluence | ars_confluence.py | 121 | Saturation, counterexample |
| 13 | Institution | institution.py | 149 | Morphisms, LossWitness, pushout |
| 14 | Extraction bounds | extraction_bounds.py | 101 | Clopper-Pearson sampling bounds |
| 15 | Exhaustive grid | fatiha_exhaustive.py | 232 | Cell enumeration, receipt, drift check |

## What stays separate (NOT merged) — 12 files

| File | Lines | Reason |
|------|-------|--------|
| fatiha_page.py | 457 | Output/rendering (HTML). Updates imports from master. |
| fatiha_package.py | 151 | Packaging. Updates imports from master. |
| baqarah_model.py | 1,003 | Different sura (al-Baqarah) |
| e2_sections.py | 411 | Different sura (al-Baqarah sections) |
| quran_corpus_object.py | 205 | ML translator pipeline |
| quran_interlingua.py | 401 | ML translator pipeline |
| quran_math_translator.py | 473 | ML translator pipeline |
| quran_meaning_to_math.py | 323 | ML translator pipeline |
| quran_semantic_interlingua.py | 457 | ML translator pipeline |
| train_quran_math_translator.py | 54 | ML training script |
| validate_interlingua_surah.py | 206 | Interlingua acceptance test |
| __init__.py | 0 | Package marker |

## Cross-file duplications to resolve during merge

These exist across files that STAY SEPARATE (not just merged ones):

| Symbol | Defined in | Also in | Resolution |
|--------|-----------|---------|------------|
| `_sha` / `_hash` | qmath/store.py (`sha`) | ml/: baqarah_model, e2_sections, quran_interlingua, span_certificates; also tools/build_corpus, tools/fetch_tafsir, tools/store_manifest, tools/package (_sha256), agent/autonomy | Master uses qmath/store.sha(). span_certificates._hash absorbed. Files staying separate keep their own. Total: 9 definitions across the repo. |
| `_coin_minima` | quran_math_translator, quran_corpus_object (METHOD returning int), quran_interlingua, quran_meaning_to_math (returning int), validate_interlingua_surah | — | NOT in merge scope. **Not drop-in duplicates**: quran_corpus_object's is a method returning `int`; others are free functions, 3 return `List[int]`, 1 returns `int`. Future cleanup. |
| `READINGS` | fatiha_exhaustive.py (merge scope), fatiha_page.py (stays separate) | — | Master defines READINGS once. fatiha_page.py imports from master. |
| `LAYER_NAMES` | e2_sections.py, core/fatiha_tafsir_corpus.py, core/fatiha.py | — | NOT in merge scope (3 definitions, all different sura/core files). Identical 20-tuples — noted for future cleanup. |

## Deduplication decisions (within merge scope)

| Conflict | Resolution |
|----------|------------|
| cosmic's MengerCut + _vertex_connectivity vs isnad_menger's IsnadGraph + tawatur_gate | **Keep both complementary approaches**: (1) cosmic's global vertex connectivity (works on any adjacency graph, no generation constraint); (2) isnad_menger's generation-stratified κ (requires consecutive ṭabaqāt). The master exposes both. Drop the simpler MengerCut dataclass — replace with isnad_menger's richer GateResult. |
| cosmic's IndependenceWitness (path_a, path_b, attestation) vs isnad_menger's (paths tuple, anchor, curator) | **Take isnad_menger's**: pairwise vertex-disjointness check, curator field, N-path support. |
| cosmic extension_views (ijmāʿ = ⋂ extensions) vs ijma_filter's filter_extensions | **Keep both**: extension_views computes the sets; filter_extensions is an admission gate with provenance-required citations. Reserve "ijmāʿ" for the cited input (ijma_filter's design). |
| `build()` naming: fatiha_model.build() vs fatiha_exhaustive.build() | **Namespace**: `build()` for the core model (most used), `build_exhaustive()` for the grid. |
| `main()` naming: 3-way collision (fatiha_model, fatiha_cosmic, fatiha_exhaustive) | **Namespace**: `main()` is the unified entry point. The old `cosmic.main()` becomes `main_cosmic()`, exhaustive becomes `main_exhaustive()`. All three run from the single `__main__` block. |
| `IndependenceWitness` class: fatiha_cosmic vs isnad_menger | **Take isnad_menger's** (richer). Drop fatiha_cosmic's. |
| `Span` type: span_certificates.Span (dataclass) vs qmath/text.Span (Tuple[int,int]) | **No collision in merged file**: qmath/text.Span stays in qmath. span_certificates.Span is absorbed as `CertificateSpan` to avoid ambiguity. |

## Conflicts to flag (for your review)

1. **Isnād citation UNVERIFIED**: cosmic certifies κ=2 citing "Ibn al-Jazarī, al-Nashr fī al-Qirāʾāt al-ʿAshr, §isnād of ʿĀṣim" but no stored passage passes verify_quotation(). Marked UNVERIFIED in the master.
2. **IsnadGraph requires consecutive generations** — the existing ʿĀṣim isnād graph has chains of different length (ʿAlī→Abū ʿAbd al-Raḥmān→ʿĀṣim = 2 hops vs Ibn Masʿūd→ʿAlqama→Ibrāhīm→ʿĀṣim = 3 hops). It fails IsnadGraph's consecutive-generation constraint. The master keeps global vertex connectivity (which works now) alongside generation-stratified (for clean ṭabaqāt data later).
3. **school_quotient returns TOO_FINE** whenever every school has its own uṣūl core — this is correct behavior (4 schools with 4 distinct cores = too_fine), but wiring it into the master's verify() without declaring expected_cores would produce a false alarm. The master exposes it without auto-wiring.

## Import updates needed

Files that import from old module names and need updating:
- `fatiha_page.py` → `from .fatiha_master import build, fatiha_math_signature, ...`
- `fatiha_package.py` → `from .fatiha_master import main as fatiha_main`
- `test_fatiha_model.py` → update `from research.cqrf.ml import fatiha_master as fm`
- `test_qmath.py` → update Menger/ARS imports from `fatiha_master`
- `test_fatiha_page.py` → update imports
- `test_missing_elements.py` → update or remove (its imports are the standalone modules)
- `quran_math_translator.py` → update fatiha_math/fatiha_model imports
- `train_quran_math_translator.py` → update imports

## Files proposed for deletion after merge

The following 15 files are REPLACED by fatiha_master.py (all content absorbed):

1. fatiha_protocol.py (206 lines)
2. fatiha_sound.py (108 lines)
3. fatiha_math.py (110 lines)
4. fatiha_model.py (545 lines)
5. fatiha_cosmic.py (572 lines)
6. ijma_filter.py (46 lines)
7. isnad_menger.py (184 lines)
8. school_quotient.py (61 lines)
9. span_certificates.py (88 lines)
10. typed_dispatch.py (100 lines)
11. silence_atlas.py (123 lines)
12. ars_confluence.py (121 lines)
13. institution.py (149 lines)
14. extraction_bounds.py (101 lines)
15. fatiha_exhaustive.py (232 lines)

**Explicit approval required before any deletion** (per standing rules).

## Pre-merge baseline (save before any edits)

- [ ] Save `fatiha_model` output for both readings (asim.hafs + nafi.warsh) to scratchpad
- [ ] Save `fatiha_cosmic` output to scratchpad
- [ ] Save exhaustive receipt to scratchpad
- [ ] Back up all 15 source files to scratchpad (content preservation)

## Verification checklist

All commands use `.venv/bin/python` (never bare `python3`).

- [ ] `.venv/bin/python -m research.cqrf.ml.fatiha_master`: 24/24 model checks + 30/30 cosmic checks
- [ ] `.venv/bin/python -m research.cqrf.ml.fatiha_master --reading nafi.warsh`: same under Warsh
- [ ] `.venv/bin/python -m research.cqrf.qmath`: 2 suras, 39 claims, 42 results, 40 Lean theorems
- [ ] `.venv/bin/python -m pytest research/cqrf/qmath/tests/test_qmath.py -q`: 66+ passed, 0 errors
- [ ] `.venv/bin/python -m pytest research/cqrf/tests/ -q`: all pass (test_fatiha_model, test_fatiha_page, test_missing_elements updated)
- [ ] fatiha_page.py generates HTML without import error
- [ ] No import errors across the codebase: `grep -rn 'from.*fatiha_model\|from.*fatiha_cosmic\|from.*fatiha_protocol\|from.*fatiha_sound\|from.*fatiha_math' research/ --include='*.py' | grep -v fatiha_master | grep -v __pycache__` returns only files in "stays separate" that have been updated
- [ ] Model output matches pre-merge baseline (JSON diff of build() for both readings)
- [ ] Exhaustive receipt digest matches pre-merge receipt

## Result, 2026-12-25

Built as `research/cqrf/ml/fatiha_master.py` (2564 lines). The 15 originals are moved, not deleted:
`_archive/fatiha_premerge_2026-12-25/replaced/`. Full backup with checksums and the saved original outputs are beside them.

- Same output as the originals: 42 of 42 (model in all 20 readings; report, checks, open points, protocol and symbols in 4; page; demonstrations).
- 24/24 model checks and 30/30 cosmic checks in both declared readings. Grid cells, endings and fibres unchanged.
- The receipt digest does NOT match the pre-merge one, on purpose: one check was replaced (below). Every other field is equal.
- Not carried over: `MengerCut`, `_vertex_connectivity` and the second `IndependenceWitness`, replaced by `global_gate`,
  `vertex_connectivity` and the stricter witness. `extension_views` names its intersection "in every extension", not ijmāʿ.
- Corrected: the chains to ʿĀṣim were "certified" on a citation with no stored passage. They are now `necessary_only`, UNVERIFIED, and an open point.
- Corrected: `--exhaustive --check` compares with a saved receipt. It used to compare a fresh build with itself.
- Found beyond this spec: `fatiha_exhaustive.check` would have replaced the formula checker `check`; it is now `check_exhaustive`.
- For review: the Mālikī fibre prefers counting the basmala; Ansari's Mālikī ruling says it is not a verse. Shown as an open point, not settled.
- For review: `TAWATUR_MIN_K = 4` is a modelling assumption with no source on file.

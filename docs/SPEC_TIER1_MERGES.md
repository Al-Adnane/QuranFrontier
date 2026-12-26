# Specification — Tier 1 duplicate merges + `_coin_minima` correction

**Date:** 2026-12-25 · **Status:** DRAFT — awaiting approval (spec first, approval second, build third)
**Scope:** three verified duplicate clusters + the `_coin_minima` site list for `SPEC_MASTER_QURAN_MODEL.md`.
**Standing rules:** explicit paths only; never `git add -A`; no deletions without approval; originals untouched until the shim phase is approved; no behavior change.

Evidence basis: AST rescan (1,691 project `.py` files, report `py_merge_report.tsv` in temp) re-verified this session by direct AST-dump comparison.

---

## Cluster 1 — `VerseConceptMapper` (308 lines, identical AST)

- Canonical: `data/quran/corpus_extraction/ontology/verse_concept_mapper.py` (346 lines) — it has the test (`test_verse_concept_mapper.py`, same directory).
- Duplicate: `research/science/quran/quranic_studies/models/verse_concept_mapper.py` (357 lines) — no other references in repo (grep: only the two files + the data-side test).
- Merge: replace the science copy's class body with a re-export shim:
  `from data.quran.corpus_extraction.ontology.verse_concept_mapper import VerseConceptMapper`
  keeping any science-local wrappers that differ (verify at build time by diff; files differ only in imports/wrappers per rescan).
- Gate: `pytest data/quran/corpus_extraction/ontology/test_verse_concept_mapper.py` green before and after; import check of the science path.

## Cluster 2 — traditions twin networks (14 classes + 5 functions, ~600 lines)

Pairs (verified identical classes, e.g. catuskoti: `FourValuedTensor` 23l, `FourValuedEmbedding` 25l, `CatuskotiLogic` 62l, `ParaconsistentReasoner` 46l, `TruthValueDynamics` 38l):
- `core/islamic/traditions/analysis/catuskoti_network.py` ↔ `.../analysis/models/frontier/catuskoti_network.py`
- `.../analysis/p_adic_network.py` ↔ `.../analysis/models/frontier/p_adic_network.py`
- `.../analysis/sufi_imaginal_network.py` ↔ `.../analysis/models/frontier/sufi_imaginal_network.py`

Twin files differ by ~15 lines each (imports/docstrings). Canonical side: **to be decided at approval** —
recommendation: the `analysis/models/frontier/` copies, because `core/islamic/traditions/analysis/models/` is the
tree the cleaning plan's Phase 4 proposes to quarantine (torch scaffold); the top-level `analysis/*.py` copies are
the surviving location. Opposite choice also defensible; approval must name one.
Merge: non-canonical twin becomes a re-export shim. Gate: `test_spiritual_traditions.py` (forward-smoke) green;
no other importers exist outside the traditions tree (verify by grep at build time).

## Cluster 3 — MASTER_ALGORITHMS ↔ strategic_reasoning (7 identical classes, not 6)

Verified identical: `AdaptationModel`, `StrategicDiscipline`, `LogicalChain`, `NarrativeAnalysis`,
`ScenarioModel`, `EfficiencyOptimization`, `PatternMatch` (7–9 lines each) between
`research/algorithms/MASTER_ALGORITHMS_CONSOLIDATED.py` (1,847 lines) and
`research/bulma_engine/core/strategic_reasoning.py` (426 lines).
(The rescan table says "6 identical classes" but lists 7 names; AST check confirms 7.)
Canonical: `research/bulma_engine/core/strategic_reasoning.py` (single-purpose module; MASTER file keeps
re-export shims for the seven names). Gate: import checks both paths; bulma tests if present.

## Addendum — `_coin_minima` sites for SPEC_MASTER_QURAN_MODEL.md §3

Verified definition sites (9), correcting the master spec's list (which wrongly included
`extraction_bounds.py` and `quran_semantic_interlingua._coin_minima`):

Exact-signature family `f(d_max) -> List[int]` (5): `quran_math_translator.py:72`,
`quran_interlingua.py:348`, `validate_interlingua_surah.py:34`, `research/scripts/baqarah_full_record.py:55` (`coin_minima`),
`research/scripts/verify_math_translation.py:36` (`coin_minima`) — plus `research/scripts/baqarah_math_table.py:32`
(near-duplicate of baqarah_full_record; verify body equality at build time).

Variant signatures (not drop-in mergeable without caller changes):
`quran_corpus_object.py:146` (method, `-> int`), `quran_meaning_to_math.py:314` (`-> int`),
`quran_semantic_interlingua.py:317` (`_coin_value(d) -> int`).

Master-spec correction: replace the §3 `_coin_minima` row's file list with the above; canonical helper
takes `d_max` and returns the full list; the three `int`-returning variants become thin wrappers
(`_coin_minima(d) ` → `[d]` lookup) only with their callers' tests green.

## Execution order (after approval)

1. Cluster 1 (highest value, test exists) → gate → commit explicit paths.
2. `_coin_minima` exact-family consolidation into master spec build (when master is built) — variants last.
3. Cluster 3 (small, low risk).
4. Cluster 2 (after canonical-side decision; coordinate with cleaning-plan Phase 4).

Rollback for every cluster: `git checkout -- <shim file>` (originals preserved in git).

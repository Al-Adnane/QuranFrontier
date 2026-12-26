# MD superseded archive — 2026-12-25

Instruction: read all md files, update/merge, keep only latest versions.
Method: reversible moves only (mirrored paths), no deletions, no commits, concurrent-process dirty files untouched. Canonical latest versions remain in place.

## Canonical (kept)

- Project state: `docs/FUNCTIONING_MODEL.md` (2026-12-25) — supersedes STATE_OF_THE_ART/ACHIEVED/completion reports
- Fatiha prose: `research/cqrf/FATIHA_SETTLED.md` (2026-12-24), `docs/FATIHA_FORMAL_ARTIFACT.md` (2026-12-25); model output via `fatiha_model.build()` supersedes assembled dumps
- Plans: latest dated plan per line stays (`2026-03-18-quran-5phase-full-integration.md`, FrontierQu v4 mega-execution)


## Correction during execution (2026-12-25)

`research/cqrf/STATE_OF_THE_ART.md` and `research/cqrf/ACHIEVED.md` were moved, then
**restored in place** (archive copies removed): `core/facts.py` provenance tuples and
`tests/test_facts.py` / `test_frameworks_and_review.py` read them directly, and moving
them broke those tests (FileNotFoundError). Both now carry a SUPERSEDED banner pointing
to `docs/FUNCTIONING_MODEL.md`. Net moved: 26 files. Tests re-run green (22 passed).

## Moved (superseded)

| Original path | Archived path | Bytes | SHA256[:12] |
|---|---|---|---|
| `docs/reports/BUILD_COMPLETE_SYSTEM_IMPLEMENTATION.md` | `_archive/md_superseded_2026-12-25/docs/reports/BUILD_COMPLETE_SYSTEM_IMPLEMENTATION.md` | 20782 | 320a8aa88ae8 |
| `docs/reports/A+B+C_TASKS_FINAL_COMPLETION.md` | `_archive/md_superseded_2026-12-25/docs/reports/A+B+C_TASKS_FINAL_COMPLETION.md` | 10303 | 8144ef2e4f45 |
| `docs/reports/IMPLEMENTATION_SUMMARY.md` | `_archive/md_superseded_2026-12-25/docs/reports/IMPLEMENTATION_SUMMARY.md` | 12131 | 1ed0a686810c |
| `docs/reports/LAUNCH_BRIEFING_PHASE_2.md` | `_archive/md_superseded_2026-12-25/docs/reports/LAUNCH_BRIEFING_PHASE_2.md` | 13252 | c2019a2a17de |
| `docs/reports/ENSEMBLE_ROADMAP_IMPLEMENTATION_COMPLETE.md` | `_archive/md_superseded_2026-12-25/docs/reports/ENSEMBLE_ROADMAP_IMPLEMENTATION_COMPLETE.md` | 14577 | cd4f25242190 |
| `docs/reports/FORMALIZATION_COMPLETION_REPORT.md` | `_archive/md_superseded_2026-12-25/docs/reports/FORMALIZATION_COMPLETION_REPORT.md` | 18144 | 468e7b36a4c1 |
| `docs/reports/EXTRACTION_STATUS_MARCH_15_2024.md` | `_archive/md_superseded_2026-12-25/docs/reports/EXTRACTION_STATUS_MARCH_15_2024.md` | 16204 | 313a6f98ef1e |
| `docs/verification/VERIFICATION_COMPLETE_REPORT.md` | `_archive/md_superseded_2026-12-25/docs/verification/VERIFICATION_COMPLETE_REPORT.md` | 10120 | d333289c2440 |
| `docs/verification/CODE_INTEGRATION_VERIFIED_COMPLETE.md` | `_archive/md_superseded_2026-12-25/docs/verification/CODE_INTEGRATION_VERIFIED_COMPLETE.md` | 7931 | 04a8c98f52ae |
| `docs/models/ALL_MODELS_TRAINED_COMPLETE.md` | `_archive/md_superseded_2026-12-25/docs/models/ALL_MODELS_TRAINED_COMPLETE.md` | 6439 | bacd2bc148ac |
| `docs/models/META_PRINCIPLES_EXECUTION_COMPLETE.md` | `_archive/md_superseded_2026-12-25/docs/models/META_PRINCIPLES_EXECUTION_COMPLETE.md` | 7663 | 6bf26ee2db9d |
| `docs/models/MODEL_IMPROVEMENTS_COMPLETE.md` | `_archive/md_superseded_2026-12-25/docs/models/MODEL_IMPROVEMENTS_COMPLETE.md` | 8967 | 9017e1d225a2 |
| `docs/models/P1_P7_IMPLEMENTATION_INDEX.md` | `_archive/md_superseded_2026-12-25/docs/models/P1_P7_IMPLEMENTATION_INDEX.md` | 12682 | 5f6091d46131 |
| `core/nomos/docs/FINAL_100_PERCENT_COMPLETE_ALL_PROJECTS.md` | `_archive/md_superseded_2026-12-25/core/nomos/docs/FINAL_100_PERCENT_COMPLETE_ALL_PROJECTS.md` | 10822 | b95223a494ba |
| `core/nomos/docs/IMPLEMENTATION_PLAN_COMPLETE.md` | `_archive/md_superseded_2026-12-25/core/nomos/docs/IMPLEMENTATION_PLAN_COMPLETE.md` | 9447 | 7fc26dc24312 |
| `research/cqrf/FATIHA.md` | `_archive/md_superseded_2026-12-25/research/cqrf/FATIHA.md` | 39629 | 81464cc24d60 |
| `research/cqrf/FINAL_FATIHA.md` | `_archive/md_superseded_2026-12-25/research/cqrf/FINAL_FATIHA.md` | 17670 | 97cfabeb07e9 |
| `docs/superpowers/plans/2026-03-15-quran-frontier-complete-integration.md` | `_archive/md_superseded_2026-12-25/docs/superpowers/plans/2026-03-15-quran-frontier-complete-integration.md` | 40664 | 0f0ca8410b03 |
| `docs/superpowers/plans/2026-03-16-comprehensive-corpus-extraction.md` | `_archive/md_superseded_2026-12-25/docs/superpowers/plans/2026-03-16-comprehensive-corpus-extraction.md` | 25794 | 8b39951f461f |
| `docs/superpowers/plans/2026-03-16-comprehensive-corpus-enhancement-full.md` | `_archive/md_superseded_2026-12-25/docs/superpowers/plans/2026-03-16-comprehensive-corpus-enhancement-full.md` | 25251 | e2669f10a86e |
| `docs/superpowers/plans/2026-03-17-fix-extract-wire.md` | `_archive/md_superseded_2026-12-25/docs/superpowers/plans/2026-03-17-fix-extract-wire.md` | 45328 | e4b11a13d615 |
| `docs/superpowers/plans/2026-03-17-quran-20-extractors.md` | `_archive/md_superseded_2026-12-25/docs/superpowers/plans/2026-03-17-quran-20-extractors.md` | 85546 | 1df62e0a4ac1 |
| `docs/superpowers/plans/2026-03-18-5-phase-quran-corpus.md` | `_archive/md_superseded_2026-12-25/docs/superpowers/plans/2026-03-18-5-phase-quran-corpus.md` | 83487 | c769d1af8dae |
| `core/nomos/docs/superpowers/plans/2026-03-12-frontierqu-v3-implementation.md` | `_archive/md_superseded_2026-12-25/core/nomos/docs/superpowers/plans/2026-03-12-frontierqu-v3-implementation.md` | 63935 | 361a98850df4 |
| `core/nomos/docs/plans/2026-03-11-frontierqu-v3-extensions.md` | `_archive/md_superseded_2026-12-25/core/nomos/docs/plans/2026-03-11-frontierqu-v3-extensions.md` | 88691 | 27e458790799 |
| `core/nomos/docs/plans/2026-03-11-frontierqu-v2-implementation.md` | `_archive/md_superseded_2026-12-25/core/nomos/docs/plans/2026-03-11-frontierqu-v2-implementation.md` | 51180 | 8e0547951f77 |

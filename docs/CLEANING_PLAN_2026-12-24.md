# Cleaning Plan — QuranFrontier

**Date:** 2026-12-24 · **Status:** PROPOSED — awaiting approval · **Scope:** this folder only

## 0. Measured state (evidence, 2026-12-24)

- HEAD `9cd042d2`. A concurrent process is active: it committed 4+ times during this
  session and carries **36 uncommitted modified files** (incl. `research/cqrf/core/model.py`,
  `discipline_map.py`, 9 test files, `research/science/__init__.py`, the E(2) artifact).
- **268 unstaged deletions**: 159 from the Dec-23 pseudoscience quarantine + 109
  verified-empty `__init__.py` removed 2026-12-24. The 159 = 151 `.py` ghosts + 8 asset
  files, named: `docs/DEEP_ANALYSIS_NOVEL_IDEAS.md`, `docs/commercial_frontier_products.md`,
  `docs/frontier_concepts_expansion.md`, `docs/models/NOVEL_AND_DISRUPTIVE_MODELS_COMPLETE_SCAN.md`,
  and 4 patent drafts `docs/patents/PA-04-substrate-entanglement-chsh.tex`,
  `PA-22-quantum-verse-circuit.tex`, `PA-35-quantum-inspired-tafsir.tex`,
  `PA-36-topos-theoretic-quranic-analysis.tex`. All 159 have their moved content inside
  `_archive/pseudoscience_2026-12-23/` under mirrored paths — **including the 22 models-tree
  files** (alchemy/divination/emerging/quantum) an earlier draft of this plan wrongly said
  were missing. Correction verified 2026-12-24.
- **`status.showUntrackedFiles=no` is set in git config** — plain `git status` hides every
  untracked file. All state checks in this plan must run with `--untracked-files=all`.
- **259 test files repo-wide** (data/quran 63 · research/cqrf 53 · core/nomos 40 ·
  research/science 39 · core/islamic 38 · research/math 14 · deliverable 6 · dist 3 ·
  core/products 2 · core/hadith 1). Many cannot collect in this environment (torch,
  fastapi, joblib, z3 absent) — the baseline must record per-suite collection state, not
  just pass counts.
- **Disk state**: `dist/` 167 MB (gitignored, untracked — the 3 test files under
  `dist/fatiha-model` are NOT tracked; verified `git ls-files 'dist/*'` = 0) ·
  `research/cqrf/build/` 904 KB (gitignored, untracked) · `output/` tracked artifacts
  (e.g. `CQRF_SYSTEMIC_002_1-10.tex`) — in scope only as quarantine-adjacent records.
- On-disk tracked `.py`: **1,508** — SUBSTANTIAL 970 · MODERATE 312 · THIN 151 · STUB 75 ·
  EMPTY 0 · BROKEN 0. Duplicate content groups: 2 (harmless).
- **Phantom dependencies**: ~132 files import packages that do not exist in this folder
  (`frontierqu` 126 refs, `frontier_models` 83, `corpus_connector` 79, `substrates` 27):
  research/science 80 files · core/islamic 27 (`quran_core/src` tree) · core/nomos 24 ·
  data/quran 1 (`corpus_extraction/qurashi_enricher.py`).
- **torch**: 586 import refs, not installed. The `core/islamic/traditions/analysis/models/`
  tree is **192 files** of template-generated scaffold (e.g. `CubismNetwork` — "Inspired by:
  Cubist Art"). Outside references are **string-only** (a docstring in
  `research/scripts/patents/_specs_h.py`; path strings in
  `core/infra/deploy/huggingface_space/src/data_loader.py`) — no code imports the tree.
- **Orphans (155)**: 2 intentional compat shims (`research/cqrf/frontier.py`,
  `math_frontier.py`) · 16 directly-executed scripts (`research/scripts`, though
  `audit/*` inputs are missing — `_audit/inventory.json` does not exist) · 3 substantial
  unattached modules in the credible core (`analyse_all.py`, `fillable.py`,
  `per_verse_taxonomy.py`) · remainder in scaffold/speculative areas.
- **93 files** carry TODO/FIXME/NotImplementedError/placeholder markers.
- **Stale "51" labels**: `research/cqrf/ml/baqarah_model.py`,
  `research/cqrf/core/per_verse_taxonomy.py` (+ grep sweep at execution).
- **Credible areas verified clean** of phantom deps: `research/cqrf`, `data/quran`
  (except `qurashi_enricher.py`).
- Pre-existing test failure (not cleaning's doing): `test_e2_groups_and_riwayat`
  (`test_baqarah_model.py:329`). Collection errors: joblib missing ×2, z3 python module missing.
- Phase 3/4/5 targets checked against the 36 modified files: **no overlap** (verified today;
  re-verify at execution).
- Temp-dir scan artifacts were cleaned by the OS; Phase 0 regenerates them into `_audit/`.

## Safety rules (apply to every phase)

1. Stage **explicit paths only** — never `git add -A`; never push. Commit with the
   pathspec form `git commit -m "..." -- <explicit paths>` so a concurrent process's
   staged files can never be swept in; after each commit, verify the other process's
   modified files are still uncommitted.
2. **Never touch the 36 modified files** or the concurrent process's commits. Before each
   phase: re-check `git status --short --untracked-files=all` + `git log` (plain `git
   status` hides untracked files — `status.showUntrackedFiles=no` is set in this repo's
   config). "Tree moved" = any change to HEAD **or** to the 36 dirty files; if so, pause
   and report.
3. Every removal = **move to `_archive/`** (reversible on disk) **plus a committed deletion**.
   Verify the content list (paths + sizes) before moving. User approval per phase.
4. Back up untracked content (`tar` of `_archive/`) before any phase that could affect it.
5. **Test gate after every phase**: identical to the Phase-0 baseline — no new failures
   **and no new collection errors**. The baseline covers the full repo sweep (259 test
   files), not just `research/cqrf`; suites that cannot collect in this environment
   (torch/fastapi/joblib/z3 absent) are recorded as pre-existing-uncollectable and must
   not change state. Known pre-existing failures are tracked, not silently absorbed.
6. One phase = one commit, explicit paths, message references the phase.
7. Stop conditions: any test regression, unexpected git state, or content not on this plan's
   lists → stop and report.
8. No git-history rewriting. No changes outside this folder.
9. The Phase-0 baseline is pinned to: HEAD sha + exact pytest command(s) + environment
   (`QURAN_TAFSIRCENTER_DB` unset → DB-dependent tests skip; skip counts recorded).
   Any phase that changes environment or command re-records the baseline first.

## Phases

### Phase 0 — Snapshot & baseline (no mutation except one .gitignore line)
- Record HEAD sha, full `git status --short --untracked-files=all`, tar `_archive/` to temp.
- Add `_audit/` to `.gitignore` (one line, the only mutation) so scan artifacts don't add
  invisible untracked noise.
- Regenerate scan artifacts into `_audit/`: per-file TSV, orphan list, phantom-dep list,
  marker list. (`_audit/` is also where `research/scripts/audit/*` expects
  `inventory.json` — regenerating that inventory is a separate task, not conflated.)
- Record the full test baseline: repo-wide collection sweep over all **259** test files
  (`--collect-only` pass + full run of every collectable suite), with
  `QURAN_TAFSIRCENTER_DB` unset (DB-dependent tests skip; record skip counts). Log
  per-suite collection state and pre-existing failures/errors verbatim (joblib ×2,
  z3 module absent, `test_e2_groups_and_riwayat`).
- Inventory disk state (record only, no action): `dist/` 167 MB ignored ·
  `research/cqrf/build/` 904 KB ignored · `output/` tracked artifacts.
- Gate: none (read-only).

### Phase 1 — Finalize the empty-init removal (109 files, work already done & verified)
- Evidence in hand: 94/109 resolve as namespace packages, 0 broken (15 unverifiable due to
  missing torch/fastapi parents — pre-existing); test suite identical to baseline.
- Action: stage exactly those 109 paths; commit `chore: remove 109 verified-empty __init__.py (namespace-safe)`.
- Gate: suite == baseline. Rollback: `git revert` that commit.
- Decision needed: none.

### Phase 2 — Finalize the Dec-23 quarantine (159 deletions + `_archive` decision)
- **Decision point A (yours):** track `_archive/` in git, or leave it untracked?
  - Recommend **track**: makes the quarantine permanent and visible, survives hard resets;
    the content already lives in git history either way.
  - Alternative: leave untracked + Phase-0 tar backup.
- Action: stage the 159 deletion paths (+ `_archive/` if tracking); commit
  `chore: commit pseudoscience quarantine (2026-12-23 audit moves)`.
  The 159 include the 22 models-tree ghosts (alchemy/divination/emerging/quantum) —
  their moved content already sits in `_archive/.../core/islamic/traditions/analysis/
  models/` (verified 2026-12-24, correcting an earlier claim in this plan). Phase 2
  finalizes all of it, so Phase 4 moves only the 192 files on disk.
- Gate: suite == baseline; quarantined modules no longer importable from original paths.
- Note: old commits still contain the original content — by design (no history rewriting).

### Phase 3 — Stale-label fixes (label-only, additive)
- Grep sweep for "51 sciences" / "51-row" / stale taxonomy counts; fix found occurrences
  (currently `baqarah_model.py`, `per_verse_taxonomy.py`) to dynamic (`len(TAXONOMY)`) or 57.
- Pre-check at execution: none of the targets among the concurrent process's modified files.
- No artifact rebuild (pipeline step, separate task).
- Gate: grep clean; suite == baseline.

### Phase 4 — Quarantine the torch scaffold models tree (192 files)
- Pre-check: read `data_loader.py` around its string references — if those paths are loaded
  at runtime by the HF-space deployment, flag to you before moving (the `_specs_h.py`
  reference is docstring-only and safe).
- Pre-check 2: the 22 previously-deleted files in this tree (alchemy/divination/emerging/
  quantum) are **finalized in Phase 2**, not here — they are part of the 159 and their
  content already sits in `_archive/`. This phase moves only the 192 files on disk.
- Action: `git mv`-equivalent: move `core/islamic/traditions/analysis/models/**` →
  `_archive/quarantine_2026-12-24/models_torch_scaffold/`; commit deletions (+ archive per
  Decision A).
- Gate: suite == baseline. **Your approval with the exact 192-file list before the move.**
- Alternative if declined: leave in place + status note in `_audit/report.md`.

### Phase 5 — Phantom-dependency clusters (~132 files; per-cluster decision)
| Cluster | Files | Recommendation |
|---|---|---|
| research/science (frontierqu et al.) | 80 | **Leave + document** — already tier-labelled; the labelling system is the mechanism |
| core/nomos | 24 | **Leave + document** — self-declared "DESIGN PHASE", not junk |
| core/islamic/quran_core/src | 27 | **Investigate first**: what references `quran_core` from credible code? If nothing, quarantine the `src` subtree |
| data/quran `qurashi_enricher.py` | 1 | **Investigate individually** — credible area; check whether the phantom import is in an optional branch (`try/except`) or fatal |
- Gate per action: suite == baseline. No removal without your per-cluster choice.

### Phase 6 — Orphan dispositions (no deletions recommended)
- `research/cqrf` 3 files (`analyse_all.py`, `fillable.py`, `per_verse_taxonomy.py`):
  **keep** — highest evidence-density content in the repo; `per_verse_taxonomy.py` gets the
  Phase-3 label fix; optional `__main__` guards later = separate task.
- Shims (`frontier.py`, `math_frontier.py`): **keep** — intentional backward-compat.
- `research/scripts` 16: **keep** — directly executed; record that `audit/*` inputs are
  missing (`_audit/inventory.json`); regenerating the inventory = separate task.
- Remaining orphans: resolved by Phase 4/5 decisions or left in place with the list in `_audit/`.

### Phase 7 — Triage report (no code changes)
- `_audit/report.md`: 93 marker files by area (classify NotImplementedError as guardrail vs
  gap); 75 STUB (keep — docstring inits + conftest anchors); 151 THIN (keep — legitimate);
  884 "used but no direct test pairing" with the crude-heuristic caveat; 2 duplicate groups.

### Phase 8 — Final verification & completion note
- Full suite == baseline; `git status` shows only intended changes; append a completion
  section to this document (final shas, counts, date).

## Scope declaration

**In scope:** finalizing the two already-made deletion batches (Phases 1–2); label-only
code edits (Phase 3); quarantine of the models scaffold tree (Phase 4); per-cluster
decisions on phantom-dependency files (Phase 5); orphan dispositions and triage reports
(Phases 6–7, no deletions).

**Out of scope, declared not silent:**
- `dist/` (167 MB) and `research/cqrf/build/` (904 KB): gitignored, untracked local
  artifacts. Deletion would be irreversible (not in git) — disk-hygiene item only,
  requires its own explicit approval; not part of this plan.
- `output/` and other tracked non-.py content (docs, data, `.tex`, `.lean`): no cleaning
  decisions in this plan beyond finalizing the 8 quarantine asset deletions (Phase 2).
- The concurrent process's 36 modified files and any commits it makes.
- Git history (no rewriting), other folders, environment/dependency installation.

## Explicit non-goals

- No history rewriting — quarantined content remains in old commits; if distribution
  hygiene is the concern, that is a separate conversation.
- No `_archive` deletion. No installing torch/fastapi/etc. as part of cleaning
  (environment setup is separate). No touching the concurrent process's files.
- No fixing `test_e2_groups_and_riwayat` here — separate spec-driven task (E(2) v2 work).
- No changes outside QuranFrontier.

## Approval model

Approve the plan → Phase 0 runs (read-only), Phase 1 executes (no new decision), then pause
at **Decision A** (Phase 2), pause before **Phase 4** with the exact file list, pause at
**Phase 5** per-cluster choices. Phase 3 proceeds on the label-only approval. Phases can
also be approved individually.

## Estimated scope

- Files moved: 192 (Phase 4) + up to ~51 (Phase 5, pending decisions)
- Files edited (labels only): ~3–5 (Phase 3)
- Commits: up to 6, all explicit paths, none pushed
- Tests: never reduced; baseline recorded before and after every phase

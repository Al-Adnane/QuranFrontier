# The functioning model — verified state, 2026-12-25

Re-read end to end and executed. Numbers below are from this run, not docstrings.

## Entry points (all exit 0)

| Command | Result |
|---|---|
| `python3.14 -m research.cqrf.ml.fatiha_model` | 24/24 checks pass, 11 open points published |
| `python3.14 -m research.cqrf.ml.fatiha_cosmic` | 27/27 checks pass (1 SyntaxWarning, cosmetic) |
| `python3.14 -m research.cqrf.ml.fatiha_exhaustive --check` | ok, digest `5fef5944…`, no drift |
| `python3.14 -m research.cqrf.ml.baqarah_model` | 286 verses, 6,117 words, 57 sciences, 14,626 claims (286 FACTUAL / 14,302 ATTRIBUTED / 38 ABSTAIN), buildHash `7b588af4…` (matches the hash recorded in STATE_OF_THE_ART) |
| `pytest research/cqrf/tests research/cqrf/qmath/tests` | 749 passed, 47 skipped, 2 failed → both diagnosed and fixed this run (below); targeted reruns green (baqarah 27, exhaustive 8, missing-elements 30). Full suite not re-run after the fixes. |

## Architecture (data flow)

1. **Stores** (`core/store_paths.py`, `qmath/store.py`): local JSON/SQLite under `data/` + `research/cqrf/data/`;
   tafsircenter DB resolved via `QURAN_TAFSIRCENTER_DB`, else `data/external/quran_tafsircenter.db`,
   else `~/.cache/tafsir-mcp/quran.db` (fallback added this run).
2. **Record layer** (`core/record_layers.py`, `core/layers.py`): per-verse records; 20 riwāyāt derived live
   from `qeraat_info`; discipline evidence only with a named source; computed layers carry `verdict: null`.
3. **Type kernel** (`qmath/`): `records.py` (Grade poset, `__float__` raises), `layers.py` (57 layers typed),
   `kernel.py` (Z3 Prover: sat/entails/minimal cores), `dispute.py` (Dung semantics,
   inclusion-maximal `preferred()`), `formula.py` (signature/formulas).
4. **Fātiḥa model** (`ml/fatiha_model.py`): hand-translated formulas per verse×layer (7×31), sound computed
   from marks, pauses from al-Sarrāj snapshot, conclusions re-proved with minimal cores
   (`_rechecked`: every premise in a core is necessary), commentator conflicts shown not settled.
   `verify()` recomputes 24 checks from the model itself; `open_points()` publishes 11 known gaps.
5. **Additive layers** (not wired into `build()`): `fatiha_cosmic` (extension views, two-stage admission),
   `fatiha_exhaustive` (EXACT/OPEN/Ω partition + digest), and the six missing-element modules
   (`isnad_menger`, `institution`, `ars_confluence`, `typed_dispatch`, `silence_atlas`,
   `extraction_bounds`, `ijma_filter`, `span_certificates`, `school_quotient`) — 30 tests.
6. **Baqarah E(2) object** (`ml/baqarah_model.py` + `e2_sections.py`): (V,W,S,X,Π) over 286 verses,
   guardrail-checked on every record, deterministic build hash.
7. **Guardrails** (`core/guardrails.py`, `agent/epistemic.py`): unsafe fields rejected on sight;
   R1–R4 epistemic refusals enforced in code.
8. **Lean** (`research/math/formal/`, 9 files): kernel-built (`CQRFMath` lakefile target, oleans present,
   zero `sorry`); `QuranKernel.lean` generated but in no lakefile (orphan).

## Epistemic partition (what kind of claim each part is)

- **Proved by solver:** consistency of formulas with each commentator, conclusions with minimal cores.
- **Checked against stored sources:** quotations, text identity, pause placement, iʿrāb links.
- **Computed:** sound weights/syllables, Parikh fibers, riwāyāt statuses, deck kernel.
- **Learned (unreviewed):** QMT-1.0 meaning fields — formal layer exact, meaning layer `scholarlyReview: not performed`.
- **Asserted, not proved:** protocol axioms with quotations; Ω catalogue (tafwīḍ/taʾwīl/attention-marker, no stance).
- **Open/?:** 11 published open points in the Fātiḥa model; no isnād dataset (Menger demo is synthetic);
  no extraction sample (error bounds machinery exists, no bound claimed over any real population).

## Fixes made during this re-read

1. `core/store_paths.py`: cache fallback for the tafsir DB — `record_layers` previously returned zero
   qiraat rows on this machine, silently making every riwāya `unverified` in the E(2) object.
2. Rebuilt `BAQARAH_MATH_EXPLANATION.json` (hash `7b588af4…` after the 2026-12-25 record rebuild).
3. `test_fatiha_exhaustive`: stale hardcoded check count 27 → `>= 27` with equality to total (now 30).

## Doc consolidation (2026-12-25)

Per instruction to read all Markdown and keep only latest versions: 26 superseded
files (completion reports, older plan generations, assembled Fatiha dumps) were
moved reversibly to `_archive/md_superseded_2026-12-25/` with a manifest (paths,
sizes, SHA-256 prefixes). `STATE_OF_THE_ART.md` and `ACHIEVED.md` stay in place
with SUPERSEDED banners because `core/facts.py` and tests read them. Excluded from
the merge by design: `.claude/skills/` (synced tooling), `data/external/`
(third-party), and generated reports under `research/science/ops/artifacts/`.
No commits made; concurrent-process dirty files untouched.

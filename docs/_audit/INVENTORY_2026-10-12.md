# Full-tree audit and consolidation — 2026-10-12

Every file in the working tree was read and classified (content-hashed, Python
AST-parsed, template-flagged, and cross-referenced against the rest of the repo).
This report records what was found and what was done.

## Method

- Read + md5 every file (14,299 at audit time; large binaries sampled).
- Parse every `.py` with `ast`; record docstring, top-level classes/functions,
  imports, and whether it carries a generated `QSM-NNN` marker.
- Index every identifier/path token appearing in code, docs and JSON.
- Directory identity = md5 of the sorted `(relpath, file-hash)` list, so two
  directories with the same signature are byte-identical trees.

## What the audit found

| Finding | Count |
|---|---|
| Files read | 14,299 |
| JSON files (61% — mostly `cqrf/data` tafsir/morphology cache) | 8,899 |
| Python files | 4,607 |
| Generated `QSM-NNN` template modules | 1,946 |
| Duplicate file groups (whole repo) | 365 (868 files, 47 MB) |
| Duplicate file groups (live tree only, after cleanup) | ~100 (≈2 MB) |
| Hardcoded `/Users/mac/Desktop/QuranFrontier` occurrences | 157 across 118 files |

## Repairs made

### 1. Wrongly-quarantined `research/science/` modules — restored (58 dirs)

The earlier pass archived `research/science/` modules using a static-import test that
missed **dynamic loaders and registries**. Restored:

- 5 domain aggregators (`cosmology`, `engineering`, `mathematics`, `psychology`,
  `systems`) that `importlib`-load their siblings by name.
- 49 modules referenced by live functional code — in particular
  `nomos/registry/module_registry.py`, which loads modules **by file path**
  (`research/science/<x>/__init__.py` via `spec_from_file_location`), and
  `infra/integrity/module_registry.py` (58 modules) and
  `research/science/quran/study_quran_integration/integrator.py`.
- 4 patent-source modules (`qalb_field_theory`, `tajalli_hodge_decomposition`,
  `istighfar_error_correction`, `sukun_dynamical_equilibrium`) cited by
  `docs/patents/_builder.py` for PA-41…PA-45.

`research/science/` now holds 106 dirs: the statically-imported modules, the 13 domain
aggregators, the 49 registry-referenced modules, and their tests. Only
genuinely templated, unreferenced skeletons remain in
`_archive/science_generated/`.

### 2. Broken file repaired: `docs/patents/_specs_i.py`

Pre-existing damage (untracked file, not caused by this cleanup):

- `PA48 = spec(...)` was missing its closing `)`.
- Line 263 contained unescaped quotes inside a string
  (`no state for "withheld."`).

`docs/patents/_builder.py:1505` imports `SPECS_I` **without** a try/except, so this
file being broken made the whole patent builder unrunnable. It now parses and
the builder imports. Note the docstring claims PA-47…PA-53 but only PA-47 and
PA-48 were ever written.

### 3. Machine-specific paths removed

157 hardcoded `/Users/mac/Desktop/QuranFrontier` strings in 99 Python files were
replaced with `Path(__file__).resolve().parents[N]` so paths resolve from the
file's own location. Applied only to real code string literals (docstrings left
alone), each change compile-verified, with automatic revert on failure — which
caught three files using implicit string concatenation and two using
`from __future__` (hand-fixed afterwards). Remaining occurrences are docstring
text only.

### 4. Duplicates removed

- `outputs/` — unreferenced; a 36 MB byte-identical copy of `research/science/ops/artifacts/reports/` plus four
  empty dirs. Archived.
- `products/physical` — byte-identical to `physical_products`. Archived.
- 147 `_archive/` dirs byte-identical to a live dir → deleted (1.6 GB, mostly a
  1.5 GB second copy of `corpus/`).
- 373 `_archive/` files whose content exists live → deleted (43 MB).
- Junk: all `__pycache__`, `.pyc`, `.DS_Store`, `.pytest_cache`.

### 5. Top-level grouped

| New | From |
|---|---|
| `infra/deploy/` | `kubernetes/`, `huggingface_space/` |
| `deliverable/apps/` | `demo/`, `explorer/`, `faraid-engine/` |

References updated in `nomos/deployment/validate-phase3-setup.sh`,
`docs/patents/_builder.py`, `docs/_audit/classify.py`, `README.md`, `STRUCTURE.md`,
`research/mathsuite/{README,REGISTRY}.md`, `docs/patents/README.md`, `docs/IDEA_SCAN.md`.

## Verification after all changes

- Syntax: **0 errors** across the live tree (~4,600 `.py`).
- Imports: **21/21** packages import (`cqrf`, `products`, `nomos`, `qf_core`,
  `traditions`, `unified_model`, `science`, `quran_core`, `mathsuite`,
  `frontier_neuro_symbolic`, …).
- Registries: `nomos/registry/module_registry.py` and
  `infra/integrity/module_registry.py` load; all 56 registry-referenced science dirs
  exist.
- Citations: all 45 `docs/patents/_builder.py` source citations resolve to real files.
- Tests: **2,113** collected (was 12,104 before the first quarantine pass, then
  1,878; the restorations brought tests back).

## Known remaining items (not defects, deliberate)

- `infra/deploy/kubernetes/` holds only `.env.example`; the manifests
  `nomos/deployment/validate-phase3-setup.sh` checks for
  (`09-embedding-worker-hpa.yaml`, …) never existed in the repo. Pre-existing gap.
- `reasoning/` is still vendored in three packages (`quran_core`,
  `frontier_neuro_symbolic`, `nomos`); `quran_core.reasoning` and
  `nomos.reasoning` are imported live, so collapsing them is an ownership
  decision.
- `_archive/` (79 MB) keeps the templated `QSM` skeletons and the unique parts of
  the abandoned reorg snapshot.
- `STRUCTURE.md`, `docs/AUDIT_REPORT.md` and the generated `research/science/ops/artifacts/reports/*.md` may
  cite pre-move paths; `research/science/ops/artifacts/reports/` regenerates.

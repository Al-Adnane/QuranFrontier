# Consolidation Specification v1

**Status**: Specification (non-breaking, pre-implementation)  
**Scope**: CLI, data catalogue, manifest extension, archival pattern  
**Date**: 2026-12-26  
**Purpose**: Single entry point, visible state machine, race-condition safety

---

## 1. Single CLI Entry Point

### Design Principle
One `cqrf` command surface with subcommands. All existing tools folded under it.

### Proposed Interface

```bash
# Data queries (read-only)
cqrf verse <reference>              # Q2:286, Q39:5, etc. → all layers
cqrf analyse <reference> <layer>    # Q2:286 → meaning, grammar, letter-math, etc.
cqrf prove <formula>                # Lean proof check
cqrf fawasil <surah>                # Separators / divisions
cqrf mutashabih <keyword>           # Ambiguous/repeated phrases
cqrf state <surah>                  # Layer coverage for one surah

# Operations (read-write, gated)
cqrf agent [--mode=ask|analyse|prove]  # Launch autonomy.py agent
cqrf check [--fix]                     # Validate all receipts, optionally repair
cqrf export <format>                # CSV, JSON, Lean, all-layers

# Admin (dev only)
cqrf rebuild <surahs>              # (1 1 7), (5 1 120), etc. — no mutation without --force
cqrf coverage [--json]             # Layer breadth report
cqrf catalog [--update]            # Regenerate CATALOG.md from disk state
```

### Mapping to Existing Tools

| Command | Current Location | Handler |
|---------|------------------|---------|
| `cqrf verse` | `tools/verse.py:meaning()` | Route to qmath layer dispatcher |
| `cqrf analyse` | `tools/analyse.py` | Existing; wrap with CLI |
| `cqrf prove` | `tools/proof.py` / Lean gate | Existing; CLI wrapper |
| `cqrf agent` | `agent/autonomy.py:run()` | Existing; expose as subcommand |
| `cqrf check` | (new) MANIFEST checker | See §3 |
| `cqrf rebuild` | `tools/build_corpus.py` | Gate with `--force`, log to manifest |
| `cqrf coverage` | `qmath/output/COVERAGE.json` | Render; add `--json` flag |
| `cqrf catalog` | (new) Scanner | See §2 |

### Implementation: `tools/cqrf_cli.py`

```python
import click
from pathlib import Path

@click.group()
def cli():
    """Quran Core Reasoning Framework — unified interface."""
    pass

@cli.command()
@click.argument('reference')  # Q2:286, 2:286, etc.
def verse(reference):
    """Retrieve all layers for a verse."""
    from .verse import meaning
    # Normalize reference, dispatch to all 57 layers
    result = meaning(reference)
    click.echo(result)

@cli.command()
@click.argument('reference')
@click.option('--layer', default='all', help='Specific layer or "all"')
def analyse(reference, layer):
    """Analyze a verse across one or all layers."""
    from .analyse import analyse_verse
    result = analyse_verse(reference, layer=layer)
    click.echo(result)

@cli.command()
@click.argument('formula')
def prove(formula):
    """Verify formula with Lean."""
    from ..qmath.kernel import Prover
    # Route to Lean gate
    result = Prover.verify(formula)
    click.echo(result)

@cli.command()
@click.option('--mode', default='ask', help='ask|analyse|prove')
def agent(mode):
    """Launch autonomy agent."""
    from ..agent.autonomy import run
    run(mode=mode)

@cli.command()
@click.option('--fix', is_flag=True, help='Repair detected issues')
def check(fix):
    """Validate all receipts against manifest."""
    from .manifest import validate_all
    result = validate_all(repair=fix)
    click.echo(result)

@cli.command()
@click.option('--update', is_flag=True, help='Regenerate from disk')
def catalog(update):
    """Display or update data catalogue."""
    from .catalogue import render
    if update:
        from .catalogue import regenerate
        regenerate()
    result = render()
    click.echo(result)

@cli.command()
@click.argument('surahs', nargs=-1)  # (1 1 7), (5 1 120)
@click.option('--force', is_flag=True, help='Force rebuild (logs to manifest)')
def rebuild(surahs, force):
    """Rebuild specific surahs (dev only)."""
    if not force:
        raise click.UsageError("Use --force to confirm")
    from .build_corpus import build
    # Log to manifest before starting
    for s_range in surahs:
        s, start, end = map(int, s_range.split())
        result = build(s, start, end)
        click.echo(result)

if __name__ == '__main__':
    cli()
```

---

## 2. Data Catalogue (`research/cqrf/data/CATALOG.md`)

### Design Principle
Every file classified as **input**, **receipt**, or **stray**. Regenerable from disk state via scanner.

### Schema

```markdown
# CQRF Data Catalogue

**Generated**: 2026-12-26 02:00  
**Scanner**: tools/catalogue.py v1  
**Drift check**: MD5(file list)

## Inputs (user/external; stable)

| File | Owner Module | Purpose | Type | Digest |
|------|--------------|---------|------|--------|
| `chapters.json` | Quranic index | Surah/ayah boundaries | JSON | `abc123…` |
| `STORES.json` | Store interface | Resource registry | JSON | `def456…` |
| `ansari_*.json` (N files) | Quranic scholar | Ansari commentary extracts | JSON | `ghi789…` |
| `hadith_quotations.json` | Hadith layer | Quoted ḥadīth references | JSON | `jkl012…` |
| `waqf_tiers_snapshot.json` | Textual marks | Waqf (pause) positions | JSON | `mno345…` |
| `naskh_makki.json` | Revelation context | Naskh/Makki metadata | JSON | `pqr678…` |

**Total inputs**: N files, M MB  
**Mutation**: None expected (but watch for concurrent writes)

---

## Receipts (generated; versioned)

| File | Generator Module | Purpose | Write Command | Check Command | Digest |
|------|------------------|---------|----------------|---------------|--------|
| `quran_index.json` | Index builder | Verse register | `cqrf catalog --update` | `cqrf check quran_index` | `stu901…` |
| `problem_*.json` (4 files) | Math solver | Open problem evidence | `cqrf rebuild --force` | `cqrf check problems` | `vwx234…` |
| `millennium_specs.json` | Spec generator | Millennium problem specs | (absorbed in rebuild) | `cqrf check millennium` | `yza567…` |
| `quran_math_translator_metrics.json` | Coverage scanner | Layer/surah matrix | `cqrf coverage --json` | `cqrf check coverage` | `bcd890…` |
| `surah_NNN_*.json` (110 files) | Build corpus | Surah data (5–114) | `cqrf rebuild` | `cqrf check surahs` | `efe123…` (per file) |

**Total receipts**: P files, Q MB  
**Mutation**: Via explicit `cqrf` commands; logged to manifest

---

## Stray Output (temporary; should relocate)

| File | Current Owner | Should Be | Action |
|------|---------------|-----------|--------|
| `rh_evidence_2026-12-26.json` | (unknown—01:20 write) | `problems/millennium/rh_evidence.json` | Move to problems/ archive |
| `bsd_evidence_2026-12-26.json` | (unknown—01:20 write) | `problems/millennium/bsd_evidence.json` | Move to problems/ archive |
| `millennium_literature.json` | (unknown—01:18 write) | `receipts/millennium_literature.json` | Move to receipts/ |

**Action**: Reclassify after concurrent writer finishes (see §4).

---

## Layer Status Summary

| Layer | Modeled Cells / Total | Coverage % | Status |
|-------|----------------------|------------|--------|
| Letter math | 6,236 / 6,236 | 100% | ✅ Complete |
| Grammar | 6,172 / 6,236 | 97.0% | ✅ Complete |
| Meaning formula | 17 / 6,236 | 0.27% | ⚠️ Sparse (Ω for 6,219) |
| (45 other layers) | (varies) | (18.1% avg) | 🔴 Mostly Ω |

**Layer breadth**: 15/57 layers carry data (26.3%)

---

## Commands Reference

```bash
# Regenerate this catalogue
cqrf catalogue --update

# Validate against manifest
cqrf check
cqrf check --fix  # Repair (move stray, verify digests)

# View current state
cat research/cqrf/data/CATALOG.md
```

---

## 3. Extended Manifest (`STORES.json` extension)

### Design Principle
One source of truth for all file state: inputs, receipts, stray, deleted.

### Schema Extension

```json
{
  "version": "2.0",
  "lastUpdated": "2026-12-26T02:00:00Z",
  "stores": { ... },  // Existing
  
  "manifest": {
    "inputs": [
      {
        "file": "chapters.json",
        "type": "input",
        "owner": "index",
        "digest": "abc123...",
        "size": 1024,
        "mtime": "2026-01-01T00:00:00Z",
        "mutable": false
      },
      ...
    ],
    
    "receipts": [
      {
        "file": "surah_005_1_120_cqrf.json",
        "type": "receipt",
        "generator": "build_corpus",
        "command": "cqrf rebuild 5 1 120",
        "digest": "def456...",
        "size": 2048,
        "mtime": "2026-12-26T01:22:30Z",
        "builtFrom": ["chapters.json", "ansari_*.json"],
        "checkCommand": "cqrf check surah_005"
      },
      ...
    ],
    
    "stray": [
      {
        "file": "rh_evidence_2026-12-26.json",
        "mtime": "2026-12-26T01:20:15Z",
        "owner": "unknown",
        "action": "move to problems/millennium/"
      }
    ],
    
    "deleted": [
      {
        "file": "surah_001_1_7_cqrf.json",
        "deletedAt": "2026-12-26T01:25:00Z",
        "reason": "Rebuild interrupted; surahs 1–4 never finished"
      }
    ]
  }
}
```

### Validation Logic (`tools/manifest.py`)

```python
def validate_all(repair=False):
    """Check all files against manifest."""
    manifest = json.load(open('STORES.json'))['manifest']
    
    issues = []
    
    # Check inputs exist and digests match
    for inp in manifest['inputs']:
        path = Path('data') / inp['file']
        if not path.exists():
            issues.append(f"Input missing: {inp['file']}")
        elif hash_file(path) != inp['digest']:
            issues.append(f"Input digest mismatch: {inp['file']}")
    
    # Check receipts exist and are valid
    for rec in manifest['receipts']:
        path = Path('data') / rec['file']
        if not path.exists():
            issues.append(f"Receipt missing: {rec['file']}")
        elif hash_file(path) != rec['digest']:
            issues.append(f"Receipt digest mismatch: {rec['file']}")
    
    # Flag stray files
    for stray in manifest['stray']:
        issues.append(f"Stray file: {stray['file']} → action: {stray['action']}")
    
    if repair and issues:
        # Execute reclassification (move stray, etc.)
        for stray in manifest['stray']:
            reclassify(stray)
        # Regenerate receipts for missing files
        rebuild_missing(manifest)
    
    return {
        'valid': len(issues) == 0,
        'issues': issues,
        'repaired': repair
    }
```

### Commands

```bash
# Validate
cqrf check
# Output: {valid: true|false, issues: [...]}

# Validate and repair
cqrf check --fix
# Output: {valid: true, issues: [], repaired: true, actions: [...]}
```

---

## 4. Archival Pattern (`_archive/`)

### Design Principle
Nothing deleted; superseded files move to versioned archive with manifest.

### Structure

```
_archive/
├── MANIFEST.json               # Archive index (like root MANIFEST)
├── 2026-12-25/
│   ├── MANIFEST.md
│   ├── surah_001_1_7_v1.json
│   ├── surah_002_1_286_v1.json
│   └── README.md               # Why these were archived
└── 2026-12-26/
    ├── MANIFEST.md
    ├── build_corpus_interrupted_surahs_1-4.txt
    └── README.md
```

### Archive Entry

```markdown
# Archive: 2026-12-25

**Reason**: Superseded by v2.0 build  
**Files**: surah_001, surah_002, surah_003, surah_004  
**Previous Digest**: (SHA256 of each)  
**New Digest**: (SHA256 of replacement)  
**Regenerable**: Yes — via `cqrf rebuild 1 1 7` (Fātiḥa)  

## Why
Build v1 had incomplete layer matrix (21/57 layers). Replaced by v2 with consistent field structure across all 110 surahs.

## Recovery
```bash
cp _archive/2026-12-25/surah_001_1_7_v1.json research/cqrf/data/surah_001_1_7_cqrf.json
cqrf check --fix
```

---

## 5. Race Condition Safety

### Problem
Concurrent writer at 01:18–01:25 created 110 files, then interrupted. Surahs 1–4 missing; state unknown.

### Solution: Three-Phase Synchronization

**Phase 1: Wait & Observe** (now)
- Do NOT rebuild anything
- Monitor manifest for mutations
- Record file list + digests every 5 minutes
- If stable for 30 min → Phase 2

**Phase 2: Lock & Catalogue** (after stable)
- Run `cqrf catalogue --update` (read-only scan)
- Extend manifest with file states
- Identify stray/incomplete files
- Commit catalogue to git

**Phase 3: Rebuild Missing** (after lock)
- Rebuild only 4 missing surahs (1–4)
- Run full test suite
- Run `cqrf coverage`
- Commit rebuilt files + receipt updates

### Manifest Entry (per rebuild)

```json
{
  "file": "surah_001_1_7_cqrf.json",
  "builtAt": "2026-12-26T02:30:00Z",
  "command": "cqrf rebuild 1 1 7",
  "reason": "Recovered from interrupted build (Phase 3)",
  "digest": "new_hash...",
  "dependencies": ["chapters.json", "ansari_*.json", ...],
  "testsPassed": true
}
```

---

## 6. Implementation Checklist

### Stage 1: Specification (this document)
- [ ] Approve CLI design
- [ ] Approve catalogue schema
- [ ] Approve manifest extension
- [ ] Approve archival pattern

### Stage 2: Scanner & Catalogue (non-breaking)
- [ ] Implement `tools/catalogue.py` (scanner + regenerator)
- [ ] Generate `research/cqrf/data/CATALOG.md`
- [ ] Add to git (read-only; regenerated on demand)
- [ ] Test: `cqrf catalogue --update` → matches disk state

### Stage 3: CLI Wrapper (non-breaking)
- [ ] Implement `tools/cqrf_cli.py` (all subcommands)
- [ ] Route to existing modules (verse, analyse, prove, agent, rebuild)
- [ ] Add `--help` for each subcommand
- [ ] Test: `cqrf verse Q2:286` → all layers

### Stage 4: Manifest Extension (non-breaking)
- [ ] Extend `STORES.json` with manifest block
- [ ] Implement `tools/manifest.py` (validator + repair)
- [ ] Test: `cqrf check` → valid
- [ ] Test: `cqrf check --fix` → stray files reclassified

### Stage 5: Archive Setup (optional, low-priority)
- [ ] Create `_archive/` directory structure
- [ ] Add `.gitignore` for versioned subdirs
- [ ] Document recovery procedure
- [ ] Add archive cleanup script (keep 3 versions)

### Stage 6: Rebuild Missing (after Stage 1–4)
- [ ] Wait for concurrent writer to stabilize
- [ ] Run Phase 2: `cqrf catalogue --update` + manifest lock
- [ ] Run Phase 3: `cqrf rebuild 1 1 7` (Fātiḥa) + tests
- [ ] Commit rebuilt surahs + manifest updates

---

## 7. Success Criteria

✓ Single entry point: `cqrf <cmd>` replaces all tool calls  
✓ Visible state: `cqrf check` → all files accounted for  
✓ Safe rebuild: manifest prevents race conditions  
✓ Archival: superseded files never deleted  
✓ Regenerable: catalogue + rebuild commands are idempotent  
✓ No breaking changes: existing code paths still work  

---

## 8. Timeline (estimated)

| Stage | Effort | Duration | Blocker |
|-------|--------|----------|---------|
| Spec approval | — | — | User decision |
| Scanner + CLI | 4 hrs | 2026-12-26 ~05:00 | None |
| Manifest extension | 2 hrs | 2026-12-26 ~07:00 | Scanner done |
| Archive setup | 1 hr | 2026-12-26 ~08:00 | Optional |
| Phase 2 (lock) | 0.5 hrs | After 30-min stability window | Concurrent writer stable |
| Phase 3 (rebuild) | 1 hr | 2026-12-26 ~10:00 | Phase 2 done |

**Total (Stages 1–4 + rebuild)**: ~8.5 hours wall time (mostly waiting for stability)

---

## 9. Open Questions

**Q1**: Should the manifest live in `STORES.json` or a separate `MANIFEST.json`?  
**A** (proposed): Extend `STORES.json` (single source of truth) but separate the `manifest` block so it can be read/written independently.

**Q2**: Should `cqrf check --fix` auto-repair, or just report?  
**A** (proposed): Report only by default; `--fix` explicitly opts in.

**Q3**: After rebuild, should old surahs 1–4 be archived or deleted?  
**A** (proposed): Archive to `_archive/2026-12-26/` with recovery docs.

**Q4**: How often should `cqrf catalogue --update` regenerate the catalogue?  
**A** (proposed): On-demand only (no auto-regeneration); committed to git after each Phase 2.

---

## 10. Approvals

- [ ] Architecture (you)
- [ ] Timing (you)
- [ ] Go/no-go for implementation (you)

---

## 11. Fact-check and implementation status (2026-12-26, measured)

### Corrections to this spec

- **CLI already exists, and it is argparse, not click.** `research/cqrf/tools/cqrf_cli.py`
  has 9 subcommands (`verse`, `analyse`, `prove`, `fawasil`, `mutashabih`, `state`,
  `export`, `serve`). The files named in §1's mapping (`tools/verse.py`, `tools/analyse.py`,
  `tools/proof.py`, `tools/manifest.py`) do not exist.
- **`cqrf prove`** needs `--sources` (`ml/certify.prove(formula, sources, reading)`);
  `qmath.kernel.Prover` has no `verify` method (its API: `prove`, `entails`, `sat`,
  `cores`, `redundant`, `orbits`, `symmetries`).
- **`cqrf agent`** real signature is `autonomy.run(surah, ayah, *, online=True,
  question=None)` — there is no `--mode=ask|analyse|prove`.
- **`cqrf rebuild`** takes `SURAH START END`, not `(5 1 120)` tuples.
- **`quran_math_translator_metrics.json`** is the QMT-1.0 model's evaluation metrics, not a
  coverage matrix. Coverage is `research/cqrf/qmath/output/COVERAGE.json`, regenerated by
  `python3.14 -m research.cqrf.qmath.coverage`.
- **`STORES.json`** is `{"schemaVersion": 2, "stores": [6 store objects]}` and is rewritten
  by `tools/store_manifest.py` from its `STORES` list; a `manifest` block inside it would be
  wiped on the next regeneration. The file manifest therefore lives in `CATALOG.json`.
- **`millennium_literature.json` is not stray**: `problems/millennium/tooling/arxiv_scan.py`
  writes it (`--write` / `--check`); it is a receipt.
- **No root `MANIFEST.json`**; `_archive/` has dated dirs (`pseudoscience_2026-12-23`,
  `mathfix_2026-12-25`, …) but no `_archive/2026-12-25/surah_001_1_7_v1.json`.
- **110/114 sūrah receipts exist (5–114); 1–4 are missing** — confirmed.

### Implemented (non-breaking)

| Piece | Where | Notes |
|---|---|---|
| Catalogue scanner + writer + checker | `research/cqrf/tools/catalogue.py` | schema `C-1.0`; `--write` → `data/CATALOG.md` + `data/CATALOG.json`; `--check` exits 1 on drift/stray/unclassified/gaps; `--fix` moves only listed stray files and refreshes the catalogue (never rebuilds, never deletes) |
| CLI extension | `research/cqrf/tools/cqrf_cli.py` | added `catalog [--update|--check]`, `check [--fix]`, `agent S A [--offline] [--question]`, `coverage [--json]`, `rebuild S A B --force`; argparse kept; store guard skipped for admin commands |
| Catalogue artefact | `data/CATALOG.md`, `data/CATALOG.json` | digest `5a4a3756…`: 18 inputs, 128 receipts (incl. 110 sūrah files), 3 stray, 0 unclassified, 4 missing expected receipts; `cache/` excluded |
| Tests | `research/cqrf/tests/test_consolidation.py` | 5 tests on a temp fixture (classification, hashing, check/fix, markdown, CLI wiring) |

### Deviations from the draft (deliberate)

- No `tools/manifest.py`: validation lives in `catalogue.py` (`scan`/`check`/`fix`).
- File manifest is `CATALOG.json`, not a block inside `STORES.json` (see above).
- `--fix` does not rebuild missing receipts; a rebuild stays an explicit gated command.
- `--update` is the write flag on `catalog` (as in §1), not on `catalogue`.

### Current state (expected to be non-OK until Phase 3)

`cqrf check` reports 3 stray (`rh_evidence_2026-12-26.json`, `bsd_evidence_2026-12-26.json`,
old `surah_002_1_286_cqrf.json.gz`) and 4 missing receipts (sūrahs 1–4). `--fix` was not
executed (Phase 1 of §5: wait for the concurrent writer); it will move the evidence files to
`problems/millennium/evidence/` and the old `.gz` to `_archive/2026-12-26/`. Rebuilding
sūrahs 1–4 remains Phase 3.

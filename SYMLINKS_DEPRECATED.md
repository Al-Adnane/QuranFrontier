# Legacy symlinks — RESOLVED 2026-10-12

The 5-pillar layout (`data/ core/ research/ deliverable/ docs/`) is canonical.
The 9 root symlinks this file used to list (`quran`, `corpus`, `hadith`,
`islamic`, `nomos`, `products`, `infra`, `cqrf`, `_archive`) **have been
removed** — the codemod below was executed, not deferred to the 90-day
deadline.

## What was done

1. **Imports rewritten** — 249 files converted from legacy to canonical paths
   (`from cqrf.x` → `from research.cqrf.x`, `from quran.x` → `from data.quran.x`,
   `from islamic.x` → `from core.islamic.x`, …). Zero legacy imports remain.
2. **Package markers added** — `core/`, `research/`, `data/`, `deliverable/`,
   `core/islamic/`, `core/infra/` gained the `__init__.py` files the
   restructure had missed (14 test modules failed to import without them).
3. **Symlinks removed** — all 9 root links deleted.
4. **Inner symlinks repaired** — 18 broken links (pointing at pre-move targets)
   were repointed; 3 whose targets had moved were corrected.
5. **Root `__init__.py` markers** kept for `conftest.py`'s `sys.path` setup.

The CI checks this file described now pass by construction: no file imports a
legacy path, and there are no legacy links to resolve.

## Canonical layout

```
data/         corpora (quran/, corpus/, corpus_compressed/, _archive/)
core/         code packages (nomos/, islamic/, hadith/, products/, infra/)
research/     math + science (cqrf/, science/, math_framework/, algorithms/, bulma_engine/)
deliverable/  apps + physical_products
docs/         documentation (incl. patents/)
```

# _archive

Cold storage is **tarballs only** (gitignored via `*.tar.gz`), so archived
content no longer shows up in `ls`, `find`, or `grep` runs over the project.

| Tarball | Contents |
|---|---|
| `_archive_2026-10-12.tar.gz` | 38 MB, 5,202 entries — main consolidation sweep |
| `products_generated_2026-10-12.tar.gz` | 107 generated product scaffolds from `products/` (regenerable via `products/generator.py` reading `products/catalog.py`) |
| `output_obsolete_2026-10-12.tar.gz` | 292 KB, superseded generated artifacts removed from output/ |
| `hadith_hadith_nested_2026-10-12.tar.gz` | 9 KB, the stale nested `hadith/hadith/data/` duplicate |
| `docs_data_orphaned_2026-10-12.tar.gz` | orphaned docs/data (`asbab.json`, `verses.json`) |
| `empty_shells_2026-10-12.tar.gz` | empty `nomos_*` shells |
| `phantom_cross_domain_2026-10-12.tar.gz` | phantom cross-domain stub |
| `placeholder_stubs_2026-10-12.tar.gz` | deceptive one-line stubs |
| `recovered_2026-10-12.tar.gz` | recovered live modules |
| `stale_docs_2026-10-12.tar.gz` | stale docs |
| `vacuous_tests_2026-10-12.tar.gz` | 58 test files whose asserts were all bare `assert True` |

## Restoring

Restore everything, in place:

```bash
cd /Users/mac/Desktop/QuranFrontier
tar xzf _archive/products_generated_2026-10-12.tar.gz  # recreates ./_archive/products_generated_2026-10-12/
cp -r _archive/products_generated_2026-10-12/* products/  # restore live tree
```

Or inspect a single member without extracting:

```bash
tar tzf _archive/products_generated_2026-10-12.tar.gz | head
```

Or regenerate from source instead (preferred — no archive needed):

```bash
python3 -m products.generator
```

`*.tar.gz` is in `.gitignore`, so the tarballs are not version-controlled.

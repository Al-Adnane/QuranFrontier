# Legacy symlinks — 90-day deprecation (expires 2026-01-10)

The 5-pillar layout (`data/ core/ research/ deliverable/ docs/`) is canonical.
These 9 root symlinks exist only for backward compatibility and will be removed:

| Legacy path | Canonical target | Codemod |
|---|---|---|
| `quran` | `data/quran` | `s/\bquran\//data\/quran\//g` |
| `corpus` | `data/corpus` | `s/\bcorpus\//data\/corpus\//g` |
| `_archive` | `data/_archive` | `s/_archive\//data\/_archive\//g` |
| `hadith` | `core/hadith` | `s/\bhadith\//core\/hadith\//g` |
| `islamic` | `core/islamic` | `s/from islamic\./from core.islamic./; s/import islamic\./import core.islamic./` |
| `nomos` | `core/nomos` | same pattern as islamic |
| `products` | `core/products` | same pattern as islamic |
| `infra` | `core/infra` | same pattern as islamic |
| `cqrf` | `research/cqrf` | `s/from cqrf\./from research.cqrf./; s/import cqrf\./import research.cqrf./` |

CI enforces: (a) all 9 links resolve, (b) no new code imports legacy paths
(`grep -rE '^(from|import) (quran|hadith|cqrf|islamic|nomos|products|infra)\.' --include='*.py' data core research deliverable`
must return nothing for files created after 2026-10-12 — grandfathered imports stay green until the codemod lands).

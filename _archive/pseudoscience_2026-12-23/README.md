# Quarantine — speculative frameworks, 2026-12-23

This directory holds material removed from the live tree after the audit in
`docs/PSEUDOSCIENCE_AUDIT.md`. Nothing here is deleted; the manifest records every source path.

## What is here

| Group | Reason |
|---|---|
| `research/science/**` 55 module directories | Named after advanced mathematics (quantum field theory, geometric Langlands, renormalization group, Hodge decomposition, topos theory, cohomology, symplectic/tropical/operadic jurisprudence, knot theory of isnād, p-adic Qur'an, rhetorical thermodynamics, …) without the object those theories require being defined. Many carry the project's own "TIER 2 — NOT VALIDATED / speculative" label. |
| `core/islamic/traditions/analysis/models/{alchemy,divination,emerging,quantum}` | Alchemy, astrology/geomancy/numerology/runes/tarot, FTL/multiverse/Dyson sphere/time travel, quantum "models". |
| `docs/frontier_concepts_expansion.md`, `commercial_frontier_products.md`, `DEEP_ANALYSIS_NOVEL_IDEAS.md`, `docs/models/NOVEL_AND_DISRUPTIVE_MODELS_COMPLETE_SCAN.md` | Idea-dump documents with unsourced projections ("90%+ accuracy", "$330M ARR") and borrowed-mathematics analogies. |
| `docs/patents/PA-04`, `PA-22`, `PA-35`, `PA-36` | Claims invoking quantum-mechanical effects (CHSH/Bell, quantum circuits) on classical text; utility concern flagged for counsel. |

## Restore

`MANIFEST.json` lists `from` (original path) and `to` (path here). To restore one item:

```bash
mkdir -p "$(dirname "$from")" && mv "$to" "$from"
```

## Not quarantined

The `research/cqrf/` core (verified), the remaining `research/science` domains (not adjudicated),
the formal-logic religion networks (catuṣkoṭi, Jain seven-valued, etc.), and the remaining patent
filings (legal review pending).

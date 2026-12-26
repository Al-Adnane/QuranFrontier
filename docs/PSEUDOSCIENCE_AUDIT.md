# Pseudoscience audit — 2026-12-23

**Scope:** the whole repository, requested after an external due-diligence report (pasted 2026-12-23).
**Method:** every claim in the report was checked against the code or data it names; then the tree was
scanned by name and by the modules' own epistemic labels; confirmed speculative material was
quarantined to `_archive/pseudoscience_2026-12-23/` with a manifest.

---

## 1. Fact-check of the report

### Tier A claims (the credible work) — checked against the repo

| Claim | Verdict | Evidence |
|---|---|---|
| P10 correction: BEST theorem, Lean proof `phi_three_not_injective` | **verified** | `research/math/formal/DeckKernel.lean:84`; `research/cqrf/core/deck_kernel.py` |
| Raḥmān refrain 31 verses, 55:13–55:77 found unaided | **verified** | `research/cqrf/MODEL.md:483`; `ALGORITHM.md:168` |
| 2,748 directed citation edges | **verified** | `MODEL.md:418`; `ALGORITHM.md:169` |
| Al-Sarrāj waqf: 6,315 resolved over 3,739 verses | **verified** | `research/cqrf/data/waqf_tiers_snapshot.json` |
| Naskh audit: 26 confirmed by quoted verse | **verified** | `STATE_OF_THE_ART.md:117` |
| Naskh total "26 Ibn Ḥazm + 169 Makkī = 183 distinct" | **wrong arithmetic** | 189 spans read, 169 distinct verses (`naskh_makki.json`); 26 + 169 = **195**, not 183 |
| von Neumann − Shannon gap 0.65–1.13 bits | **verified** | `MODEL.md:313` |
| CHSH max \|S\| = 0.769 over 285 verses, 0 violations | **verified** | `MODEL.md:320` |
| P9 sliding-window monoid correction | **verified** | `MODEL.md:165–186` |

### Tier B claims (the speculative layer)

| Claim | Verdict | Evidence |
|---|---|---|
| Quantum Maqāṣid Field Theory borrows AQFT vocabulary | **verified** | docstring: "C*-algebras… superselection sectors"; self-labelled "TIER 2: NOT VALIDATED" |
| Geometric Langlands for fiqh | **verified** | docstring names `Bun_G(C_fiqh)`, a "fiqh curve", no definitions |
| RG flow for fiqh / ijmāʿ | **verified** | `ijma_renormalization_group.py`, "Speculative — mathematical connection unproven" |
| "Quantum isnād verification / Bell inequality, QuantumNarrator" | **wrong** | that module is a **Bayesian network** over narrator reliabilities; no CHSH or Bell anywhere in the directory. (The CHSH control lives, correctly, in `research/cqrf/core/quantum_info.py`.) |
| i'jāz thermodynamics score contradicts guardrails | **verified** | `ijaz_score` computed in `ijaz_discriminator`; `guardrails.py:20` forbids `ijaz_score` |
| MorphoSpeech "90%+ accuracy" | **verified** | `commercial_frontier_products.md:34`, no study cited |
| "$330M ARR by Year 5" | **verified** | `commercial_frontier_products.md:620` |
| "46 patent filings" | **wrong** | **49** PA files (49 `.tex`, 48 `.pdf`) |
| "200+ models" scan | **partly** | file exists; 61 headings; the claim of 200+ is not a count of implemented models |

---

## 2. Whole-folder scan

Scan rule: a module is a quarantine candidate if its directory name in `research/science` carries a
borrowed-theory marker (quantum, Langlands, renormalization, Hodge, topos, cohomology, conformal,
free energy, cymatic, fractal, ergodic, symplectic, operadic, tropical, knot, crystallography,
hydrodynamics, multiverse, FTL, Dyson, spectral, p-adic, morphogenetic, ijaz, …), or it is one of
the fantasy domains (alchemy, divination, emerging: FTL/multiverse/Dyson/time-travel), or it is one
of the four flagged docs or four flagged patents.

**Moved to `_archive/pseudoscience_2026-12-23/`: 71 targets, 163 files.**

| Group | Count |
|---|---|
| `research/science/**` speculative modules (55 dirs) | 129 files |
| `core/islamic/traditions/analysis/models/{alchemy,divination,emerging,quantum}` | 19 files |
| `docs/{frontier_concepts_expansion,commercial_frontier_products,DEEP_ANALYSIS_NOVEL_IDEAS}.md` + `docs/models/NOVEL_AND_DISRUPTIVE_MODELS_COMPLETE_SCAN.md` | 4 files |
| `docs/patents/PA-{04,22,35,36}` (.tex + .pdf) | 8 files |

Nothing was deleted. `_archive/pseudoscience_2026-12-23/MANIFEST.json` records each source path and
file count; `README.md` explains restore.

## 3. What was NOT touched, and why

- **`research/cqrf/`** — the verified core: corpus, receipts, Lean layer, open-problem ledger.
- **`research/science/ops/benchmark`, `corpus/`, `applied/`, `biology`, `chemistry`, `medicine`,
  `neuroscience`, `climate`, `physics` (non-quantum)** — not adjudicated here; some may be genuine
  modelling. They keep their own "Tier 1/2/3" labels in `research/science/__init__.py`.
- **The remaining `analysis/models/*` domains** (agri, bio, chem, econ, med, …) and the
  `*_network.py` religion-logic encodings (catuṣkoṭi, Jain seven-valued, etc.) — the former need
  domain review, the latter are actual formal logics and were not removed.
- **Other patents** — legal review, not a scientific verdict. Only the four with the utility
  problem described in the report (quantum claims on classical text) were quarantined.

## 4. Verification after quarantine

`research/cqrf` tests: **498 passed, 51 skipped**. One pointer test failed after the move and was
fixed at its source: `research/cqrf/ml/baqarah_model.py` listed three quarantined modules as
`relatedModules`; those pointers now resolve to the archive path, and the test that checks every
pointer exists passes again. `core/nomos/registry/module_registry.py` still names moved modules;
its loader returns `None` on a missing file (known follow-up).

## 5. Open follow-ups

1. Re-point `core/nomos/registry/module_registry.py` entries for moved modules (currently missing
   files, tolerated).
2. Decide whether the rest of `research/science` (its own `__init__.py` calls 49 frameworks
   "proposed, not established") belongs in the live tree or in the archive.
3. Have counsel triage the remaining 45 patents before any prosecution spend.
4. Correct the three wrong statements in the external report if it is circulated further:
   patent count (49), quantum-isnad characterisation (Bayesian, not Bell), naskh arithmetic.

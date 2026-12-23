# Specification & Verification Document — CQRF Source Integration

**Purpose:** authorise implementation of the 16-source integration plan.  
**Status:** DRAFT — awaiting Adnane's approval before any code is written.  
**Date:** 2026-12-23  

---

## 1. Findings from investigation

### 1a. Baseline tests
- 32 passed, 7 skipped, 0 failures on `test_model.py`, `test_discipline_map.py`, `test_layers_merge.py`.
- Two pre-existing import errors unrelated to this work: `z3` (optional for Fātiḥah proofs) and `joblib` (optional for ML translator).
- **Constraint:** any implementation must leave this baseline unchanged.

### 1b. The tafsircenter SQLite (primary local store)
- Path: `data/external/quran_tafsircenter.db` (CC BY 4.0)
- **Currently absent** on disk — `DB.exists()` returns `False`.
- When present it provides: `word_content_irab`, `word_content_sarf`, `word_content_rasm`, `qeraat_info`, `ayah_content_tajweed`, `ayah_content_nozool` — covering `irab`, `sarf`, `rasm`, `qiraat`, `tajwid`, `asbab` (201 verses).
- Stale `DISCIPLINE_METHOD` entries: `irab`, `tajwid`, `qiraat`, `rasm` still say "not modelled" or "declared_only" in some paths. These are retrieval gaps caused by the absent store, not conceptual gaps.

### 1c. Session MCPs vs. pipeline Python
- `mcp__quran__*` and `mcp__tafsir__*` are **session-level MCP tools** — available to Claude interactively but **not callable from Python pipeline code**.
- The earlier claim "zero integration effort" was wrong. They require no new code **during a Claude session** but add nothing to the Python pipeline until wrapper code is written.
- Recommendation: register them in `sources.py` with `status: "session-only"` and document the distinction; write Python wrappers only if the pipeline needs them.

### 1d. Map file corrections (already applied 2026-12-23)
Seven ID errors corrected in `open_source_api_map.md`:
- 5 fake discipline IDs removed (`mutlaq_muqayyad`, `muhkam_mutashabih`, `wujuh_nazair`, `isnah`, `translations`, `irab_tilawah`, `seerah_tarikh`) — wait, 7 total:
  - `mutlaq_muqayyad` → replaced with `ijaz`
  - `muhkam_mutashabih` → renamed to `muhkam`
  - `wujuh_nazair` → renamed to `wujuh`
  - `isnah` → replaced with `mawdui`
  - `translations` → replaced with `qisas`
  - `irab_tilawah` → replaced with `amthal`
  - `seerah_tarikh` → replaced with `aqsam`
- Tier groupings in the map **do not match** DISCIPLINES; MODEL.md is authoritative.
- `ijaz` guardrail confirmed: `discipline_map.py` marks it `NOT_REPRESENTABLE`; miracle-scoring is forbidden.

---

## 2. Proposed changes

### 2a. `sources.py` extensions (no second registry)

Add all 16 resources to the existing `LOCAL` and `NETWORK` dicts. Each entry gains a `disciplines` field (list of DISCIPLINES IDs) and a `licence` field. A new test will verify every ID in every `disciplines` field exists in `DISCIPLINES`.

**New LOCAL entries** (require download/clone first):

| Key | Path | Disciplines | Licence | Size est. |
|-----|------|-------------|---------|-----------|
| `tanzil_waqf` | `data/external/tanzil/` | waqf, rasm, fawasil, makki_madani, asmaa_suwar | Permissive (attribution) | ~15 MB |
| `mutashabihat` | `data/external/mutashabihat/` | mutashabih_lafz | CC0 | ~500 KB |
| `asbab_dataset` | `data/external/asbab_nuzul/` | asbab | MIT | ~2 MB |
| `meibassam_quran` | `data/external/meibassam/` | tafsir_mathur, tafsir_ray, tabaqat_mufassirin | MIT | ~200 MB |

> ⚠️ **HEQ-Werdk-Open is excluded from LOCAL**: its licence is CC BY-NC 4.0, which prohibits commercial use. CQRF is a possible commercial product (see ideas.md). **Decision needed: approve HEQ integration?** Until approved it remains listed in the map but not integrated.

**New NETWORK entries** (no download needed):

| Key | URL | Auth | Disciplines | Licence |
|-----|-----|------|-------------|---------|
| `alquran_cloud` | https://alquran.cloud/api | None | rasm, waqf, qiraat, tafsir_mathur | Public |
| `spa5k_tafsir` | https://cdn.jsdelivr.net/gh/spa5k/tafsir_api@main/ | None | tafsir_mathur, tafsir_ray, ahkam, gharib, munasabat, mushkil, balagha, jadal, nazm, mawdui, qisas, amthal, aqsam, tabaqat_mufassirin | MIT |
| `sunnah_com` | https://api.sunnah.com/v1 | `SUNNAH_API_KEY` (free, register at sunnah.com/developers) | hadith, fadail, adab_tilawah, khawas_quran | Free key |
| `qurancom_chapters` | https://api.quran.com/api/v4/chapters | None | makki_madani, asmaa_suwar, fawasil | Public |
| `qurancom_tafsir` | https://api.quran.com/api/v4/tafsirs | None | tafsir_mathur, tafsir_ray | Public |
| `qurancom_qiraat` | https://api.quran.com/api/v4/resources/recitations | None | qiraat | Public |
| `qurancom_words` | https://api.quran.com/api/v4/verses/by_key/{key}/words | None | irab, rasm, fawasil | Public |
| `mcp_quran_session` | https://mcp.quran.ai | None | irab, wujuh, tadabbur | Commercial | session-only |
| `mcp_tafsir_session` | https://mcp.quran.ai | None | tafsir_mathur, asbab, qiraat, asmaa_suwar, tabaqat_mufassirin, gharib | Commercial | session-only |

> ⚠️ **quranlab datasets excluded until licences confirmed**: `quranlab/islamic-corpus-graph`, `quranlab/quran`, `R3GENESI5/quran-bil-quran` have no stated licence. Local cache only (not committed). **Decision needed: approve?**

> ⚠️ **quranlab/quran-ijaz excluded**: conflicts with `NOT_REPRESENTABLE` guardrail on `ijaz`.

> ⚠️ **CAMeL Tools and kaisdukes/quran-neural-parser**: these are NLP toolkits (Python packages), not data sources. They are **out of scope** for this integration pass — their outputs would be DERIVED data, not raw sources. Leave for a separate NLP-extraction pass.

### 2b. New client modules

| File | Purpose | Pattern |
|------|---------|---------|
| `core/alqurancloud.py` | alquran.cloud REST client | Same pattern as `qurancom.py`: HTTPS-only, host allow-list, disk cache |
| `core/spa5k_tafsir.py` | spa5k CDN client for 123 tafsīrs | GET per verse from jsDelivr CDN; cache under `data/cache/spa5k/` |
| `core/sunnah.py` | sunnah.com REST client | Key-gated; `SUNNAH_API_KEY` from `.env`; `available()` returns False gracefully when absent |
| `core/static_loaders.py` | Loaders for downloaded datasets | Load tanzil XML/JSON, mutashabihat JSON, asbab CSV, meibassam JSON |
| `core/download_sources.py` | CLI script to download all static datasets | `python -m research.cqrf.core.download_sources`; idempotent |

### 2c. `DISCIPLINE_METHOD` corrections

The following stale entries need correction once the SQLite is present:

| Discipline | Current (wrong) | Corrected |
|-----------|----------------|-----------|
| `irab` | "declared_only" or "not retrievable" | "cited: Tafsir Center SQLite (word_content_irab); Quranic Arabic Corpus" |
| `tajwid` | "declared_only" | "cited: Tafsir Center SQLite (ayah_content_tajweed); HEQ-Werdk-Open (pending approval)" |
| `qiraat` | "not modelled" | "cited: Tafsir Center SQLite (qeraat_info); quran.com API" |
| `rasm` | "not modelled" | "cited: Tafsir Center SQLite (word_content_rasm); alquran.cloud; Tanzil" |

These corrections are blocked on:
1. The SQLite being present (download needed)
2. HEQ approval (for tajwid)

### 2d. `sources.py` `disciplines` field test

New test in `test_model.py` or `test_frameworks_and_review.py`:
```python
def test_sources_disciplines_reference_real_ids():
    from research.cqrf.core import sources
    from research.cqrf.core.model import DISCIPLINES
    real = {d["id"] for d in DISCIPLINES}
    for key, spec in {**sources.LOCAL, **sources.NETWORK}.items():
        for d_id in spec.get("disciplines", []):
            assert d_id in real, f"sources[{key!r}] references unknown discipline {d_id!r}"
```

---

## 3. Decisions needed from you

| # | Decision | Options |
|---|----------|---------|
| D1 | **HEQ-Werdk-Open (CC BY-NC)** | (a) Integrate; (b) List only, do not use in pipeline; (c) Skip entirely |
| D2 | **Unlicensed repos** (quranlab/*, R3GENESI5/*) | (a) Clone to local cache (not committed), use; (b) Skip until licences clarified |
| D3 | **sunnah.com API key** | (a) You obtain a free key at sunnah.com/developers and add to `.env`; (b) Register as "no key" and skip |
| D4 | **meibassam/Quran-Data-JSON** (200 MB) | (a) Download to `data/external/meibassam/`; (b) Skip (spa5k CDN already covers most of same tafsīrs) |
| D5 | **tafsircenter SQLite** (214 MB) | (a) You obtain it from tafsircenter/tafsir-mcp-data and place it at `data/external/quran_tafsircenter.db` to unlock irab/tajwid/qiraat/rasm; (b) Leave as absent and do not update DISCIPLINE_METHOD yet |

---

## 4. What is explicitly out of scope

- NLP extraction for gap disciplines (nasikh, muhkam, ahkam, mujmal_mubayyan, etc.) — separate pass
- Quranic Arabic Corpus web-scrape (contact Kais Dukes first)
- CAMeL Tools or neural-parser integration
- `quranlab/quran-ijaz` (guardrail conflict)
- Any per-verse analysis or new DISCIPLINES entries — only source registration and fetchers

---

## 5. Success criteria

- [ ] All 16 resources registered in `sources.py` with `disciplines` field
- [ ] `sources.health()` reports each one's status accurately (absent / present / no key / session-only)
- [ ] 4 new client modules pass `pytest -k "alqurancloud or spa5k or sunnah or static_loaders"`
- [ ] New test `test_sources_disciplines_reference_real_ids` passes
- [ ] Baseline 32-pass / 7-skip unchanged
- [ ] No new network calls in tests (all test against fixtures or mock responses)

---

## 6. Verification checklist (at delivery)

- [ ] Every `disciplines` list in `sources.py` validated against real DISCIPLINE IDs
- [ ] `sources.health()` output reviewed and matches expected states
- [ ] `alqurancloud.py`: live probe confirmed (HEAD to alquran.cloud)
- [ ] `spa5k_tafsir.py`: CDN fetch of one verse confirmed
- [ ] `sunnah.py`: graceful `available() = False` without key
- [ ] `static_loaders.py`: loads from fixture files, not live downloads, in tests
- [ ] No secrets committed; API key path documented in `.env.example`
- [ ] HEQ decision reflected in code and health output

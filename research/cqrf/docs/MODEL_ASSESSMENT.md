# Model Assessment — updated 2026-12-26 (v3)

Supersedes v2 of 2026-12-25. Every figure below was re-measured or read from the
repository on 2026-12-26. v3 records the layer and ingestion pass of that day: deterministic
local sources were wired into `core/record_layers.evidence()`, the held stores (al-Sarrāj's
waqf tiers, Yaḥyā b. Sallām's wujūh) and the tanzil divisions were written into the records,
and all 114 sūra files plus `qmath/output/COVERAGE.json` were rebuilt. Nothing was
fabricated to raise a grade: meaning formulas stay at **17 / 6,236** because authoring
more is scholarly work, not an engineering step.

## 1. What moved since v2 (2026-12-25 → 2026-12-26)

| Measure | v2 | v3 (measured) | How it moved |
|---|---:|---:|---|
| Attested cells (57 × 6,236) | 51,482 (14.5%) | **64,282 (18.1%)** | local-source evidence; waqf tiers; divisions |
| Layers with ≥ 1 attested cell | 12 / 57 | **15 / 57** | + L2 asbāb, L3 makkī/madanī, L48 qiṣaṣ |
| Structural cells | 33,175 (9.3%) | **46,997 (13.2%)** | L14 ḍabṭ 6,216 · L16 takhzīb 6,236 · L10 waqf 4,203 |
| Unmodeled cells | 177,456 (49.9%) | **150,912 (42.5%)** | the same changes |
| Source-silent cells | 6,035 (1.7%) | **5,957 (1.7%)** | asbāb entries now found |
| Offline discipline coverage, 2:60 | 9 / 47 | **21 / 45 applicable** | local sources now unconditional in `evidence()` |
| Online discipline coverage, 2:60 | 36 / 47 | **38 / 45 applicable** | local block + app-store mirrors |
| E-2.0 build hash | `1b19fff0…` | **`7b588af4…`** | records rebuilt; claim count 14,627 → 14,626 (ABSTAIN 39 → 38) |

**Defect fixed on the way.** `static_loaders.load_asbab()` keyed entries `"surah:?"` (the
dataset names `ayahs: [89]`, a list), so the static asbāb dataset was never matched.
It now expands each entry per āya; Baqarah asbāb coverage rose 89 → 94.

**New deterministic evidence in `core/record_layers.evidence()`** (no network):
`ayah_content_nozool` (asbāb), the static asbāb dataset, computed fawāṣil,
`word_content_rasm`, Yaḥyā b. Sallām's *al-Taṣārīf* (wujūh), mutashābih lafẓī pairs,
waqf statements/marks and al-Sarrāj's tiers, tanzil's surah type / name / Sajda rows,
`surah_content.surahFadael`, and the project's own discipline→work mapping evaluated on
the local app store (al-Rāzī → ʿaqadī, jadal; al-Qurṭubī → ʿāmm/khāṣṣ, manṭūq/mafḥūm,
mujmal/mubayyan; al-Ṭabarī → qiṣaṣ). `layers_block()` now carries `waqfTiers` and
`divisions` (juz, ḥizb quarter, rukūʿ, page, manzil).

**Coverage bookkeeping.** `agent.autonomy.coverage()` now reports `notApplicable` and
`applicableCount`: `ijaz` is `NOT_REPRESENTABLE` by design and `fawatih_suwar` concerns
āya 1 only, so at 2:60 the grade-relevant denominator is 45, not 47. `covered/missing`
still sum to 47.

## 2. Requirements scorecard (v3)

Grades: **A** = complete and machine-checked; **B** = complete/measured with known limits;
**C** = infrastructured but thin; **D** = largely missing; **Ω** = deliberately absent.

| # | Requirement | v2 | v3 | Evidence |
|---|---|---|---|---|
| 1 | One model, whole Qur'an → math | A | **A** | `core/model.py`, all 6,236 verses |
| 2 | Exclusively math (symbols) | A | **A** | `cqrf_cli analyse --math` holds no Arabic/English; 17 qmath sūras render symbols-only |
| 3 | All layers, bottom-up (57) | C+ | **B−** | grid complete: 18.1% attested · 13.2% structural · 1.7% silent · 42.5% unmodeled · 22.8% not representable; 15/57 layers carry attested rows; 8 structural layers effectively complete (L9, 13, 14, 15, 16, 19, 20, 10 partially) |
| 4 | Meaning as formulas | D | **D** | 17/6,236 (0.27%): sūras 1, 109, 112; unchanged — authoring more is scholarly work with citations, not automatable |
| 5 | Ω residual — what is not claimed | A (integrity) | **A** | every empty cell names a status; 38 ABSTAIN rows |
| 6 | Chain to sources | B− | **B** | every evidence entry names a file/table/work; 21 local sources at 2:60; refusals recorded |
| 7 | Wordless page | A | **A** | `qmath/output/SYMBOLS.txt`, `SYMBOL_TABLE.md` |
| 8 | Grounded in Ansari, not reinvented | B+ | **B+** | `ANSARI_REVIEW.md`; citation wording for the new local sources is the repo's own mapping (`fetch_verse._DISC_SLUG`) |
| 9 | Verification/receipts | A− | **A−** | 55 qmath Lean theorems; 53/53 kernel-safe declarations; 27/27 E-2.0 tests; full suite green (see §5); release receipt not re-run in this pass |
| 10 | Agentic ingestion | C | **B−** | one call `agent.autonomy.run()` → receipt; offline **21/45** (2:60), online **38/45**; 7 disciplines remain with no source: `adab_tilawah` (only 15 sajda verses), `asbab` (source-silent at 2:60), `hadith`, `ishari`, `khawas_quran`, `muhkam`, `mushkil` |

## 3. The 57-layer grid in numbers (n = 6,236 per layer)

| Status | v2 cells | v3 cells | v3 share |
|---|---:|---:|---:|
| attested | 51,482 | **64,282** | 18.1% |
| structural | 33,175 | **46,997** | 13.2% |
| source silent | 6,035 | **5,957** | 1.7% |
| unmodeled | 177,456 | **150,912** | 42.5% |
| not representable | 81,068 | 81,068 | 22.8% |
| base | 6,236 | 6,236 | 1.8% |
| **total** | 355,452 | 355,452 | 100% |

Attested layers (15): L2 asbāb 279 · L3 makkī/madanī 6,236 · L17 mufradāt 6,236 ·
L21 wujūh 51 · L22–24 balāgha 6,236 each · L25 munāsabāt 6,236 · L27 amthāl 1 ·
L30–31 tafsīr 6,236 each · L32 tawjīh 1,394 · L40 aḥkām 6,232 · L41 naskh 201 ·
L48 qiṣaṣ 6,236. Structural: L9 6,219 · L10 4,203 · L13 5,415 · L14 6,216 · L15 6,236 ·
L16 6,236 · L19 6,236 · L20 6,236.

Still unmodeled at every verse (no source held): L1 kayfiyyat al-waḥy, L4 awāʾil,
L5 ḥaḍarī/safarī, L6 tārīkh al-jamʿ, L8 shawādhdh, L11 imāla, L18 muʿarrab, L26 naẓm,
L28 aqsām, L33 dafʿ īhām, L34 mawḍūʿī, L35 isrāʾīliyyāt, L36 ʿaqadī*, L37 jadal*,
L38 ishārī, L39 adabī ijtimāʿī, L42 muḥkam/mutashābih, L43 ʿāmm/khāṣṣ*, L44 muṭlaq/muqayyad,
L45 manṭūq/mafḥūm*. (* L36, L37, L43, L45 have per-discipline evidence in the records and
are marked in the 47-discipline map, but the layer table keeps them as unmodeled — the
ʿaqadī/jadal/uṣūlī notes state that per-verse attribution of these categories is a
category error, so the layer cells are left empty on purpose.)

## 4. What the remaining gap is, honestly

- **Meaning (#4)** is D and staying D. 6,219 verses carry no proved meaning formula and say
  so (`Ω`). Raising it needs per-sūra formulas drawn from named tafsīr works, entered by
  hand and checked — not a build step.
- **Layers (#3)**: 20 layers have no verse-level source in the repo at all (§3). Lifting
  them needs new sourced corpora (ʿaqadī/jadal extraction, maʿānī al-naẓm, aqsām, aqsām,
  imāla from qirāʾāt, muʿarrab lexicons). Within the sources held, the remaining unmodeled
  cells are 150,912 across the 20 empty layers plus partial gaps.
- **Ingestion (#10)**: 7 disciplines lack a source or are verse-specific; `hadith` needs
  a sunnah.com key or a verse-keyed ḥadīth index; `muhkam`/`mushkil`/`ishārī` are spa5k
  works that did not return for 2:60; `adab_tilawah` covers only the 15 sajda verses by
  construction (not counted as `notApplicable` yet because the discipline is broader than
  sajda).

## 5. Verification run for this pass (2026-12-26)

- `python3.14 -m research.cqrf.tools.build_corpus --all` → built 114/114 sūras, 6,236 verses.
- `python3.14 -m research.cqrf.qmath.coverage` → 57 layers × 6,236 verses, totals in §3.
- E-2.0 artifact rebuilt by `research/cqrf/ml/baqarah_model.py`: hash `7b588af4…`,
  14,626 claims = 286 FACTUAL / 14,302 ATTRIBUTED / 38 ABSTAIN; layer table unchanged.
- Pinned expectations updated for the honest new values: `test_baqarah_model`
  (ABSTAIN 39 → 38), `test_fatiha_model` and `test_fatiha_exhaustive` (unknown-fāʾ cells
  59 → 51), `test_null_reception` (discriminating set + asbāb 89 → 94).
- Full suite: `python3.14 -m pytest research/cqrf/tests -q` → **790 passed, 3 skipped**
  in 10:12, exit 0 (2026-12-26; before the pin updates the same run was 785 passed,
  5 failed, 3 skipped, and the 5 failures were exactly the pins above).

## 6. Verdict

**Architecture A− · Meaning D · Layer breadth B− · Agentic ingestion B−.**
Not "A+ on all levels": that label is not available without fabricated evidence. What the
model can honestly claim is: **every cell, filled or empty, has a measured status and a
named reason; 18.1% attested, 13.2% structural, 1.7% source-silent; 21/45 local and
38/45 live disciplines at a test verse; and the meaning layer is Ω wherever it is not
proved.** The path to A+ on #3 and #10 is named per layer and per discipline in §3–§4;
#4 is a scholarly programme, not a sprint.

## Addendum 2026-12-26: stricter "attested", and six sūras from four commentaries

**Attested cells: 64,282 → 35,248.** A commentary held for a verse no longer counts as a statement
on a subject (rule in `LAYER_SOURCES.md` §9). L48 qiṣaṣ is now unmodeled everywhere: no narrative
record is quotation-confirmed. L11 entered the grid (5,027 verses, structural). No layer data was deleted.

**Meaning: 19 → 50 verses** (of 6,236), from sūras 104–108 and 110, read from al-Saʿdī, al-Ṭabarī,
Ibn Kathīr and al-Baghawī. 133 claims. The differences encoded so far are recorded as disputes and
the model does not choose: the hammāz of 104:1 (by deed or by speech), the lām of 106:1, al-māʿūn in
107:7, al-Kawthar in 108:1. Other differences the commentaries report are not yet encoded.

| Sūra | Verses | Claims | Theorems | Proved by all four | Disputes |
|---|---|---|---|---|---|
| 104 | 9 | 33 | 8 | 2 | 1 |
| 105 | 5 | 21 | 2 | 1 | 0 |
| 106 | 4 | 19 | 6 | 1 | 1 |
| 107 | 7 | 25 | 5 | 1 | 1 |
| 108 | 3 | 21 | 9 | 2 | 1 |
| 110 | 3 | 14 | 5 | 2 | 0 |

Limits: the quotations are checked word for word and the theorems are proved by Z3 and Lean, but
neither shows that a formula says what its quotation says. That step is machine translation; no
person has reviewed it. Selection is partial: not every view each commentary reports is encoded.
Sūras 1, 103, 109 and 112 still rest on their earlier source sets. The scores above this addendum
have not been re-graded.

## Addendum 2026-12-26: sources wired into 17 empty layers

`tools/build_layer_sources.py` writes `data/layer_sources.json` (locators only, no source text).
A filled cell means the named source addresses that subject at that verse. It is not a
classification of the verse and adds nothing to the verses translated into math (still 50).

| Layer | Source | Verses |
|---|---|---|
| L39 Adabī Ijtimāʿī | Fī Ẓilāl al-Qurʾān (Urdu translation) | 6,236 |
| L37 Jadal | al-Rāzī, term match | 3,423 |
| L38 Ishārī | al-Tustarī, al-Qushayrī (English translations) | 1,891 |
| L36 ʿAqadī | al-Rāzī, term match | 1,699 |
| L43 ʿĀmm / Khāṣṣ | al-Qurṭubī, term match | 442 |
| L33 Dafʿ Īhām | al-Itqān, al-Rāzī, al-Qurṭubī | 99 |
| L42 Muḥkam / Mutashābih | al-Itqān, al-Rāzī | 50 |
| L8 Shawādhdh | al-Kashshāf, al-Qurṭubī | 68 |
| L28 Aqsām | al-Itqān, al-Kashshāf | 45 |
| L4 First / last revealed | al-Itqān | 36 |
| L5 Travel, night / day | al-Itqān | 36 |
| L1 Manner of revelation | al-Itqān | 16 |
| L35 Isrāʾīliyyāt | Ibn Kathīr | 22 |
| L18 Muʿarrab | al-Itqān | 12 |
| L44 Muṭlaq / Muqayyad | al-Itqān, al-Qurṭubī | 11 |
| L6 Compilation | al-Itqān | 7 |
| L45 Manṭūq / Mafhūm | al-Qurṭubī, term match | 6 |

Attested cells: 35,248 to 49,347. Still empty: L26 ring composition and L34 thematic tafsīr (no
source held), L48 narratives (no record confirmed against its quotation).

Limits: an al-Itqān entry means the chapter quotes the verse, which can be an argument rather
than an instance. Quotations under three words were not placed, so those chapters are
under-counted. Term precision was judged by machine on samples, not by a specialist.
The grades above have not been re-scored.

# Asset audit — what this folder already holds

**2026-12-12.** Every figure below was measured from the files on disk in this session
(scripts: `research/scripts/verify_math_translation.py`, `baqarah_full_record.py`, and
direct JSON counts), not taken from a README claim.

## 1. Text foundation

| asset | on file | measured |
|---|---|---|
| per-verse datasets | `research/cqrf/data/surah_*_cqrf.json` (114 files) | 6,236 verses · 77,433 words · 335,112 letters · Abjad 23,390,786 |
| searchable corpus | `data/corpus/normalized_quran_searchable.json` (5.9 MB) | present |
| merged corpus | `data/corpus/merged_corpus.json.gz` (3.4 MB) | present |
| raw verse store | `data/corpus/verses_raw.json.gz` (1.1 MB) | present |

All eight structural invariants recompute exactly on all 6,236 verses (~120,000 checks,
0 violations; report in `research/science/ops/artifacts/reports/MATH_TRANSLATION_VERIFICATION.json`).

## 2. Linguistics

| layer | on file | measured |
|---|---|---|
| morphology | `data/corpus/morphological_database.json` + `artifacts/output/qurancom_morphology_001…114.json` | present per sūrah |
| iʿrāb | baked into the stored datasets (`wordSciences.irab`) | 6,236 / 6,236 verses |
| tajwīd | baked into the datasets (`ayahSciences.tajweed`) | **6,219 / 6,236** (17 missing) |
| lexicons | `research/data/tafsir_app_json/lexicons/{lisan,maqayees,mufradat-ragheb,qamoos}.json` | 4 × 1,891 = 7,564 entries; **1,636 of 1,642 corpus roots covered (99.6%)** after layered normalization, 6 residual (see §8) |
| qirāʾāt | `data/corpus/qiraat_variants_complete.json` (+ 5 more) | 248 verses · 395 variants (the transmitted extent; variants are sparse by nature) |

The lexicon entries carry the full article text and a locator per root; the corpus root
inventory comes from the stored records.

## 3. Tafsīr

This is the surprise: the corpus is on file as JSON, not only in the missing database.

| store | files | spans | characters |
|---|---|---|---|
| `research/data/tafsir_app/` (8 works × 114) | 912 | **49,870** | **235,331,240** |
| `research/data/tafsir_app_json/` (4 works) | 460 | 2,609 | 11,288,896 |

Per-work verse coverage: al-Ṭabarī, al-Rāzī, al-Bayḍāwī, al-Ālūsī, Ibn ʿĀshūr,
al-Biqāʿī 6,236; al-Zamakhsharī 6,222; al-Qurṭubī 6,232. The second store adds four works
by slug (`aljasas`, `ahkam-ibn-alarabee`, `eedah-naskh-mansukh`, `mafateeh-alaghanee`).
Spans carry the text, a char count and a locator.

## 4. Ḥadīth

`data/external/lk_hadith/` (25 MB, Bukhārī/Muslim chapter CSVs) · `research/data/hadith_cache`
(29 MB) · `data/quran/data/verse_to_hadith_index.json.gz` (514 KB) · `normalized_hadith.json`.

## 5. Classical-sciences corpus

`data/quran/corpus_extraction/classical/data/classical_corpus.json`: 1,075 records
(naskh 94 · wujūh 475 · amthāl 16 · qiṣaṣ 490 · fawāṣil 0 rows), 0 validation errors on
the last rebuild.

## 6. Other stores

- `research/data/turath/30187.json` — al-Sarrāj, *Manāzil al-Qurʾān* (waqf tiers).
- `data/external/books/` — two naskh PDFs (Abū ʿUbayd; an introduction).

## 7. Conflicts found (reported, not silently resolved)

1. **Qirāʾāt counts.** `core/islamic/qf_core/verify/qiraat_complete.py` documented
   "495 variants · 170 verses · 85 sūrahs", while its own data file
   `qiraat_variants_complete.json` holds **395 variants · 248 verses · all 114 sūrahs**.
   **Closed 2026-12-12:** the docstring now states the measured figures (and notes that
   the "10 mutawātir" list includes an Ibn Masʿūd riwāya label, which is not one of the
   ten canonical readings); the old figures are withdrawn as unreproducible.
2. **Word count.** `MODEL.md` defined `W_word(a) = |τ(a)|` (whitespace segmentation); the
   implementation counts only letter-bearing tokens (standalone waqf marks excluded).
   For 2:2 that is 7 vs 9. **Closed 2026-12-12:** `MODEL.md` now defines `W_word` as the
   tokens carrying at least one Σ₂₈ letter; P6's witness still holds.
3. **Tajwīd.** The stored record has 6,219 verses, not 6,236; the coverage table said
   6,236. **Closed 2026-12-12:** the table now says 6,219. The 17 unannotated verses are
   real short sūrah-ending verses (55:78, 56:95–96, 69:51–52, …); whether no rule applies
   or the retrieval is incomplete **cannot be decided without the source**.
4. **Fawāṣil source.** `data/external/quran_tafsircenter.db` is absent (only `-shm`/`-wal`
   remain); a search of Desktop, Downloads, Documents and Projects found no copy. The
   al-Dānī figures cannot be recomputed until it is restored. `quran_tafsir.db` is 0 bytes.
   **Not closable from this tree.**

## 8. What this pass closed

- **Lexicon coverage.** The 149 "missing" roots were mostly a normalization mismatch
  (hamza/alef and wāw/yāʾ forms). With layered matching (exact first, then و→ي only for
  the unmatched), **1,636 of 1,642 corpus roots are covered (99.6%)**. Six remain, and
  are named rather than papered over: جفا، دسو، دمو، قسطس، كفا، هات.
- **Text consistency.** The four on-disk stores (`verses_raw`, `merged_corpus`,
  `normalized_quran_searchable`, the 114 datasets) agree at the letter level on all
  6,236 verses: **0 differences**. This is a consistency check, not independence: all
  four descend from the same pipeline, and no independent edition is on file.

## 9. What this changes

- **Phase 2 (tafsīr corpus) is not blocked.** The spans are on file; the missing DB was
  one source among the JSON stores. The next work is alignment, dedup, per-work metadata
  and a second-source check.
- **Phase 1 is partly done.** iʿrāb is complete, morphology is present; the text needs a
  second independent source for a character diff, and the lexicon gap (149 roots) and
  tajwīd gap (17 verses) are concrete, small targets.
- **Phase 4 (evaluation) is absent.** No golden sets, no per-discipline precision/recall,
  no inter-annotator agreement exist on file.
- **Phase 5 (governance)** is the weakest: licences for the 12 tafsīr works, the lexicons
  and the ḥadīth stores are not recorded in the tree.

## 10. Honest summary

The folder already holds far more than the discipline map's 0-covered figure suggests:
a complete structural record of all verses, a 235-million-character tafsīr corpus, four
full lexicons, iʿrāb for every verse and a validated classical-sciences corpus. What it
does not hold is any *evaluation* of whether those layers are correctly interpreted, and
no mathematical encoding of meaning exists that is not a citation.

## 11. Update, same day: what was restored

- **The transmitted-sciences store was recovered** from the official
  `tafsircenter/tafsir-mcp-data` dataset on Hugging Face (223 MB, SHA-256
  `10e61f61…cc27`, verified by the package's own loader) and cached at
  `~/.cache/tafsir-mcp/quran.db`. Its schema carries the same `surah_content` /
  `surah_stats` tables the repository expects.
- **One resolver now governs the path**: `research/cqrf/core/store_paths.py` reads
  `QURAN_TAFSIRCENTER_DB`; tawjīh, record_layers, tafsīr_direct, mutashābih, tafsīrcenter,
  uṣūl signals, waqf, fawāṣil, the discipline map and the test gates all import it.
- **Verified against the restored store**: fawāṣil for sūrah 2 returns the six school
  totals (285/285/285/285/286/287) with 11 disputes and Kūfī = 286 = the corpus count;
  `measured_state` reports iʿrāb 6,236, tajwīd 6,236, asbāb 201, qirāʾāt 6,236,
  tafsīr spans 81,050, fawāṣil 241, naskh 183. The 17-verse tajwīd gap is closed at the
  source (the stored datasets still hold the older 6,219 until rebuilt).
- **The verse text was verified against Tanzil Uthmani 1.1** (stored verbatim at
  `research/data/tanzil/`, notice intact): after alignment, **0 letter-level differences
  across all 6,236 verses**. This is now an independent check, not only cross-store
  consistency. Raw diacritic-level comparison is not meaningful across editions and is
  not claimed.

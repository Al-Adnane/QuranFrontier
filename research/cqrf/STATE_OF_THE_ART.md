# State of the art — reassessed 2026-10-23 (evening)

Measured, not estimated. Every figure is produced by a command in this repository; the
command for each block is named. This supersedes the morning assessment of the same day: the
four absent layers are closed, the aḥkām monographs and the lexicons are in, a packaging
layer exists, and the naskh count has been **lowered** after an audit found it overstated.

## 1. In one sentence

A computational Qur'anic research framework holding **235.3 million characters of classical
commentary across ten works at every verse**, three aḥkām works, a second naskh work, four
lexicons, al-Dānī's counting of the verses, word-level sciences over the whole corpus, and
**evidence in all sixteen knowledge layers** — with computed layers that carry no verdict,
an agentic layer whose refusals are enforced by tests, and a formally verified mathematical
layer that stays subordinate.

## 2. The tafsīr corpus

`python3 -m research.cqrf.tools.fetch_tafsir_app --status`

| Work | Lens | Verses | Printed page |
|---|---|---|---|
| al-Rāzī, *Mafātīḥ al-Ghayb* | kalām + balāgha | 6,236 / 6,236 | 5,748 |
| Ibn ʿĀshūr, *al-Taḥrīr wa-l-Tanwīr* | maqāṣid | 6,236 / 6,236 | 6,025 |
| al-Bayḍāwī, *Anwār al-Tanzīl* | balāgha | 6,236 / 6,236 | 2,180 |
| al-Biqāʿī, *Naẓm al-Durar* | munāsabāt | 6,236 / 6,236 | 4,951 |
| al-Ṭabarī, *Jāmiʿ al-Bayān* | maʾthūr | 6,236 / 6,236 | — |
| al-Ālūsī, *Rūḥ al-Maʿānī* | tafsīr | 6,236 / 6,236 | 4,132 |
| al-Qurṭubī, *al-Jāmiʿ li-Aḥkām* | aḥkām | 6,232 / 6,236 | — |
| al-Zamakhsharī, *al-Kashshāf* | balāgha | 6,222 / 6,236 | — |

**49,870 verse-spans · 235.3M characters · zero failed requests.** Plus five complete local
works (al-Ṭabarī, Ibn Kathīr, al-Baghawī, al-Saʿdī, al-Muyassar) and four from quran.com.

## 3. Works added today (tafsir.app JSON endpoints)

`python3 -m research.cqrf.tools.fetch_tafsir_app_json --status`

`core/tafsir_app.py` had recorded these as "listed, not served": their verse page returns
the catalogue shell. The site's own client reads them from `/get.php` and `/get_word.php`,
which robots.txt allows. Fetched in full, **zero failed requests**, 56 MB.

| Work | Kind | Coverage |
|---|---|---|
| al-Jaṣṣāṣ, *Aḥkām al-Qurʾān* | aḥkām (Ḥanafī) | 972 verses |
| Ibn al-ʿArabī, *Aḥkām al-Qurʾān* | aḥkām (Mālikī) | 787 verses |
| Makkī, *al-Īḍāḥ li-Nāsikh al-Qurʾān wa-Mansūkhih* | naskh | 189 verses |
| al-Kirmānī, *Mafātīḥ al-Aghānī fī al-Qirāʾāt wa-l-Maʿānī* | tawjīh | 661 verses |
| *Lisān al-ʿArab* | lexicon | 1,646 / 1,891 roots |
| Ibn Fāris, *Maqāyīs al-Lugha* | lexicon | 1,419 / 1,891 |
| al-Rāghib, *Mufradāt* | lexicon | 1,412 / 1,891 |
| al-Fīrūzābādī, *al-Qāmūs al-Muḥīṭ* | lexicon | **442** / 1,891 |

The aḥkām works comment only on legal verses, so partial coverage is a fact about the
works. A lexicon entry is stored with **the headword that matched** (the corpus root `سمي` is
al-Rāghib's `سما`). The Qāmūs figure is low because the site keys it by entry word rather than
root (`رحم` returns nothing); the misses are recorded as such, not filled.

## 4. The four layers that were absent this morning

### Fawāṣil / ʿadd al-āy — `core/fawasil.py`

The verified edition was already on disk, under another column name:
`surah_content.surahAyahCount0` is al-Dānī's *al-Bayān fī ʿadd āy al-Qurʾān*. The
attribution is internal: it transmits through his teacher Abū al-Fatḥ, carries manuscript
folio marks, and the parallel text cites it as "البيان للداني".

| Check | Result |
|---|---|
| sūrahs with all six school totals parsed | 114 / 114 |
| Kūfī total = corpus verse count | **114 / 114** |
| stated totals = totals implied by the disputed list | 109 / 114 |
| the other 5 (73, 80, 81, 91, 98) | al-Dānī reports a split *inside* a school ("بخلاف عنه") |
| grand totals | Kūfī **6,236** · Baṣrī **6,204** · Madanī II 6,214 · Madanī I 6,215 · Makkī 6,217 · Shāmī 6,225 |

The Kūfī and Baṣrī figures are the standard ones. The three that differ from the commonly cited
Madanī I 6,217, Makkī 6,220 and Shāmī 6,226 are left as al-Dānī's text gives them. There are
241 disputed verse-ends and 230 places that "resemble a fāṣila" but are not counted. The
per-verse fāṣila word and letter are computed from the text and labelled as computed.

### Tawjīh al-qirāʾāt — `core/tawjih.py`

1,815 word-level notes from `qeraat_info.note` (the store does not name their work, so they
are attributed to the store) plus al-Kirmānī: **1,426 verses** with a stated reason for a
variant. 4,107 verses with variants still have none, and are reported as
`variants_without_tawjih`.

### Mutashābih lafẓī — `core/mutashabih.py`

Verbal resemblance, not the semantic mutashābih of 3:7, which is not derived. **406 pairs**
of near-identical verses (318 across sūrahs) and **96 groups** of verbatim repeats (276
verses). Each difference is classed as ibdāl 449, ziyāda/naqṣ 205, ḥarf 66, ṣīgha 47,
taʿrīf/tankīr 5 or taqdīm/taʾkhīr 1. Example: 2:49 / 7:141 gives نجّيناكم→أنجيناكم (ṣīgha) and
يذبّحون→يقتّلون (ibdāl). `explanationsDerived: 0` — *why* the wording differs is the content of
al-Kirmānī's *Burhān*, which is not a structured source here.

### Uṣūlī categories — `core/usul_signals.py`

These are form signals read from the word-level iʿrāb, never verdicts. **2,709 verses**:
amr 1,275 · sharṭ 965 · istithnāʾ 604 · ʿumūm 414 · nahy 353 · ḥukm formulas 53 · ghāya 18.
Every signal has `verdict: null`. Whether an amr is wujūb or nadb is a per-claim
judgement with a school (agent rule 4).

## 5. Naskh — audited, and lowered

`core/naskh_audit.py`

Testing the wujūh matcher exposed this. The first Ibn Ḥazm record sits in the chapter
listing the sūrahs that contain **no** naskh ("السور التي لم يدخلها ناسخ ومنسوخ"), yet it is
stored as *11:111 abrogated by 12:111*: the extractor read "وعدد آياتها (111)", a verse
count, as a reference.

| Grade | Records |
|---|---|
| confirmed by the quoted verse | **26** |
| number-only (nothing supports or contradicts) | 57 |
| contradicted by the record's own wording | 11 |
| verse also discussed by Makkī | 24 (14 confirmed · 8 number-only · 2 contradicted) |

The naskh layer now counts **26 confirmed Ibn Ḥazm records + 189 Makkī verses = 215**, not
94 unexamined rows. The corpus itself is not edited; the audit grades it. Even a confirmed
*mansūkh* can carry a wrong *nāsikh* (2:215 → "2:1").

## 6. Classical-science corpus (unchanged, still thin)

| Family | Records | State |
|---|---|---|
| naskh | 94 | see §5 — 26 supported |
| wujūh wa-naẓāʾir | 475 | al-Dāmghānī |
| qiṣaṣ | 490 | 466 `unassessed`, 11 `thaqifi`, 13 `israeli` |
| amthāl | 16 | ʿAlī Fikrī |

Of 491 wujūh and amthāl records, **3 carry a quotation-confirmed verse**. I retested this
with a matcher that folds hamza forms and the differences between Uthmānic and standard
spelling. It confirms **6 of 491**. The quotations themselves are destroyed in the scans
(`#قد الله لم رز [۱۱]` for *qad aḥsana Allāhu lahu rizqā*), so no matcher closes this. A
cleaner edition is needed.

## 7. Waqf — still partial, by honesty

`research.cqrf.core.waqf.coverage()`: 1,032 pause positions, 24 naming a tier, 97.7%
with none, `tierDerivable: false`. The tafsir.app catalogue was re-read today (≈70 works):
it has no waqf monograph (al-Naḥḥās, al-Dānī's *Muktafā*, al-Ushmūnī). **This is the one
layer that remains underivable.**

## 8. Knowledge layers: 16 of 16 with evidence

`discipline_map.measured_state()`

| Layer | Evidence |
|---|---|
| tafsīr | 81,050 spans across 17 works |
| iʿrāb · gharīb/lexemes | 6,236 verses · 77,432 words (+ four lexicons) |
| qirāʾāt variants · tajwīd | 6,236 each |
| **tawjīh al-qirāʾāt** | 1,426 verses |
| munāsabāt | 6,236 |
| aḥkām | al-Qurṭubī 6,232 · al-Jaṣṣāṣ 972 · Ibn al-ʿArabī 787 |
| asbāb al-nuzūl | 201 verses |
| naskh | 215 (audited) |
| wujūh · qiṣaṣ · amthāl | 475 · 490 · 16 records |
| **fawāṣil** | 241 disputed verse-ends, 114 sūrahs counted |
| **mutashābih lafẓī** | 406 pairs + 96 repeat groups |
| **uṣūlī signals** | 2,709 verses |

A count says evidence exists, not that a layer is complete (the function's own note says
so). **notHeldByAnyIndex**, unchanged: ijmāʿ · what the verse demands of *this* reader ·
ishārāt/laṭāʾif · contextual ijtihād · pedagogical judgement · *jamʿ* as an act.

## 9. Packaging — now present

```
python3 -m research.cqrf.tools.cqrf_cli verse 2:183 [--jsonld] [--no-text]
python3 -m research.cqrf.tools.cqrf_cli fawasil 2 | mutashabih 2:49 | state
python3 -m research.cqrf.tools.cqrf_cli export --out dist/cqrf.jsonl [--jsonld]
python3 -m research.cqrf.tools.cqrf_cli serve --port 8765
```

- `core/layers.py`: the full layered record from local stores only (≈2 s cold, no
  network), in the fixed order text → tradition → disciplines.
- `core/jsonld.py`: real JSON-LD with an `@context` (the old sample had none), W3C PROV on
  every citation, and computed layers typed `cqrf:ComputedLayer` with `cqrf:verdict: null`.
- `interface/api.py`: a read-only standard-library HTTP server bound to 127.0.0.1. It
  implements the OpenAPI spec, which now lists the JSON-LD, fawāṣil and state endpoints.

## 10. Agentic and mathematical layers (unchanged)

Seven stages, four raising rules, five specialists, `generated: false` at every stage. Eight
Lean files, 53 declarations; 2:60 is 32 raw pieces, 28 words, 120 letters, with the dagger
alif counted.

## 11. Scale

| | |
|---|---|
| Core modules | 50 (+7 today: fawasil, tawjih, mutashabih, usul_signals, naskh_audit, layers, jsonld) |
| Agent modules | 6 |
| Tools | 26 (+ `fetch_tafsir_app_json`, `cqrf_cli`) |
| Test files | 28 in `research/cqrf/tests` + the classical suite |
| Tests | **439 passed, 3 skipped** (was 420; +19 for the new layers, audit and interface) |
| Lean | 8 files, 53 declarations |

```
python3 -m pytest research/cqrf/tests data/quran/corpus_extraction/classical/tests -q
```

## 12. Corrections since the morning assessment

1. **Four layers were "absent" while two of their sources sat on disk.** Al-Dānī's counting
   text and 1,815 tawjīh notes were columns in the existing store; the other two layers
   were computable from the text.
2. **"Listed, not served" was wrong for nine tafsir.app works.** They are served as JSON. The
   aḥkām monographs and the lexicons are now fetched.
3. **Naskh was overstated.** 94 rows → 26 supported. The worst row was read from the chapter
   of sūrahs *without* naskh.
4. **The packaging layer was a spec with no server.** It is now a server, a CLI and JSON-LD,
   each covered by tests.

## 13. Readiness, stated plainly

**Ready:** verse-by-verse tafsīr across 17 works; three aḥkām works; iʿrāb, ṣarf, gharīb,
qirāʾāt, tajwīd and four lexicons; al-Dānī's ʿadd with self-checks; tawjīh where a source
gives it; mutashābih lafẓī and uṣūlī form signals, both without verdicts; munāsabāt; a
seven-stage pipeline that refuses what it cannot establish; and an offline API, CLI and
JSON-LD.

**Thin:** wujūh and amthāl (OCR-destroyed quotations, 16 amthāl records); naskh beyond the
26 confirmed Ibn Ḥazm rows and Makkī's 189 verses; tawjīh for 4,107 variant verses; the Qāmūs.

**Absent:** waqf tiers (no monograph available), a structured source for *why* mutashābih
verses differ, and graded ḥadīth (pending the Kalimat request in `ACCESS_REQUESTS.md`).

**Not claimed:** completeness. The Qur'ān is not exhaustible by enumeration (18:109), and no
index holds ijmāʿ, application, or spiritual reading.

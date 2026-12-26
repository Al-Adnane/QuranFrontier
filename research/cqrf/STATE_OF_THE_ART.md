> **SUPERSEDED (2026-12-25):** current verified state is `docs/FUNCTIONING_MODEL.md`. This file is retained in place because tests and provenance anchors in `core/facts.py` read it; its figures are the 2026-10-23 snapshot.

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

The Kūfī and Baṣrī figures are the standard ones; ansari.chat (2026-10-23) confirms both, and
that Ḥafṣ follows the Kūfī count. It gives Madanī I 6,217, Madanī II 6,214, Makkī 6,219 and
Shāmī 6,226, and notes that sources vary by one or two verses. Madanī II matches exactly.
Madanī I (−2), Makkī (−2) and Shāmī (−1) are left as this parse of al-Dānī's text gives them. There are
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

**The 4,078-instance amthāl corpus does not exist at its cited URL** (chased 2026-10-24).
The link returns 404, and four searches — Qur'ānic amthāl/instance counts, the figure
itself, and Arabic-proverb corpus listings — found no artifact matching it. What *is*
published is general Arabic proverby, not Qur'ānic amthāl: Jawaher (multidialectal),
a 5,252-verse Yemeni corpus, and an Arabic-quotes collection. None is keyed to Qur'ānic
verses, so none can serve this layer. The claim is recorded as unrecovered rather than
quietly dropped, and amthāl therefore stands on ʿAlī Fikrī's 16 records alone — PARTIAL,
with Ibn al-Qayyim's *al-Amthāl al-Qurʾāniyya* (the work Fikrī draws on) still undigitised.

## 7. Waqf — two sourced taxonomies: a monograph's tiers and the printed muṣḥaf's marks

**Tiers from a monograph, read in full** (`core/waqf_tiers.collect_full`, snapshot
`data/waqf_tiers_snapshot.json`). The work is al-Sarrāj al-Iṣbahānī, known as al-Ikhshīdh
(d. 524), *Manāzil al-Qurʾān fī al-Wuqūf*, ed. Huwaydā al-Khaṭīb (Umm al-Qurā doctoral
thesis), 1,072 pages. It comes from turath.io in one request as the whole edition, and is
stored as `research/data/turath/30187.json`, hashed in `STORES.json`.

How a pause is read:
- The main text of every page is parsed. The editor's footnotes are stripped first, because
  they give *other* works' tiers.
- A "[n]-" sets the verse for every quoted pause until the next one.
- Each page is narrowed to one or two sūrahs by the edition's own sūrah headings.
- A pause counts only if its words occur in exactly one candidate verse.

| | |
|---|---|
| tier-labelled pauses read | 6,614 |
| resolved to one verse | **6,315** |
| distinct verses with a tier | **3,739 (60.0%)** in 109 sūrahs |
| ambiguous (refused) · not found | 108 · 191 |
| tiers | سنة 2,247 · كاف 1,955 · حسن 1,149 · تمام 557 · تام 400 · قبيح 5 · صالح 2 |
| attributed by the book to a named reader or work | 838 (e.g. "تام عند أبي حاتم") |
| "مثله" (same tier as the previous pause) | 332 |

Both attributions and "مثله" are kept on each row, so a tier al-Sarrāj *reports* from Abū
Ḥātim or al-Akhfash is never presented as his own verdict. The five sūrahs with no tier
(100, 103, 110, 113, 114) have none in the book: it gives them only "وقف عند بعضهم" or
general remarks.

**Cross-check.** The earlier search-based run read 1,643 rows. The full read agrees with it
on 1,631, disagrees on **0**, and leaves 12 unresolved rather than guess.

Reading the whole book also exposed three defects in the search reader. It kept only the
first pause on each "[n]" line. It rejected كافيان and كافي. It mistook printed-page
positions, because the heading index counts page IDs, offset by four.

**The footnotes are a waqf concordance**, not yet extracted. The editor gives other works'
tiers with page references. Counted mentions: al-Hamadhānī 2,543 · al-ʿUmānī 1,670 ·
al-Naḥḥās 988 · al-Dānī 760 · Ibn al-Anbārī 384 · al-Ushmūnī 115 · al-Naqzāwī 48 ·
al-Sajāwandī 29. So al-Dānī's *Muktafā* tiers are on disk, inside this edition's footnotes.

These are this monograph's tiers (سنة، كاف، حسن، تمام، تام), not al-Dānī's.

Correction: the morning assessment called this layer "the one that remains underivable".
That was a search failure. The work was on turath.io all along; another process working in
this repository found it.

**Marks of the printed muṣḥaf.**

`core/waqf_marks.py`: the six pause marks of the printed muṣḥaf are in the Uthmānic text
itself, **4,359 marks at 2,637 verses**: jāʾiz 1,972 · waṣl awlā 1,682 · waqf awlā 603 ·
mamnūʿ 68 · lāzim 22 · muʿānaqa 12. Their meanings come from printed works (al-Jarmī,
*Muʿjam ʿUlūm al-Qurʾān* 1/194, and two others), and the examples those works give come
out of the text: 6:36 and 36:76 are lāzim, 16:32 is mamnūʿ, 2:2 is a muʿānaqa pair.
ansari.chat glossed م as "continuation preferable" twice. That contradicts the printed
sources, and the sources are followed.

This is a **different taxonomy** from the monograph's tiers, and it is labelled as such. The
two are not merged: a mark and a tier at the same place are two sources, not one fact.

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
| Core modules | 59 |
| Agent modules | 5 |
| Tools | 30 |
| Interface (API, GraphQL, view) | 10 files |
| Test files | 37 (32 `research/cqrf/tests` + 5 classical) |
| Documents | 15 |
| Tests | **477 passed, 3 skipped** in 136 s, fully offline |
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
5. **The shipped records contradicted the measured state.** All 114 sūrah files said
   qirāʾāt, iʿrāb and tajwīd were `silent`, and listed every riwāya as `unverified`. Rebuilt
   as cqrfVersion 1.2.0 from `core/record_layers`: 124,006 of 124,720 riwāya cells are now
   settled from the per-word qirāʾāt store (714 remain unverified), and each covered
   discipline names its source. Naskh is recorded as *discussed in the naskh literature*
   (201 verses), never as mansūkh, following guidance from ansari.chat. Each record carries
   a `layers` block. The reproducibility hash test passes on the rebuild.
6. **`pyproject.toml` installed nothing.** It now maps `research.cqrf` and ships the `cqrf`
   command. The wheel builds; the editable install reads the stores.

## 13. Scholarly review, the classical maps, Arabic first (2026-10-23, night)

**Every scholarly claim the code relies on was put to ansari.chat**, three times each in
independent calls: 38 claims, Arabic first (`ANSARI_REVIEW.md`, `data/ansari_review.json`).
Results: 29 correct, 5 partly, 4 incorrect, all stable across the three samples. Every
non-correct verdict ends in an adopted correction or an adjudication against named
evidence, and a test enforces that.

- **Adopted:**
  - U1: the pipeline is an order of *analysis*; `AUTHORITY_ORDER` now begins with the
    Qurʾān by the Qurʾān.
  - U5: R3 allows naming the majority view, with the difference shown.
  - W1: the waqf rationale.
  - O1: `ontologyFusion` removed.
  - O2: the embedding's `nearest_group` label removed as unverifiable.
  - O3: the M/K/N division cited to Mujāhid.
  - N3: the Ibn Ḥazm attribution marked disputed.
  - Q1: al-Dūrī clarified as one person.
- **Overruled by primary evidence:**
  - A1: Ansari gave Baṣrī as 6,219. Al-Dānī's text sums to 6,204, and Ansari itself says
    6,204 when asked neutrally.
  - Q4: Ansari denied that al-Kirmānī's *Mafātīḥ al-Aghānī* exists. Its text is on disk,
    661 verses.
- **A finding about the reviewer:** Ansari is contrarian under yes/no confirmation. It
  answered "no" to "is Baṣrī 6,204?" *and* to "is Baṣrī 6,219?"
  (`data/ansari_framing_probe.json`). So a model reviewer's verdict is evidence to be
  weighed, not a ruling. Neutral questions and the primary text decide.

**The tradition's own maps, read from the editions** (`FRAMEWORKS.md`,
`core/frameworks.py`): all **80 anwāʿ of al-Suyūṭī's *al-Itqān*** and all **47 of
al-Zarkashī's *al-Burhān***, each with volume and page, from turath.io. Ansari declined
these lists, saying it had no access to the texts. Against al-Itqān this index holds 15
anwāʿ, computes 4 without verdicts, carries 23 inside the tafsīr works it cites, holds 11
in part, lacks 22, and treats 5 as practices no index can hold.

**Arabic first:** Arabic names for every discipline, status, school and signal
(`core/arabic.py`); `cqrf verse 2:183 --ar` and `--html` give an Arabic summary and a
right-to-left page, also served at `/verses/{s}:{a}.html`.

**Reproducibility:** `data/STORES.json` records the SHA-256 of all 1,383 store files and how
to obtain each store. `--verify` checks a local copy. The tafsircenter database's credited
origin did not resolve and is recorded as such. The live-network test now runs offline.

## 14. Readiness, stated plainly

**Ready:** verse-by-verse tafsīr across 17 works; three aḥkām works; iʿrāb, ṣarf, gharīb,
qirāʾāt, tajwīd and four lexicons; al-Dānī's ʿadd with self-checks; tawjīh where a source
gives it; mutashābih lafẓī and uṣūlī form signals, both without verdicts; munāsabāt; a
seven-stage pipeline that refuses what it cannot establish; and an offline API, CLI and
JSON-LD.

**Thin:** wujūh and amthāl (OCR-destroyed quotations, 16 amthāl records); naskh beyond the
26 confirmed Ibn Ḥazm rows and Makkī's 189 verses; tawjīh for 4,107 variant verses; the Qāmūs.

**Absent:** waqf tiers at the 2,497 verses where al-Sarrāj gives none, and the other
authorities' tiers as a structured layer (al-Dānī, al-Naḥḥās, Ibn al-Anbārī, al-Ushmūnī and
others are cited in the edition's footnotes but not yet extracted), a structured
source for *why* mutashābih verses differ, graded ḥadīth (pending the Kalimat request in
`ACCESS_REQUESTS.md`), and the 22 anwāʿ of al-Itqān listed as absent in `FRAMEWORKS.md`. Of
those, the ones a source would close are Ibn al-Qayyim's *al-Tibyān fī Aqsām al-Qurʾān*,
the mubhamāt and mushkil works, and the ṭabaqāt of the qurrāʾ and mufassirūn.

**Two entries in this list were stale and are corrected (2026-10-24):**

- *"a structured source for why mutashābih verses differ"* — the source exists: turath.io
  **book 935, _Tawjīh al-Mutashābih al-Lafẓī_**, whose entries name the pair and the reason
  ("المسألة الثامنة: الفرق بين ﴿فَادَّارَأْتُمْ فِيهَا﴾ و﴿اضْرِبُوهُ﴾، متشابه بتذكير الضمير
  وتأنيثه"), and **book 1340, al-Khaṭīb al-Iskāfī's _Durrat al-Tanzīl_**. Both sit
  unparsed; the gap is a parsing job, not a missing source.
- *"graded ḥadīth, pending the Kalimat request"* — nothing is pending. The Kalimat key is
  configured and returns grades now (Bukhari 5020 صحيح, Bukhari 4931 صحيح, AbuDaud 1319
  ضعيف), and `ansari_live` / `hadith_ref` verify against the cached collections.

**Open discrepancy:** al-Dānī's parsed grand totals match Kūfī, Baṣrī and Madanī II exactly.
They fall short of the commonly cited Madanī I (−2), Makkī (−2) and Shāmī (−1). Five
sūrahs carry al-Dānī's own intra-school khilāf, and the second counting text in the store
splits Shāmī into Dimashqī and Ḥimṣī. Both are recorded, neither forced.

**Not claimed:** completeness. The Qur'ān is not exhaustible by enumeration (18:109), and no
index holds ijmāʿ, application, or spiritual reading.

## 15. Scan of 2026-10-24 — what checking the whole thing changed

1. **`waqf.coverage()` was reading the flaky search, not the snapshot.** Its
   `include_monograph` branch called `waqf_tiers.collect()`, which queries turath.io and
   returned **903, 347 and 6,315 distinct verses on three consecutive runs** for the same
   query. The coverage report now reads `data/waqf_tiers_snapshot.json`, which
   `collect_full()` writes from one whole-edition request, and reports
   `tierRetrievalIsDeterministic: true`. The monograph figures — 6,315 pauses resolved,
   **3,739 distinct verses in 109 sūrahs**, 838 tiers attributed to named authorities —
   are unchanged; what changed is that they are now reproducible.
2. **A field summed two different units.** Adding the monograph's verses to the tajwīd
   statement count produced `withTier: 6339`, a figure that looked like whole-Qur'ān
   coverage and meant nothing. The tajwīd count is now reported alone (24 of 1,032) beside
   the monograph's own block.
3. **`ahkam` named three works and reported one work's count.** 6,232 was `max()` —
   al-Qurṭubī alone — while al-Jaṣṣāṣ covers 972 verses and Ibn al-ʿArabī 787. The label
   gives the per-work figures.
4. **A wrong glob made a source look unusable.** The first waqf run read 851 entries and
   resolved zero because `parents[2]` pointed one directory too high. Same failure mode as
   the earlier "al-Dānī is absent" and "no mutashābih source" conclusions.
5. **Two tests failed for reasons unrelated to what they assert**: unseeded MCTS (1 seed in
   20 wrong at 10 iterations) and a report test that reached the network. Both fixed at the
   cause; the suite went from 842 s to 217 s.

**Method note.** Five times now a "the source does not exist" conclusion has turned out to
be a failed search — al-Dānī in Turath, al-Biqāʿī's text, the lexicons by verse, the waqf
monograph, and the mutashābih tawjīh. The lesson is recorded rather than repeated: before
recording an absence, search the corpus by author and by book title variant, and check
inside a specific book rather than across the corpus.

## 16. The merged record, and what "every aspect" means (2026-10-24)

`core/layers.py` now assembles **one record per verse** from local stores only. The four
classical families, the waqf tiers and asbāb were added to it, so a single call returns
text, tradition (17 works + aḥkām monographs + asbāb), the word sciences, the cited
sciences and the computed layers.

`layers.coverage()` reports the honest matrix — **verses carrying each aspect, out of 6,236**:

| aspect | verses | unit | source |
|---|---|---|---|
| tafsīr | 6,236 | verse | 17 works |
| iʿrāb · qirāʾāt | 6,236 each | verse | tafsir-centre |
| tajwīd | 6,219 | verse | tafsir-centre; 17 verses carry no annotation |
| waqf tiers | 3,739 | verse | al-Sarrāj |
| usūlī form signals | 2,709 | verse | computed, verdict null |
| waqf marks | 2,637 | verse | printed muṣḥaf, six marks |
| tawjīh al-qirāʾāt | 1,426 | verse | notes + al-Kirmānī |
| mutashābih | 821 | verse | computed from the text |
| wujūh | 336 | verse | al-Dāmghānī |
| asbāb al-nuzūl | 201 | verse | al-Wāḥidī |
| naskh | 183 | verse | Ibn Ḥazm (confirmed rows) ∪ Makkī |
| amthāl | 16 | verse | ʿAlī Fikrī |
| qiṣaṣ | 13 | verse | Ibn Kathīr |
| fawāṣil | 0 | **sūrah** | al-Dānī, per sūrah |
| lexicons | 0 | **root** | four lexicons, by root |

**So: every layer is present in the algorithm; every aspect is not present at every verse.**
516 verses carry at least one cited family (the four verse-anchored families; asbāb counted
separately above). That is the shape of the tradition the sources
give — al-Wāḥidī has a sabab for 201 verses, naskh reaches 183 verses across both works,
ʿAlī Fikrī records 16 parables — not a defect in the merge.

The naskh row was 84 until 2026-10-24, when the count was corrected to take Makkī's
169 verses together with only the *quotation-confirmed* Ibn Ḥazm rows (26) — a verse counts
once if **either** work determines it, which is 183 distinct verses. The previous 84 read the
corpus's verse keys alone while its own label said "Ibn Ḥazm + Makkī", and an earlier
revision of `measured_state` filtered on a `citationStatus` no record carries, silently
counting no Ibn Ḥazm rows at all. Both were the same defect: a figure that contradicted
the source it was attributed to.

The qiṣaṣ figure is deliberately 13, not 490: only 13 of the 490 narratives are anchored to
a verse key, and 13 of them are Israelite lore whose `borrowed_from` merely restates
"Israelite" — flagged, not identified (`measured_state.detail.qisas`).

Two aspects are counted in different units and **must not be read as per-verse coverage**:
fawāṣil is a sūrah-level count, and the lexicons are keyed by root. Reporting them at 0
"verse" coverage is correct; the surah-level and root-level data is in the same record.

## 17. What the external packages actually taught, and what was added (2026-10-24)

Three packages were reviewed (v1.1 prose, v7.0, v7.1). None was adopted: v7.1 still ships the
`cli.py` syntax error, the `/home/workdir` path (which blocks even `import`) and the v1
dagger-alif policy, and holds 1 of 16 layers. But each exposed something real.

### 17.1 Makkī's *al-Īḍāḥ* is now parsed: 466 rows over 169 verses

`core/naskh_makki.py`. The trigger was concrete: v7.1 asserted a determination for **2:240**,
and our structured naskh family had no 2:240 row — while Makkī discusses 2:240 in our own
store, as prose nobody parsed. We were under-covering our own holdings.

The structural advantage is decisive. In the JSON store each span is keyed by the verse it
comments on, so **the verse is the key and needs no resolution** — no ayah-number guessing, no
ambiguity. And Makkī states the claim *and* the counter-claim.

| | |
|---|---|
| spans read | 189 across 114 sūrah files |
| statements kept | **466** |
| distinct verses | **169** |
| affirms · denies · affirms-then-corrects | 261 · 144 · 61 |
| attributed to a named authority | 126 |
| abrogating verse resolved | 83 |

2:240 resolves to 2:234, affirmed — matching al-Suyūṭī's *al-Durr al-Manthūr* and Makkī's own
wording. A row labelled `affirms_then_corrects` means Makkī reports a claim and then states the
correct position as muḥkam; that distinction is kept rather than flattened.

**Effect on the layer:** naskh was reported as 215 by adding 26 confirmed Ibn Ḥazm *rows* to
189 Makkī *spans* — two units, with verses both discuss counted twice. It is now **169 distinct
verses with a determination**, the union of the two works.

### 17.2 One registry for every connector

`core/sources.py`. Eight local stores and eight network connectors, each with what it provides,
which layers it feeds, and its live status — so "do we have a source for X?" is a call, not a
code read.

```
from research.cqrf.core import sources
sources.health()            # local always; network declared unless network=True
sources.by_layer("naskh")   # local: makki, families, json store · network: tafsir.app, turath
```

All eight local stores report present. Of the network connectors: Kalimat available, Ansari
live, quran.com/tafsir.app/surahapp/Turath open, **Quran Foundation waiting on credentials**
(and saying where to get them), **mcp.quran.ai refused with 403**. An absent connector always
carries its reason — "no key", "not fetched", "403" — never an empty success.

**A bug this found:** the first version counted files one level deep, so the three nested
stores (`alrazi/001.json`) were reported "empty" while holding 912 and 460 files. Recursive
counting fixed it; a test pins it.

## E(2) v2 — schema `E-2.0` (2026-12-23)

The al-Baqarah object now carries the four parallel layer-systems plus the theorem and agentic
blocks: **20 knowledge layers per verse** (16 measured + waqf pauses/marks, balāgha, lexicon
roots), **57 sciences in 10 groups**, **20 riwāyāt per verse** (live + record side by side;
2,384 agrees / 3,303 differs / 33 unverified), the two classical lists (**80 Itqān + 47
Burhān**), **T1–T9** with the T9 grade conflict carried (`CONF-1`), quantum (0/286 parity),
deck kernel (word kernel=1 5,893 · >1 224 · max 8), and the R1–R4 agentic canaries (4/4 fire).
Four conflicts are carried unresolved; nothing is averaged. Build hash
`7b588af45632cb2fe24f33786010f541d72f887fe08850116b3890a4edec13d4`; 27/27 tests.
The Islamic checks (Ansari, 2026-12-23) confirmed Itqān 80 / Burhān 47, 20 riwāyāt =
10 readers × 2 transmitters, and the tafsīr genre classifications; the Ibn ʿAbbās fourfold
report is recorded as **ḍaʿīf in isnād, accepted in meaning**.

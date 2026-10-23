# The classical corpus: what is actually on disk

Date: 2026-10-22. Every figure below was produced by a command in this repository, not estimated.

## 1. What was fetched

`tafsir.app` ("al-Bāḥith al-Qurʾānī") serves a per-verse reading of its catalogue at
`/{slug}/{surah}/{ayah}`. A bulk fetch now holds five works verse-complete:

| Work | Slug | Verses | With printed page | Chars |
|---|---|---|---|---|
| al-Rāzī, *Mafātīḥ al-Ghayb* | `alrazi` | **6,236 / 6,236** | 5,748 | 50.7M |
| Ibn ʿĀshūr, *al-Taḥrīr wa-l-Tanwīr* | `ibn-aashoor` | **6,236 / 6,236** | 6,025 | 42.1M |
| al-Bayḍāwī, *Anwār al-Tanzīl* | `albaydawee` | **6,236 / 6,236** | 2,180 | 6.9M |
| al-Biqāʿī, *Naẓm al-Durar* | `nathm-aldurar` | **6,236 / 6,236** | 4,951 | 14.6M |
| al-Zamakhsharī, *al-Kashshāf* | `kashaf` | **6,222 / 6,236** | 0 | 15.6M |
| al-Ṭabarī, *Jāmiʿ al-Bayān* | `tabari` | **6,236 / 6,236** | 0 | 12.6M |
| al-Qurṭubī, *al-Jāmiʿ li-Aḥkām al-Qurʾān* | `qurtubi` | **6,232 / 6,236** | 0 | 26.0M |
| al-Ālūsī, *Rūḥ al-Maʿānī* | `alaloosi` | **6,236 / 6,236** | 4,132 | 47.0M |

Total: **49,870 of 49,888 verse-spans across eight works**, zero failed requests, 429 MB on
disk under `research/data/tafsir_app/`.

Reproduce with:

```
python3 -m research.cqrf.tools.fetch_tafsir_app --status
python3 -m research.cqrf.tools.fetch_tafsir_app --works alrazi kashaf ibn-aashoor albaydawee nathm-aldurar
```

The run is resumable: one file per (work, surah), skipped when already present.

## 2. Why this matters

These were the five disciplines the map recorded as having no source, or as cited but never
held. Each now has text at every verse:

- **kalām** — al-Rāzī. The work closes theology and rational exegesis together.
- **balāgha (maʿānī, bayān, badīʿ)** — al-Kashshāf and al-Bayḍāwī.
- **maqāṣid** — Ibn ʿĀshūr.
- **munāsabāt** — al-Biqāʿī, with printed pages, so the 2,750 citation edges now have text
  beneath them.

## 3. The 14-verse al-Kashshāf gap

Not a fetch failure: those verses carry no separately anchored commentary. They are
7:107–108, 26:223–224, 29:49–50, 44:47–50, 54:7–8, 80:41–42. At each, the page holds the
verses in `preloaded-data` but no commentary element, because al-Zamakhsharī's comment on them
is attached to the preceding passage. Recorded as `not_in_work`, never as absence of the work.

## 4. What the catalogue advertises but does not serve

The site lists these; a verse request returns no commentary body. They are **not** live
through this module, whatever the catalogue says:

- `mufradat-ragheb`, `lisan`, `maqayees`, `qamoos` — lexicons, addressed by word not verse
- `ahkam-ibn-alarabee`, `aljasas`, `alikleel` — aḥkām works
- `alnashir`, `tahbeer-altayseer` — qirāʾāt works

`tafsir_app.SERVED_PER_VERSE` and `LISTED_NOT_SERVED` record the split, and a test fails if the
two sets ever overlap. So the lexical-semantics and aḥkām tiers remain **open**, contrary to
first impressions from the catalogue page.

## 5. Per-verse audit

`tafsir_app.lens_audit(surah, ayah)` reports every lens for one verse. For 2:60 it returns
**24 sources present of 29**, spanning 15 lenses: `mathur/ray, balagha, kalam+balagha, maqasid,
munasabat, nahw, sarf, qiraat, tajwid, irab, fawasil, makki_madani, tafsir, surah_names, fadael`.

## 6. Still open

1. **Waqf wa-l-ibtidāʾ.** The stored tajwīd data carries an explicit stop instruction for
   **1,357 of 6,236 verses (21.8%)** — e.g. "لا يقف القارئ على {فَانْفَجَرَتْ}" for 2:60 — but
   there is no systematic waqf-type classification, and neither al-Naḥḥās's *al-Qaṭʿ wa-l-Iʾtināf*
   nor a dedicated waqf work is in the tafsir.app catalogue. The QF
   `/qiraat/junctures/by_verse` endpoint supplies reading boundaries at word level, not the
   classical waqf taxonomy.
2. **Lexicon and aḥkām tiers** — listed on tafsir.app, not served per verse. The aḥkām lens is
   partly covered by al-Qurṭubī; Ibn al-ʿArabī and al-Jaṣṣāṣ are not.
3. **Hadith↔verse links, qirāʾāt junctures, answers** — behind the QF JWT
   (`qf_auth.py` is ready; free registration at `dev-console.quran.foundation`).
4. **Awāʾil/awākhir al-nuzūl, kayfiyyat al-waḥy** — ḥadīth matters; the QF hadith-references
   endpoint is the route.

## 7. Provenance discipline

Every span stores its verbatim OCR text, locator, printed page when detected, retrieval
timestamp, and the notice that it is OCR and uncorrected. Three defects were caught by checking
rather than assuming, and each is now a test: site chrome leaking into stored text (every page
names the collection, so marker-counting failed); a length floor that mislabelled al-Rāzī's own
cross-references as missing pages; and an element boundary that truncated bodies at the first
nested `</div>`.

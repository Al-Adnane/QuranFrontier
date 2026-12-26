> **SUPERSEDED (2026-12-25):** current verified state is `docs/FUNCTIONING_MODEL.md`. Retained in place because `core/facts.py` provenance and tests read it.

# Achieved state — measured 2026-10-22

Every figure below came from a command in this repository. Where a claim could not be
verified, it says so instead of asserting it.

## 1. The question the project set out to answer

Can a computational model hold **every classical lens of tafsīr, at every verse**, without
generating commentary and without inverting the tradition beneath a mathematical view?

The answer now is: for the tafsīr and word-science layers, yes at verse granularity; for
five lenses, no, and this document names them.

## 2. What is on disk

### 2.1 The classical corpus (new)

Eight works, fetched per verse from tafsir.app:

| Work | Lens it serves | Verses | With printed page |
|---|---|---|---|
| al-Rāzī, *Mafātīḥ al-Ghayb* | kalām + balāgha | 6,236 / 6,236 | 5,748 |
| Ibn ʿĀshūr, *al-Taḥrīr wa-l-Tanwīr* | maqāṣid | 6,236 / 6,236 | 6,025 |
| al-Bayḍāwī, *Anwār al-Tanzīl* | balāgha | 6,236 / 6,236 | 2,180 |
| al-Biqāʿī, *Naẓm al-Durar* | munāsabāt | 6,236 / 6,236 | 4,951 |
| al-Ṭabarī, *Jāmiʿ al-Bayān* | maʾthūr | 6,236 / 6,236 | — |
| al-Ālūsī, *Rūḥ al-Maʿānī* | tafsīr | 6,236 / 6,236 | 4,132 |
| al-Qurṭubī, *al-Jāmiʿ li-Aḥkām* | aḥkām | 6,232 / 6,236 | — |
| al-Zamakhsharī, *al-Kashshāf* | balāgha | 6,222 / 6,236 | — |

**49,870 of 49,888 verse-spans, 23,036 carrying the edition's printed page, zero failed
requests, 429 MB.** The 18 gaps are real: those verses have no separately anchored
commentary because the author's comment sits under the preceding passage.

### 2.2 The local tafsīr database

Five works at **6,236 / 6,236 each**: al-Ṭabarī, Ibn Kathīr, al-Baghawī, al-Saʿdī,
al-Muyassar. Plus word-level sciences at full coverage: iʿrāb 6,236, tajwīd 6,236, qirāʾāt
6,236 verses, rasm 77,432 / 77,432 words, word meanings 77,432 / 77,432.

### 2.3 Qur'anic sciences by the verse

- `tafsir_direct` — al-Qurṭubī, al-Wasīṭ (Tanṭawī), Maʿārif al-Qurʾān, Fī Ẓilāl al-Qurʾān
  via quran.com, with al-Qurṭubī's printed page markers recovered inline (`[ ص: 393 ]`).
- `sura_app` — 18 projects at dev.surahapp.com: al-Dānī's *al-Bayān* and al-Jaʿbarī's
  *Ḥasan al-Madad* (the two counting schools), Ṣaḥīḥ Asbāb al-Nuzūl, al-Mukhtaṣar, iʿrāb,
  taṣrīf, tajwīd, Makkī/Madanī studies, surah names and fadāʾil.
- `granular_sciences` — the five that were declared unreachable: **86 citations across all
  five** (naskh 16, wujūh 22, qiṣāṣ 16, amthāl 16, fawāṣil 16), each with book, volume and
  page, plus three named anchors for al-Dānī.
- `kalimat` — the index behind Ansari's hadith search, keyed, with `matn`, isnād and grade.
- `hadith_ref` — seven collections cached, **two numbering systems** reconciled, Arabic-aware
  scoring.
- `qf_auth` — the Quran Foundation OAuth2 client, ready; three endpoints await a free key.

## 3. One verse, every lens

```
python3 -m research.cqrf.tools.verse_report 2 60
```

For 2:60 it assembles **17 tradition works** (5 local, 4 quran.com, 8 tafsir.app), iʿrāb,
28 word meanings, qirāʾāt divergence at five words, eight surah-level projects, and — with
`--evidence` — verified ḥadīth. Order is fixed:

```
1_text → 2_tradition → 3_disciplines → 4_evidence → 5_mathematics
```

Hadith follow the tradition because a ḥadīth is *dalīl*, not *tafsīr*. Mathematics is last
and labelled auxiliary.

## 4. The mathematical layer, unchanged and intact

Eight Lean files (58 declarations) under `research/math/formal/`, including the corrected
deck-kernel refutation, the T1 strip bounds, the gap law for all ℓ ≥ 2, and r₃(8) = 4. These
are unaffected by the corpus work and remain `machine_complete`.

## 5. Corrections made during this work

Five claims were wrong and are now right, each pinned by a test:

1. **"Ansari cannot deliver per verse"** — it can; it returns ḥadīth with collection,
   number and grade. It cannot return located tafsīr.
2. **"Half the hadith pointers are wrong"** — partly an artifact. The scorer matched only
   Latin letters, so every Arabic matn scored 0.0. Fixed, Tirmidhi 3009 verifies at 0.714.
3. **"al-Dānī is absent from Turath"** — he is book 5542. The failure was searching the
   corpus instead of inside a book.
4. **"al-Biqāʿī is link-graph only"** — the corpus holds his text at every verse.
5. **A word count of 28 (or 24)** — the verse has 32 raw pieces, of which 28 are words after
   removing ۞ and three ۖ. Both earlier figures were wrong for different reasons.

Four parser defects were also caught by checking, not by rereading: site chrome leaking into
stored text, a length floor mislabelling al-Rāzī's cross-references as missing pages, an
element boundary truncating bodies at the first nested `</div>`, and a cross-reference in a
hadith line stealing another collection's locator.

## 6. What is still missing, precisely

| Lens | Why | What would close it |
|---|---|---|
| **Waqf wa-l-ibtidāʾ** | 1,357 of 6,236 verses (21.8%) carry an explicit stop instruction in the tajwīd store, but no waqf-type classification. al-Naḥḥās's *al-Qaṭʿ wa-l-Iʾtināf* is not on tafsir.app. | an edition of al-Naḥḥās or al-Ushmūnī |
| **Lexicon tier** | al-Rāghib, Lisān, Maqāyīs, Qāmūs are listed on tafsir.app but serve no verse body | word-keyed retrieval, or another host |
| **Aḥkām tier** | Ibn al-ʿArabī, al-Jaṣṣāṣ, al-Kilāʿī same problem; al-Qurṭubī partly covers it | another host for those three |
| **Hadith ↔ verse links** | `/hadith_references/by_ayah` returns 401 without a JWT | free registration at dev-console.quran.foundation |
| **Qirāʾāt junctures at word level** | same 401 | same key |
| **Awāʾil/awākhir al-nuzūl, kayfiyyat al-waḥy** | ḥadīth matters, not commentary | the hadith-references endpoint |
| **mcp.quran.ai** | every request from this machine gets nginx 403, including `/documentation` | a network that is not refused |

## 7. Verification

```
env -u KALIMAT_API_KEY python3 -m pytest research/cqrf/tests -q
# 284 passed, 3 skipped
```

Run with the API key unset on purpose, so nothing in the default path depends on a credential.
One test, `test_mcts_with_stub_generator_finds_certified_gap`, is flaky under full-suite load
and passes in isolation; that is recorded rather than hidden.

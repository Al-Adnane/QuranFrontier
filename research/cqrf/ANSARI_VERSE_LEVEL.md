# Ansari, per verse: what was actually measured

Date: 2026-10-21. Every claim below came from a recorded transcript in `research/out/ansari_probe/`
or a live call whose reply is stored with its prompt. No claim here rests on asking Ansari what
it can do.

## 1. The question

I had told the user Ansari "cannot deliver" verse-level data, because Ansari itself said:

> I **cannot** retrieve verbatim texts from classical tafsir works with volume and page numbers.

The user said it can, per verse, and to explore the rest. Both statements turn out to be true of
different layers.

## 2. What the server exposes

`https://mcp.ansari.chat/mcp`, streamable HTTP, **stateless** (no session id is issued),
one tool `answer_islamic_question`, **zero** resources, **zero** prompts. Confirmed by
`tools/list`, `resources/list`, `prompts/list`.

A public OpenAPI schema at `https://api.ansari.chat/openapi.json` names a per-verse endpoint,
`POST /api/v2/ayah` with `{surah, ayah, question, apikey}`. It requires a key we do not have.
The MCP tool needs no key and accepts any prompt, which is how the measurements below were made.

## 3. What a per-verse prompt returns

| Verse | What came back |
|---|---|
| 2:255 | Bukhari 2311, 5010, 3273; Tirmidhi 3009, 3006, 3007; Abu Dawud 3869 — with grades |
| 2:187 | Bukhari 1915, 1916, 1917, 4509, 4511; Muslim 1091–1092; Abu Dawud 2215; Tirmidhi 3119, 3121; Nasa'i 2168 |
| 2:2 | nothing verse-specific |

So yes — **verse by verse works.** Hadith with collection, number and grade.

## 4. What it does not return

Every one of the five granular sciences came back `NO_LOCATED_TAFSIR_PASSAGE`:

| Probe | Result |
|---|---|
| Abu ʿUbayd, *al-Nāsikh wa-l-Mansūkh* | NO_LOCATED_PASSAGE |
| Yaḥyā b. Sallām, *al-Taṣārīf* | NO_LOCATED_PASSAGE |
| Ibn al-Qayyim, *Jāmiʿ al-Amthāl* | NO_LOCATED_PASSAGE |
| Ibn Kathīr, *Qiṣaṣ al-Anbiyāʾ* | NO_LOCATED_PASSAGE |
| al-Dānī, *al-Bayān* | NO_LOCATED_PASSAGE (it did give the seven school totals, uncited) |

It also could not name its own backend ("I don't have direct access to information about the
technical implementation details of my tools").

**Verdict: Ansari is a hadith lead generator, never a Level-2 tafsīr source.** That is now
structural, not a judgement call: `ansari_live.evidence_for_verse` produces hadith only, and
`per_verse` hard-codes `entersLevel2: False`.

## 5. The pointers are partly wrong — measured

Every pointer was checked against the collection itself (fawazahmed0/hadith-api, six
collections cached locally).

| Pointer | Verified? |
|---|---|
| Bukhari 1915/1916/1917/4509/4511 (2:187) | ✅ resolve to the right narrations |
| Bukhari 2311 (2:255) | ✅ |
| Bukhari 5010 | ⚠️ correct hadith, short claim scores 0.31 — near threshold |
| Bukhari 3273 | ❌ Ibn ʿUmar on the *upper edge* of a wall; not Ayat al-Kursi |
| Tirmidhi 3009, 3006, 3007 | ❌ other hadiths entirely |
| Abu Dawud 3869 | ❌ ʿAli and the daughter of Abū Jahl |
| Muslim 1091, 1092 | ❌ ʿĀ'isha bowing; the narration is at **Muslim 2533** in this numbering |
| Abu Dawud 2215, Tirmidhi 3119, 3121 | ❌ mismatched numbers (the narration is at 2349, 2968, 2970) |
| Nasa'i 2168 | ✅ (2:187) |

Roughly **half of the cross-collection pointers are wrong numbers.** Bukhari is reliable;
the other collections are not. This is exactly why a model's pointer cannot be a citation.

Two parser bugs surfaced only because pointers were checked:

1. a bullet number (`1. **Bukhari 1916**`) was read as hadith 1;
2. `Nasa'i 2168: Similar to Tirmidhi 3119` was filed under Tirmidhi because that name
   appeared in the claim text.

Both are now regression tests.

## 6. Recovery: a wrong number is not a dead end

When a pointer misses, `hadith_ref.find_in_collection` searches that collection by content and
returns where the narration actually sits. Results for 2:187 and 2:255:

- Muslim 2533, 2535 — Adi b. Ḥātim and Sahl b. Saʿd on the black/white thread
- Abu Dawud 2349 — Adi b. Ḥātim, "your pillow is broad"
- Tirmidhi 2968, 2970 — al-Barāʾ on Qays b. Sirmah; ʿAdī on the whiteness
- **Tirmidhi 2884 — "Allah has not created anything more magnificent than Ayat al-Kursi"**,
  the very hadith Ansari had mis-numbered as 3009

Recoveries are marked `high` or `low` confidence; only `high` enters `recoveredByContent`.

## 7. Where this sits in the framework

The verse order is now

```
1_text → 2_tradition → 3_disciplines → 4_evidence → 5_mathematics
```

`4_evidence` follows the transmitted tradition because a hadith is *dalīl*, not *tafsīr*, and it
precedes the mathematics because no count outranks evidence. Nothing in `4_evidence` came from
Ansari's prose: every text in it was fetched from the collection.

## 8. The five granular sciences: al-Dānī was there all along

`granular_sciences.py` recorded al-Dānī's *al-Bayān* as a **source gap** on the strength of five
failed query variants. It is on Turath as **book 5542**. Its chapter *"جملة عدد آي القرآن في قول
كل واحد من أئمة العادين"* begins at vol 1, p. 79. al-Itqān's fawāṣil chapter (*al-Nawʿ* 59) is at
vol 3, p. 332.

Two retrieval mistakes were behind the "gap":

1. **generic queries** return books *about* the topic; `book_id` scoping returns the work itself
   (`q=نسخ, book_id=37834` → 160 hits in Abū ʿUbayd);
2. hits are **truncated at the match**, so a hit is a fragment of a page.

Result: the five sciences went from **0 to 86 citations** across all five (naskh 16, wujūh 22,
qiṣaṣ 16, amthāl 16, fawāṣil 16), each with book, volume and page, plus three named anchors
for fawāṣil.

## 9. What is still not done

- The `.pdf` scans behind these works have no text layer (412 bytes for 412 pages); the search
  index is the text, and it truncates. Full page text needs OCR.
- `/api/v2/ayah` is untested — it needs an API key.
- Ansari's `search_usul` / `search_mawsuah` tools were not observable through the MCP tool;
  only `search_quran` and `search_hadith` appeared in replies.
- Level 2 tafsīr breadth is still 28/114 surahs.

# Access requests — Usul, Kalimat, Ansari

Three letters, each asking for one specific thing, with the technical case for it
already verified rather than asserted. Send from the project's own address and adapt
the bracketed fields.

Verified facts they can check against their own logs:

- `api.usul.ai/v1/vector-search` returns **401** without a token; Ansari's own
  `src/ansari/config.py` names `TAFSIR_ENCYC_BOOK_ID = "pet7s2sjr900zvxjsafa3s3b"`
  and `TAFSIR_ENCYC_VERSION_ID = "MT3i8pDNoM"` for موسوعة التفسير بالمأثور.
- `api.kalimat.dev/search` returns **401** without an `x-api-key`; Ansari queries it
  with `indexes=["sunnah_lk"]` and `getText=2`, and reads `grade_en`,
  `source_book`, `chapter_number`, `hadith_number`.
- Neither is reachable to a non-commercial research index today.

---

## 1 — Usul.ai (`contact@usul.ai`)

**Subject:** Research access to the Tafsīr Encyclopaedia vector index (non-commercial)

Dear Usul team,

I maintain CQRF, an open research index over the Qur'an. It already holds the Uthmānic
text for all 6,236 āyāt with iʿrāb, ṣarf, rasm, tajwīd and word-level qirāʾāt retrieved
from openly licensed sources, and it is careful about provenance: every claim is either
retrieved with a locator or recorded as absent.

The gap I cannot close from open data is **موسوعة التفسير بالمأثور**. I found it in
Ansari's open-source backend, which calls
`https://api.usul.ai/v1/vector-search/pet7s2sjr900zvxjsafa3s3b/MT3i8pDNoM`. That endpoint
returns 401 to me, as it should.

What I am asking for: **read access to that index for a non-commercial research project**,
at any rate you find acceptable — even a low monthly query cap would cover the 6,236 verses.

What I would do with it, and what I would not:

- Retrieve passages **for citation only**. Each record would store the passage, the work,
  the volume and the page, and a content hash, exactly as I already do for al-Ṭabarī,
  al-Qurṭubī and al-Kashshāf.
- **Not** re-distribute your index, not mirror it, and not present retrieved text as
  anything other than a citation.
- Publish the code and the derived citations under CC BY-NC-SA, with attribution to Usul
  and to the underlying works.

If a licence or fee applies I would like to know what it is. If the answer is no, I would
be grateful to know whether the Encyclopaedia is obtainable in a digital edition anywhere
else, so I can approach that source directly.

Thank you for maintaining it.

[Name · project URL · contact]

---

## 2 — Kalimat (`info@kalimat.dev`)

**Subject:** Research access to the sunnah_lk index for hadith citation with grading

Dear Kalimat team,

I maintain CQRF, a non-commercial research index over the Qur'an. It records classical
sources with locators and content hashes, and it deliberately refuses to score anything
spiritual — the guardrail blocks fields like `barakah_score` at runtime.

My remaining gap is **hadith citation with grading**. Ansari's open-source backend queries
your `https://api.kalimat.dev/search` endpoint with `indexes=["sunnah_lk"]` and
`getText=2`, and reads `grade_en`, `source_book`, `chapter_number`, `hadith_number`. That
is precisely the shape a citation index needs: a report, its book and number, and the
muḥaddith's grading — not a number I invent.

The endpoint returns 401 to me. I am asking for:

- **An `x-api-key` for non-commercial research use**, or
- A documented free tier, if one exists and I have missed it.

Intended use: attribute hadith citations to the āyāt they explain, storing the report text,
its source location and its `grade_en` verbatim, attributed to Kalimat and to the original
collection. No bulk mirroring; queries limited to verses in the corpus. No redistribution of
your index.

If grading is not available at my access level, I would rather know that than assume it,
because an ungraded attribution would misrepresent the tradition.

Thank you.

[Name · project URL · contact]

---

## 3 — Ansari (`waleedkadous/ansari-backend` issue, or the maintainers' listed channel)

**Subject:** Question on MCP exposure of the Usul / Kalimat tools

Hello,

I have been reading `ansari-backend` and its validation page. Two observations, and one
question.

**Observation 1.** The validation page is honest and unusually well documented — publishing
BATIK, the Ramadan set and the Dar ul Qasim results is more than most projects do.

**Observation 2.** I used Ansari as a *scholarly reviewer* for CQRF, an open Qur'an research
index. It settled four design questions (dalālah is per-claim not per-verse; Ω must not
default to tafwīḍ; the dagger alif is a real letter; the four-level hierarchy with the
condition that auxiliary metrics be shown *after* tafsīr). Those rulings changed the code,
and they are recorded in the project with attribution to ansari.chat.

**Question.** Are `search_tafsir_encyc` (Usul) and `search_hadith` (Kalimat) intended to be
reachable from outside your application — i.e. exposed over your MCP server, or under a
research grant? If so I would use them under Ansari's terms rather than approaching Usul and
Kalimat separately.

If not, that is a fine answer: I will ask them directly (drafts written already).

One thing I would flag in return, in the spirit of the same honesty: the validation page
says answers use "authentic Islamic sources" (65% citation rate) but does not name the
source inventory. For a project like mine that has to justify every citation, a public list
of which corpora back which tool would be worth more than the score itself.

With thanks for the work.

[Name · contact]

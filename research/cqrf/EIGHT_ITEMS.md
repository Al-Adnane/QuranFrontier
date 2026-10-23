# The eight items: what was done, what the measurement showed

2026-10-22. Each item is answered by a command in the repository, and where the item could
not be done as stated, the reason is a measurement rather than an opinion.

## 1. The three QF endpoints — code ready, credentials are yours to create

`qf_auth.py` implements the OAuth2 client-credentials flow and calls
`hadith_references`, `qiraat/junctures`, `qiraat/matrix` and `answers`. It now reads
`.env` the same way the Kalimat client does, because both clients had the same defect:
the credential sat in a gitignored file while `available()` reported False.

I cannot register an app on your behalf — it needs an account at
`dev-console.quran.foundation`. Add three lines to `.env` and the three endpoints activate
with no code change:

```
QF_CLIENT_ID=...
QF_CLIENT_SECRET=...
QF_ENV=prelive
```

**Measured:** without a token each endpoint returns `401 invalid JWT`, which the client
reports as "not authorised", never as "no data".

## 2. Waqf taxonomy — not derivable; the plan would have invented 97.7% of labels

| | |
|---|---|
| Verses with a stop statement | 1,363 / 6,236 |
| Parseable pause positions | 1,032 |
| Statements naming a tier | **24** (تام 2, حسن 22) |
| Statements with no tier | **1,008 — 97.7%** |

So mapping 1,356 verses onto the four classical tiers was not possible from this corpus.
What *is* extractable is the **pause position and its polarity**, which is a real datum:
`2:60 → do not stop on فَانْفَجَرَتْ`; `2:2 → stop on رَيْبَ`.

`research/cqrf/core/waqf.py` records position, polarity, and the tier **only where the
source states one**, leaving `unspecified` otherwise. Closing the tier layer needs
al-Naḥḥās's *al-Qaṭʿ wa-l-Iʾtināf* or al-Ushmūnī's *Manār al-Hudā*; neither is on
tafsir.app, checked.

## 3. Lexicon lookup by lemma — the blocker is not the query shape

tafsir.app lists al-Rāghib's *al-Mufradāt*, Lisān al-ʿArab, Maqāyīs and Qāmūs, but a verse
request returns no commentary body — the content is fetched client-side from JSON, and
`/{slug}/{surah}/{ayah}/{word}` returns nothing. Measured across all 16 catalogue slugs:
**10 serve per verse, 6 do not**, and the six include all four lexicons plus both aḥkām works.

Querying by lemma cannot fix this, because there is no server-side endpoint to query. The
lexicon tier needs a different host or a full-text index of those four works.

## 4. The leading-zero bug — real, found, fixed

`_ayah_candidates("07", 2)` returned `"07"`. Verse keys are canonical `"2:7"`, so a
reference the OCR wrote zero-padded never matched and the row was silently dropped.

Fixed at the source: candidates are normalised through `int()` then `str()`. Now `"07" → "7"`,
`"078" → "78"`, `"٠٧" → "7"`. Two tests pin it, one of them end-to-end
(`find_verse_references("البقرة: ٠٧")` returns `(2, "7")`).

## 5. naskh rebuild — 94 records (not 80)

```
python3 -m data.quran.corpus_extraction.classical.build_corpus --family naskh
# naskh.ibnhazm.maktaba   94 records
```

## 6 and 7. The three extractors — built, wired, producing

`WujuhExtractor`, `AmthalExtractor`, `QisasExtractor` added to `extractors.py`, and
`build_family()` now dispatches by family instead of the hardcoded `if family == "naskh"`.

**1,075 records total:**

| Family | Records | Source |
|---|---|---|
| naskh | 94 | Ibn Ḥazm |
| wujuh | 475 | al-Dāmghānī, *al-Ashbāh wa-l-Naẓāʾir* |
| amthal | 16 | ʿAlī Fikrī |
| qisas | 490 | Ibn Kathīr, *Qiṣaṣ al-Anbiyāʾ* |
| fawasil | 0 | no edition |

Each extractor is bound to the structure of its own work — al-Dāmghānī's word-chapters and
"والوجه الثالث" faces, al-Fikrī's numbered "8 - مثل …" parables, Ibn Kathīr's prophet
chapters.

### Two things the build forced me to correct

**Verse attribution.** My first pass took the first parseable reference. It attributed a
parable about Quraysh to **55:9**. The reference is 473 of 475 wujūh rows as number-only,
so the resolver is now given the quoted text and each row is **labelled**:

| Family | quotation-confirmed | number-only |
|---|---|---|
| wujuh | 2 | 473 |
| amthal | 1 | 15 |

Dropping unconfirmed rows instead would have left 3 wujūh records; keeping them unlabelled
would have hidden that 99.6% rest on a number the OCR damaged. Labelling is the honest
middle, and it says plainly that this source's verse attribution is weak.

**Qiṣaṣ provenance.** The first version labelled 300 sections `thaqifi` on the strength of a
passing "رواه" anywhere on the page. That is over-attribution. The schema offered only
quranic/thaqifi/israeli/disputed — no state for "not established" — so a corpus that must
pick a provenance it cannot establish picks a wrong one. I added **`unassessed`** to
`QISAS_PROVENANCE`, the same fix as refusing a naskh boolean. Now: **466 unassessed, 11
thaqifi (isnād at the section head), 13 israeli (explicitly flagged, with the flag quoted).**

## 8. Fawāṣil edition — a source exists, but it is the wrong work for this family

The family expects al-Dānī's *Fawāṣil al-Suwar*: section headings under which a sūrah's
āyāt are grouped. What is verified and available is his *al-Bayān fī ʿAdd Āy al-Qurʾān* —
the **counting schools**, a related but different work — served per sūrah by surahapp.

Measured: **82 of 114 sūrahs** retrieved in one paced pass; the misses were HTTP throttling
(sūrahs 1–15 failed first, then the host recovered), not absence. A retry-spaced fetch would
close it, and it should, because that is the layer the numbering claims need.

But it cannot populate the `fawasil` family as schema'd. So **fawasil stays at 0**, and
`build_family` reports it as an edition with no verified source rather than pretending.

## Verification

```
python3 -m pytest data/quran/corpus_extraction/classical/tests   # 111 passed
python3 -m pytest research/cqrf/tests                            # 305 passed, 3 skipped
```

Eleven new tests cover the extractors and the leading-zero fix, including the two refusals:
that a face without a resolvable verse is not emitted, and that a passing marker is not an
isnād.

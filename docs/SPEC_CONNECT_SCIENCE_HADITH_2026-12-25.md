# Specification: connect the science and hadith modules to the Quran model

**Status: approved by Adnane and built on 2026-12-25. Not committed. Results are in section 9.**
All figures were measured on 2026-12-25 by read-only scripts.

## 1. Goal

`cqrf_cli analyse S:V` should also show, for that verse:

- the Bukhari and Muslim hadiths that quote it
- the science models that declare it as their source

Where there is no link, it says so. It never guesses one.

**What "connect" means here:** 19 science classes are connected, out of 263 working science files. For hadith, the texts are connected but none of the hadith code is; section 7 gives the reasons.

## 2. What the sources contain

| Source | Measured | Decision |
|---|---|---|
| `core/hadith/corpus/normalized_hadith.json` | 15,152 hadiths (7,589 Bukhari, 7,563 Muslim); 212 have no text in Arabic or English | Use the texts |
| The `related_verse_reference` field in that file | 8,566 links to only 19 verses; 4,199 of them go to 33:21. Hadith 1, on intentions, is linked to 2:208. Only 3 of the 8,566 are literal quotations | Do not use |
| `data/quran/data/verse_to_hadith_index.json.gz` | 30,000 links, of which 29,998 are labelled "Synthetic". The other 2 are linked to 2:183; one of them is "Religion is sincerity" | Do not use |
| `data/corpus/integrations/hadith_links.json` | 336 references; 237 have no hadith number but are graded sahih or hasan. The 99 numbered ones are unverified | Do not use |
| Science classes that declare verses (`islamic_source`) | 19 classes, 42 verses, 46 links; every verse number exists | Use the declared link |
| Science files that mention verses only in their description | 7 files: five `from_quran_modules`, `quran_linker.py` and the `tahrif_detection` package file | Leave out |
| `core/hadith/src/hadith_math/authentication.py` | Grades hadiths from preset weights (Bukhari 0.99, Musnad Ahmad 0.70) with no source given | Do not use |

## 3. The hadith link rule

A hadith is linked to a verse only when it **quotes** it: at least four consecutive words, inside Quran brackets in the Arabic text, that occur in one verse only. Words are compared without vowel marks, alef or hamza, because the hadith files and the Quran text spell these differently.

- **Result:** 1,082 links, 355 verses, 854 hadiths.
- **Independent check (Bukhari only):** some English translations print the verse number. Of 424 links that can be checked this way, 374 match exactly and 13 more are within three verses. That leaves 37. I read nine of them: each hadith does quote the matched verse, and the translation prints the number of a different one.
- **Muslim:** 347 of the 1,082 links are from Muslim, and none can be checked by printed number. I read ten at random, and all ten quote the matched verse.
- **Coverage:** 579 of 1,688 bracketed passages stay unmatched: 474 have fewer than four words, 61 are shared by several verses, and 44 do not match word for word.
- **"None found" is not "none exists".** 2:183 has no link. 2:255 has no certain link, but one passage it shares with another verse; shared passages are reported separately.

**Citation numbers.** The hadith file's own number restarts in each book, so 921 collection-and-number pairs are ambiguous. The build will take the number from the stored editions in `research/data/hadith_cache/`. I checked all 15,152 hadiths: each has the same text, in the same position, as the stored edition. Bukhari gets its standard number. Muslim gets its standard number where the edition has one (7,219 of 7,563) and otherwise the edition's running number, labelled as such.

## 4. What will be built

| # | Item | File |
|---|---|---|
| 1 | Script that builds both link tables, recording the source file's hash and the rule | `research/cqrf/tools/build_links.py` (new) |
| 2 | The tables: verse to hadith (collection, edition number, book, matched words) and verse to science model (name, declared source, equations) | `research/cqrf/data/hadith_quotations.json`, `research/cqrf/data/science_links.json` (new) |
| 3 | A small reader for both tables | `research/cqrf/core/links.py` (new) |
| 4 | Two new blocks in the verse analysis: `F16_hadith_quotations` and `F17_science_models` | `research/cqrf/core/analyse_all.py` |
| 5 | Tests | `research/cqrf/tests/test_links.py` (new) |

The model reads the tables only, so it does not depend on the hadith or science code to run.

## 5. Limits written into the output

- **Hadith block:** "This hadith quotes the verse." It does not say the hadith explains the verse, and it gives no authenticity score of ours. The collection is named.
- **Science block:** "The model's author names this verse as its source." It does not say the verse teaches the equation. The "classical" tier label in those files was written by their author and has not been checked against sources, so it is left out.
- **No numbers from science models are shown for a verse.** With no input they return figures from built-in defaults, which say nothing about the verse.

## 6. A separate problem found

Six files in `research/math/quran` count links from the placeholder index: `surah_object`, `verse_matrix`, `surah_model`, `surah_in_math`, `surah_formulas` and `math_only`. `quran_formalizer.py` and `final_jsonld.py` then label that count "measured". They look for the uncompressed index, which is no longer on disk. Two (`surah_model`, `math_only`) therefore count zero for every verse, and the other four stop with an error at that line. Outputs made earlier may contain placeholder counts.

**Proposed fix (item 6):** point the six files at the new quotation table, and label the count "hadiths quoting this verse". The placeholder index stays where it is, unused.

Two other places rely on the rejected `related_verse_reference` field and stay unchanged for now: `core/islamic/qf_core/verify/quran_hadith_linker.py`, which says it holds "8,566 authentic hadith linked to Quranic verses", and layer H6 of `research/math/hadith/framework.py`.

## 7. Not included

- **Hadith code:** `isnad_analysis` and `transformer` study narrator chains, not verses, and the stored narrator names still contain phrases such as "he told us". `research/math/hadith` describes whole books, not verses. The two models in `research/science/hadith` declare no verse.
- The other science files, which name no verse. Linking them by topic would be guesswork.
- Installing `torch`, or connecting the Traditions networks.
- Other hadith collections. Only English copies are stored locally, and the rule needs Arabic.
- Commits, deletions, or changes to files other sessions are working on.

## 8. Checks before delivery

- [ ] The tables rebuild to identical files, with 1,082 hadith links and 46 science links
- [ ] Every link points to a real verse and a real hadith, and every matched phrase is found in both texts
- [ ] Every citation number leads back to the same hadith text in the stored edition
- [ ] No synthetic entry and no `related_verse_reference` link appears in the tables
- [ ] `analyse 17:85` shows its hadiths; `analyse 2:178` shows both kinds; `analyse 2:183` reports none, with the reason; `analyse 2:255` reports the shared passage
- [ ] The CQRF and qmath tests still pass (825 at the last full run, plus one added since)
- [ ] The six math files give the new counts, and the `research/math` tests are no worse than today (206 passed, 11 errors: 3 files that cannot load and 8 tests missing a data file)
- [ ] Changed files are backed up first, in `_archive/connect_2026-12-25/`

## 9. Result

**Added during the build, after Adnane pointed out that the project already has an MCP for hadith.** The model already had a connection to Ansari over MCP (`research/cqrf/core/ansari_live.py`), which checks each hadith Ansari cites against the collections. It is now part of the verse analysis:

```bash
.venv/bin/python -m research.cqrf.tools.cqrf_cli analyse 2:183 --live
```

- Without `--live` the command stays offline. With it, only the verse number and a fixed question are sent to Ansari; to check a citation, its text may also be looked up in the Kalimat hadith index.
- **Bug fixed:** Ansari's reply for 2:183 cited a hadith, but the parser did not recognise the spellings "Abi Dawud" and "AbuDaud", or read the reference list, so it was dropped.
- **Live results:** 2:183 gives Abu Dawud 2179. 2:255 gives Bukhari 2311, Tirmidhi 3009 and Tirmidhi 3008. All four matched the collection text.
- **Limit:** some citations are confirmed through Kalimat, the index Ansari itself searches. That shows the citation is real; it is not an independent second source. The output names the index used.

**Correction to section 6.** Section 6 said two math files counted zero and four stopped at the index line. When run on surah 2, all six stopped with an error. All six now use the new table, but only `surah_in_math` runs:

| File | What still stops it (not caused by this work) |
|---|---|
| `surah_object`, `surah_formulas` | `data/corpus/word_corpus.json` is missing |
| `math_only` | `data/corpus/verses_raw.json` is missing |
| `verse_matrix` | the `sentence_transformers` package is not installed |
| `surah_model` | its word data is in a different format from the one it expects |

**Checks**

- [x] The tables rebuild identically: 1,082 hadith links and 46 science links
- [x] Every link, matched phrase and citation number was checked against the source texts
- [x] No synthetic or topic-guessed link is used
- [x] 17:85, 2:178, 2:183 and 2:255 behave as planned
- [x] `research/math`: 206 passed, 11 errors, the same as before
- [x] Originals are backed up with hashes in `_archive/connect_2026-12-25/`
- [x] CQRF and qmath: 837 passed, 3 skipped, 0 failed (11 of them are new)

# Open-source and MCP resources to close the audit gaps

**2026-12-12.** Found by web search against the gaps in
`docs/ASSET_AUDIT_2026-12-12.md`. Only the `tafsir-mcp` README was fetched and read
directly; everything else is from search results and is marked so. Licences are quoted
as the project states them and must be re-checked before any redistribution.

## Summary

| gap | best candidate | licence | closes? |
|---|---|---|---|
| independent verse text | Tanzil Uthmani 1.1 (tanzil.net) | CC BY 3.0, **verbatim only** | yes (compare, don't modify) |
| missing tafsīr-center DB | `tafsircenter/tafsir-mcp` (auto-downloads ~214 MB) | code MIT · **data CC BY 4.0** | probably — see §1 |
| 17 tajwīd verses | `cpfair/quran-tajweed` | open (per repo) | yes |
| 6 residual roots | Lane's Lexicon JSON (QuranBench) · `wizsk/arabic_lexicons` | CC-BY-3.0 · GPL-3.0 | yes |
| second morphology source | Quranic Arabic Corpus 0.4 · QuranMorph | GPL + **no-derivatives terms** | yes for cross-check |
| evaluation sets | IslamicMMLU · QuranicMMLU · QuranicBenchmarking | open (per papers) | yes |
| MCP integration | `quran/quran-mcp` · `tafsir-mcp` · search-engine MCPs | mixed | yes |

## 1. The missing tafsīr store

`tafsircenter/tafsir-mcp` is the official Tafsir Center MCP server. Its README (fetched
directly from the repo) states: *"On first run, the database (~214 MB) is downloaded
automatically from Hugging Face and cached at `~/.cache/tafsir-mcp/`"*, and the hosted
endpoint is `https://mcp.tafsir.net/mcp`. The data covers 6,236 ayahs, 5 classical
tafsīrs, iʿrāb/ṣarf/root/rasm for 77,432 words, 1,891 roots, qirāʾāt variants, asbāb
(201 ayahs), and is licensed **CC BY 4.0** with attribution to the Tafsir Center.

**Honest caveat:** the repo's old file was `quran_tafsircenter.db` and this is `quran.db`;
both come from the same centre, but I could not verify from here that the schemas or
contents are identical. Treat it as the most likely restoration path, to be checked by
running the repo's `fawasil`/`measured_state` against it, not as a confirmed match.

## 2. Independent text edition (for the character diff)

- **Tanzil Quran Text (Uthmani) 1.1** at tanzil.net: CC BY 3.0. Terms: verbatim copies
  only, credit Tanzil, link tanzil.net, keep the notice. A verbatim mirror is
  `iptvchecker/content-tanzil` (with `SOURCE.json` + `CHECKSUMS.sha256`).
- **KFGQPC** Uthmānī text is the other standard edition (`quran-data-kfgqpc`).

Use: normalize both editions to Σ₂₈ and diff letter-by-letter against the stored text.
Because Tanzil is verbatim-only, keep it as a reference file, never edit it.

## 3. Tajwīd gap (17 verses)

- `cpfair/quran-tajweed` (GitHub): JSON with exact character indices per rule
  (ghunnah, idghām, madd classes, qalqalah, …), built from ReciteQuran.com and the
  Dar al-Maʿrifah masaahif. The Quran-Lab dataset reports 60,057 annotations in it.
- `Quran-Lab/quran-tajweed-phonetics` (Hugging Face) and `Quran-Lab/quran-g2p`: a
  specification-first tajwīd phonemizer validated against two independently pinned
  mushaf editions (Tanzil, KFGQPC) for all 6,236 ayat.

Use: fill the 17 unannotated verses and cross-check the 6,219 existing ones.
Rule spans are position-indexed, so the alignment must be to the same text edition.

## 4. The 6 residual roots

- **Lane's Lexicon** as structured JSON: `quranbench.com/data` (CC-BY-3.0, includes
  `lexicon/lane.json` and a coverage report), or
  `aliozdenisik/quran-arabic-roots-lane-lexicon` (1,651 roots with definitions).
- `wizsk/arabic_lexicons` (GPL-3.0): 11 offline lexicons incl. Lane, Lisān al-ʿArab,
  Hans Wehr, Muḥīṭ.
- `GibreelAbdullah/HansWehrDictionary`: Hans Wehr as SQLite (FOSS).

Use: the six roots (جفا، دسو، دمو، قسطس، كفا، هات) should be looked up in Lane by their
classical headword after our layered normalization, not by the corpus spelling.

## 5. Second sources for morphology and iʿrāb

- **Quranic Arabic Corpus 0.4** (Kais Dukes, Leeds): word-by-word morphology, GPL with
  explicit *no-derivatives* terms (verbatim copies only, no changes). Usable as a
  read-only cross-check, not as a base to modify.
- **QuranMorph** (2025): 77,429 morphologically annotated tokens (paper on arXiv).

Use: per-word agreement rate against the repo's current morphology; disagreements are
the valuable output.

## 6. Evaluation sets (the completely absent phase)

- **IslamicMMLU** (HF + arXiv 2603.23750): 10,013 four-way MCQ across Quran (2,013),
  Ḥadīth (4,000), Fiqh (4,000), with a madhhab-bias task.
- **QuranicMMLU** (ACL ArabicNLP 2026): 980 human-reviewed items, open-ended and MCQ,
  showing MCQ overstates ability (84% vs 60%).
- **QuranicBenchmarking** survey (llm-lab-org): indexes AyaTEC, QRCD v1.1/1.2,
  Al-Bayan, AQQAC, QUQA, LCQA-Islamic (73,000+ QA pairs).

Use: a golden set per discipline, scored per discipline rather than as one accuracy
number, with the open-ended form preferred (it is the one that exposes failure).

## 7. MCP servers to compose with the repo's own

- `quran/quran-mcp` (official, quran.com-backed; hosted `https://mcp.quran.ai`)
- `tafsircenter/tafsir-mcp` (official Tafsir Center; hosted `https://mcp.tafsir.net/mcp`)
- `adelpro/quran-search-engine-mcp` (search + morphology over stdio/HTTP)
- `djalal/quran-mcp-server` (quran.com API v4 tools)
- `adelpro/quranpedia-mcp` (26 tools; tafsīr, translations, fatwas)
- `Azizham66/quran-search-MCP` (adapter over quran-search-engine)
- `Prince77-7/quranMCP` (Quran + Ḥadīth search, MIT package)

These can serve as *independent oracles* during evaluation: the same query answered by
two independent servers is a real cross-check. The repo already has its own server
(`quran_mcp_server.py`), so the value is in comparison, not replacement.

## 8. Licence cautions (governance gap)

- Tanzil: verbatim only, attribution required.
- Quranic Arabic Corpus: verbatim only, no derivatives.
- `saber13812002/data-quran`: CC BY-NC-ND 4.0 (non-commercial, no derivatives) — avoid
  for a shipped product.
- Tafsīr DB: CC BY 4.0, attribution required.
- GPL lexicons: copyleft if redistributed.

Record every source in the tree with its licence and version before importing data.

## 9. What no resource closes

- The scholarly question of whether any tafsīr is *correct*: no dataset answers it.
- The 26-dimensional kernel of S: no amount of extra data changes the fact that
  `S_letter` cannot carry meaning (`MODEL.md`, P4).
- The need for a human review board for religious content.

## 10. Wiring status (same day)

Done:

- **Tafsīr store:** installed `tafsir-mcp` in a scratch venv, triggered its pinned
  download of `quran.db` (223 MB, SHA-256 `10e61f61…cc27`) to `~/.cache/tafsir-mcp/`.
  Added `research/cqrf/core/store_paths.py` (reads `QURAN_TAFSIRCENTER_DB`) and pointed
  every reader at it: tawjīh, record_layers, tafsīr_direct, mutashābih, tafsīrcenter,
  uṣūl signals, waqf, fawāṣil, discipline_map, and the test gates. Verified: fawāṣil
  sūrah 2 (six schools, 11 disputes, Kūfī = 286) and `measured_state` (iʿrāb 6,236,
  tajwīd 6,236, asbāb 201, qirāʾāt 6,236, tafsīr 81,050, fawāṣil 241, naskh 183).
- **Independent text:** Tanzil Uthmani 1.1 stored verbatim at `research/data/tanzil/`;
  **0 letter-level differences on all 6,236 verses** after alignment.
- **MCP:** `.mcp.json` now also lists `tafsir` (`https://mcp.tafsir.net/mcp`) and
  `quranpedia` (`https://mcp.quranpedia.net/`) beside the existing `quran` and
  `ansari` servers.

Not done, with reasons:

- **Lane's Lexicon for the six residual roots:** both candidate download paths failed
  from this machine (`aliozdenisik/quran-arabic-roots-lane-lexicon` file not found;
  `wizsk/arabic_lexicons` db not fetched). The six roots remain open.
- **IslamicMMLU / QuranicMMLU:** not downloaded; they are evaluation sets to be wired
  into a harness, not data to merge into the corpus.
- **cpfair/quran-tajweed:** not needed for the 17-verse gap any more, since the restored
  store carries tajwīd for all 6,236; still the right independent cross-check.

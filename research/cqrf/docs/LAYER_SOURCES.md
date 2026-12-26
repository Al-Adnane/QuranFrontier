# LAYER_SOURCES — wiring plan for the 20 unmodeled layers (2026-12-26)

Meant to be executable in a fresh session. Everything here is read from
`qmath/output/COVERAGE.json` (57 layers × 6,236 verses) and the layer names from
`core/discipline_map.TAXONOMY`. Current totals: attested 64,282 (18.1%) · structural
46,997 (13.2%) · source-silent 5,957 (1.7%) · unmodeled 150,912 (42.5%) · not-representable
81,068 (22.8%) · base 6,236 (1.8%).

## 0. The 20 unmodeled layers — exact names first

The wiring list that was circulating mislabels them (it lists L1 as Tajwīd, L4 as Rasm,
L5 as Ḍabṭ, L6 as Fawāṣil, L8 as Naḥw, L11 as Maʿānī, L18 as Tafsīr — those subjects are
already in L9, L13, L14, L15, L20, L22–24, L30–31). The actual 20:

| Layer | Name | Layer | Name |
|---|---|---|---|
| L1 | Kayfiyyat al-Waḥy | L26 | Naẓm al-Durar / Ring Composition |
| L4 | Awāʾil wa Awākhir al-Nuzūl | L28 | Aqsām al-Qurʾān |
| L5 | Ḥaḍarī wa Safarī / Laylī wa Nahārī | L33 | Dafʿ Īhām al-Ikhtilāf |
| L6 | Tārīkh al-Jamʿ wa al-Tadwīn | L34 | Tafsīr Mawḍūʿī |
| L8 | Shawādhdh al-Qirāʾāt | L35 | Isrāʾīliyyāt Analysis |
| L11 | Imālah, Tashīl, Naql | L36 | Tafsīr ʿAqadī / Kalāmī |
| L18 | Muʿarrab / Dakhīl | L37 | Jadal wa Barāhīn |
| L38 | Tafsīr Ishārī | L42 | Muḥkam / Mutashābih |
| L39 | Tafsīr Adabī Ijtimāʿī | L43 | ʿĀmm / Khāṣṣ |
| L44 | Muṭlaq / Muqayyad | L45 | Manṭūq / Mafhūm |

(13 further layers are `not representable` **by design** — L12, L29, L46, L47, L49–L57 —
and are not a wiring target.)

## 1. Integration points (where a layer is wired)

| Where | Function | Effect |
|---|---|---|
| `core/record_layers.py` | `evidence(surah, ayah)` | per-discipline evidence → `reception.perDiscipline` → 47-discipline map |
| `core/record_layers.py` | `layers_block(surah, ayah)` | fields stored in each record's `layers` (e.g. `waqfTiers`, `divisions`) |
| `qmath/layers.py` | `_direct(rec)` | structural layer present-predicate from a record field |
| `core/discipline_map.py` | `TAXONOMY[i]["key"]` | links a discipline id to a layer cell (propositional layers only) |
| `core/fetch_verse.py` | `_DISC_SLUG`, `_fetch_static`, `_fetch_spa5k` | online/converted sources |
| `qmath/coverage.py` | `measure()` | the 57-layer grid (run after a rebuild) |

After wiring: `python3.14 -m research.cqrf.tools.build_corpus --all` →
`python3.14 -m research.cqrf.qmath.coverage` → run tests → update `CATALOG` (`cqrf catalog --update`).

## 2. What can be wired from data already on this machine

| Layer | Source held | Rule | Integration | First test |
|---|---|---|---|---|
| **L11 Imālah, Tashīl, Naql** | `quran_tafsircenter.db · qeraat_info.content` — terms occur per verse: إمالة 3,002 · تسهيل 3,154 · نقل 2,713 · إشمام 212 | reuse the group parser from `record_layers` riwāyāt (`@reader/…@`) on rows whose `content` mentions إمالة/تقليل/تسهيل/نقل; keep the reader names | `layers_block()` new field `qiraatFeatures`; `_direct`: present iff field non-empty (layer is STRUCTURAL) | extraction on 2:2 (إمالة), 1:5 (تسهيل), 2:4 (نقل); coverage delta; guardrails clean |
| **L28 Aqsām** | al-Rāzī *Mafātīḥ al-Ghayb* local app store (6,236) | candidates: verses with an oath particle (`وَالْ…`, `تَاللَّه`, `وَالْفَجْر` …) **and** a Rāzī comment on qasam; require a human-reviewed whitelist | `evidence()` rule for a new `aqsam` discipline; `TAXONOMY` key for L28 if accepted | precision check on a 20-verse sample; no claims without locator |
| **L36 Tafsīr ʿAqadī / Kalāmī** | al-Rāzī local (6,236); per-discipline `aqadi` already covered via `_APP_DISCIPLINE["alrazi"]` | taxonomy note: no kalām-specific extraction exists yet — build one marker pass (e.g. صفات الله، القدر، الإيمان والقدر، الرؤية) with locators; if accepted, set `key: "aqadi"` | `TAXONOMY` key + `evidence()` already present | paper review before setting the key; coverage jumps only if key set |
| **L37 Jadal wa Barāhīn** | al-Rāzī local; per-discipline `jadal` already covered via alrazi mirror | dialectical markers (فإن قيل / قلنا / المعارضة) → passage extraction; needs review | same as L36 (`key: "jadal"`) | same |
| **L18 Muʿarrab / Dakhīl** | weak local: `word_content_meaning` finds «معرب» in **2 verses only**; lexicon/headwords may hold more | curated loanword list (إستبرق، سندس، …) with work + locator; do not stretch the DB hit | `evidence()` rule; `TAXONOMY` key for L18 | list must be sourced; 2-verse DB hit alone is not a layer |
| **L35 Isrāʾīliyyāt** | classical corpus `qisas` (490 records); note: `provenance=="israeli"` count is 0 in the current `classical_corpus.json` | scan qisas records for isrāʾīlī attribution chains (كعب الأحبار، وهب بن منبه، ابن جريج…) and flag with locator; audit | `layers_block()` field or new discipline; likely PARTIAL | audit of flagged records before coverage |

## 3. Fetchable online first, then local (currently missing locally)

| Layer | Source | Rule | Integration | First test |
|---|---|---|---|---|
| **L38 Tafsīr Ishārī** | spa5k `en-tafsir-al-tustari` (in `_DISC_SLUG["ishari"]`; returned nothing at 2:60) | fetch & store locally (shape like `tafsir_app_json`), then evidence per verse | `evidence()` + `TAXONOMY` key stays | probe 5 verses with text + locator |
| **L39 Tafsīr Adabī Ijtimāʿī** | spa5k `tafsir-fe-zalul-quran-syed-qatab` | same | same | same |
| **L42 Muḥkam / Mutashābih** | spa5k `tafsir-ibn-al-qayyim`; no local text | fetch locally; note taxonomy comment: per-verse dalālah is a category error (Ansari) — key may stay declared-only | evidence only, key decision separate | fetch + 5-verse check |
| **L8 Shawādhdh al-Qirāʾāt** | not in the store; classical works (al-Muḥtasab, al-Budūr al-Zāhira…) via turath (book file pattern already used by `waqf_tiers.py`) | obtain one work, parse verse-cited readings, store with locators | new evidence id; taxonomy key | parse ≥1 surah cleanly with locators |

## 4. Policy decisions first — not data gaps

| Layer | Situation | Decision needed |
|---|---|---|
| **L43 ʿĀmm / Khāṣṣ** | taxonomy note calls per-verse attribution a category error (same objection as dalālah); per-discipline `amm_khass` **is** covered in the 47-map via al-Qurṭubī | either (a) wire the layer key to the same Qurtubī evidence, or (b) keep unmodeled and re-bucket to `not representable`. Both are defensible; pick one and record it |
| **L44 Muṭlaq / Muqayyad** | no discipline id at all; `ABSENT` with note "as above" | same decision; (b) likely |
| **L45 Manṭūq / Mafhūm** | per-discipline `mantuk_mafhum` covered via al-Qurṭubī; key None | same as L43 |

## 5. No source held — needs a classical text or curated corpus

| Layer | What is needed | Note |
|---|---|---|
| **L1 Kayfiyyat al-Waḥy** | ḥadīth corpus indexed to verses (LK Bukhari is local but not verse-keyed; sunnah.com needs `SUNNAH_API_KEY`) | taxonomy note: evidence is ḥadīth, not commentary |
| **L4 Awāʾil wa Awākhir al-Nuzūl** | `surah_content.surahNujoolInfo` (114 rows) mentions order for some sūras — candidate, sūra-level only; otherwise ḥadīth | expected sparse; do not overstate |
| **L5 Ḥaḍarī wa Safarī / Laylī wa Nahārī** | ʿulūm al-Qurʾān chapter (e.g. al-Itqān type) — not in store | obtain text + curated table |
| **L6 Tārīkh al-Jamʿ wa al-Tadwīn** | same classical sources; not per-verse in nature | history layer; likely sūra-level or global |
| **L26 Naẓm al-Durar / Ring Composition** | al-Biqāʿī's *Naẓm al-Durar* is **already** the source of L25 munāsabāt (6,236) — re-using it for L26 would double-count; ring-composition (Cuypers/Farrin) is a modern coded corpus not held | do not wire from L25's source |
| **L33 Dafʿ Īhām al-Ikhtilāf** | al-Rāzī/al-Qurṭubī local, but no reliable phrase rule; needs an extraction study | blocked on method |
| **L34 Tafsīr Mawḍūʿī** | thematic tafsīr corpus (not held; key `mawdui` is declared-only) | needs a thematic work |

## 6. Do not forget the partial layers

- Structural gaps: L10 Waqf 2,033 unmodeled · L13 Rasm 821 · L14 Ḍabṭ 20 · L9 Tajwīd 17.
- Attested gaps: L2 source-silent 5,957 is honest silence (no asbāb) · L21 Wujūh 6,185 ·
  L27 Amthāl 6,235 · L32 Tawjīh 4,842 · L41 Naskh 6,035 · L40 Aḥkām 4.
- L7 is BASE (Aḥruf/Qirāʾāt) and L12/L29/L46/L47/L49–L57 are NOT REPRESENTABLE by design.

## 7. Definition of done for a wired layer

1. A named source with locator in every evidence string (file/table/work + page or verse).
2. Unit test on fixed sample verses asserting the extraction (positive and negative case).
3. `assert_epistemologically_safe` clean; no forbidden key; no commentary generated.
4. `COVERAGE.json` re-run; the layer's status count changes and is reported in
   `research/cqrf/docs/MODEL_ASSESSMENT.md` (do not edit numbers without a re-measure).
5. `cqrf catalog --update` and `python3.14 -m pytest research/cqrf/tests/test_consolidation.py -q`.

## 8. Available MCP and API for these layers (snapshot 2026-12-26)

### 8.1 MCP servers configured in `.mcp.json`

| Server | Endpoint | Exposed in this session? | Tools documented in the repo |
|---|---|---|---|
| `ansari` | `https://mcp.ansari.chat/mcp` | **yes** — `mcp__ansari__answer_islamic_question` | Q&A / fact-check (not a bulk corpus API) |
| `quran` | `https://mcp.quran.ai/` | no (configured only) | `fetch_tafsir`, `fetch_word_morphology`, `fetch_word_paradigm`, `fetch_word_concordance`, `interactive_study` |
| `tafsir` | `https://mcp.tafsir.net/mcp` | no (configured only) | `fetch_tafsir`, `fetch_nuzool_reason`, `get_qeraat_variants`, `fetch_surah_info`, `get_surah_statistics`, `analyze_word`, `list_science_sources`, `list_tafsir_sources`, `find_root_occurrences`, `get_page_fawaed` |
| `quranpedia` | `https://mcp.quranpedia.net/` | no (configured only) | not documented in repo |
| `quranfrontier` | local stdio → `tools/entrypoints/quranfrontier_agent.py` | **broken** — `tools/` does not exist at the repo root, so this server cannot start |

Repo caveat (`docs/open_source_api_map.md`): the `mcp__quran__*` / `mcp__tafsir__*` tools
are interactive-session tools and **cannot be called from Python pipeline code**; for bulk
wiring use the HTTP/static APIs below and store the text locally.

### 8.2 APIs and datasets (code-usable)

| Source | Client in repo | Key / licence | Serves (of the 20) |
|---|---|---|---|
| `quran_tafsircenter.db` (local) | `core/store_paths.py` | local file | **L11** (qeraat_info), L4 (surahNujoolInfo), L18 (2 verse hits), L28/L36/L37 (tafsir texts) |
| spa5k/tafsir_api (jsDelivr CDN) | `core/spa5k_tafsir.py` | MIT, no key | L38 (`en-tafsir-al-tustari`), L39 (`tafsir-fe-zalul-quran-syed-qatab`), L42 (`tafsir-ibn-al-qayyim`), L28/L36/L37 (al-Rāzī), L34 (Fī Ẓilāl, Tafhīm), L26 (al-Biqāʿī — but L25 uses it), L33 (classical) |
| tafsir.app local store | `core/tafsir_app*` + `data/tafsir_app_json` | local | L36, L37, L28, L43/L45 (Qurṭubī), L35 (Ṭabarī) |
| sunnah.com API v1 | `core/sunnah.py` | `SUNNAH_API_KEY` (free) | L1, L4, L6, L35 (ḥadīth reports) |
| Kalimat API v2 | `core/kalimat.py` | key in `.env` (0600) | L1, L35 (ḥadīth search + grade) |
| turath.io books-v3 JSON | `core/turath.py` (pattern: `waqf_tiers.py`, `wujuh_tasreef.py`) | none, one request per book | L5, L6, L8, L18, L33, L34, L42, L28, L1 — needs a specific work id per layer |
| quran.com API v4 / Quran.foundation | `core/qurancom.py` | public; some endpoints need Foundation key | L4, L6 (chapter info, revelation order) |
| alquran.cloud v1 | `core/alqurancloud.py` | public | structural only — not needed for the 20 |
| Tanzil metadata (local) | `core/static_loaders.py` | permissive | L6 (structural part) |
| LK-Hadith-Corpus (local) | `core/lk_hadith.py` | repo licence | L1, L4, L35 (Bukharī text; not verse-keyed) |
| `classical_corpus.json` (local) | `core/classical_sources.py` | repo | L35 (qisas 490 records; `provenance=israeli` = 0) |
| meibassam/Quran-Data-JSON | not vendored | MIT | L38, L39, L34 (242 tafsīrs) |
| R3GENESI5/quran-bil-quran | not vendored | — | L26, L34 |
| quranlab/islamic-corpus-graph (HF) | not vendored | — | L26, L34 |
| corpus.quran.com (Quranic Arabic Corpus) | not vendored | research licence | L18 (etymology) |
| CAMeL Tools | not installed | MIT | Arabic NLP base — not a source by itself |

### 8.3 Per-layer availability

| Layer | MCP (configured) | API / dataset | Local now |
|---|---|---|---|
| L1 Kayfiyyat al-Waḥy | `tafsir` tools (no dedicated) | sunnah.com API, Kalimat; turath | LK Bukhari (not verse-keyed) |
| L4 Awāʾil / Awākhir | `tafsir.fetch_surah_info`, `tafsir.fetch_nuzool_reason` | quran.com chapters info; sunnah.com | `surah_content.surahNujoolInfo` (114 sūras), LK Bukhari |
| L5 Ḥaḍarī / Safarī | — | turath classical ʿulūm work (id TBD) | none |
| L6 Tārīkh al-Jamʿ | `tafsir.list_science_sources` | tanzil metadata; quran.com chapters; turath | tanzil (structural), no per-verse |
| L8 Shawādhdh | `tafsir.get_qeraat_variants` | turath (al-Muḥtasab class of works) | none |
| L11 Imāla / Tashīl / Naql | `tafsir.get_qeraat_variants` | — | **qeraat_info (verified: 3,002 / 3,154 / 2,713 verses)** |
| L18 Muʿarrab | `quran.fetch_word_morphology` | corpus.quran.com; spa5k al-Muyassar | `word_content_meaning` «معرب»: 2 verses only |
| L26 Naẓm / Ring | `quran.fetch_word_concordance` | R3GENESI5, quranlab graph; spa5k al-Biqāʿī (**already L25**) | — |
| L28 Aqsām | `tafsir.fetch_tafsir` | spa5k al-Rāzī; Ibn al-Qayyim al-Tibyān via turath | al-Rāzī local |
| L33 Dafʿ Īhām | `tafsir.fetch_tafsir` | spa5k (Rāzī, Qurṭubī) | al-Rāzī local |
| L34 Mawḍūʿī | `tafsir.fetch_tafsir` | spa5k (Fī Ẓilāl, Tafhīm), R3GENESI5, quranlab | none |
| L35 Isrāʾīliyyāt | `tafsir.fetch_tafsir` | sunnah.com, Kalimat, spa5k Ṭabarī | qisas 490 records (no israeli flag) |
| L36 ʿAqadī / Kalāmī | `tafsir.fetch_tafsir` | spa5k al-Rāzī | al-Rāzī local (6236) |
| L37 Jadal | `tafsir.fetch_tafsir` | spa5k al-Rāzī | al-Rāzī local |
| L38 Ishārī | `tafsir.fetch_tafsir` | spa5k `en-tafsir-al-tustari`; meibassam | none |
| L39 Adabī Ijtimāʿī | `tafsir.fetch_tafsir` | spa5k Zilal / Marāghī | none |
| L42 Muḥkam / Mutashābih | `tafsir.fetch_tafsir` | spa5k `tafsir-ibn-al-qayyim` | none |
| L43 ʿĀmm / Khāṣṣ | `tafsir.fetch_tafsir` | — | Qurṭubī local (policy decision first) |
| L44 Muṭlaq / Muqayyad | — | — | none (policy decision first) |
| L45 Manṭūq / Mafhūm | `tafsir.fetch_tafsir` | — | Qurṭubī local (policy decision first) |

The per-discipline resource table for all 47 disciplines (with licences, GitHub links and
stated Gaps) is `research/cqrf/docs/open_source_api_map.md`.

## 9. What "attested" requires (2026-12-26, `core/content_evidence.py`)

A commentary covering a verse is no longer enough.

| Layer / discipline | Attested when |
|---|---|
| L25 munāsabāt (al-Biqāʿī), L31 raʾy (al-Rāzī), L17 word meanings | the work has text at the verse |
| L30 maʾthūr | al-Ṭabarī's passage carries a report marker (ḥaddathanā, …) |
| L22, L23, L24 | al-Kashshāf or al-Bayḍāwī uses a term of that science (separate lists) |
| L40 aḥkām | al-Jaṣṣāṣ or Ibn al-ʿArabī has an entry; al-Qurṭubī's presence no longer counts |
| L48 qiṣaṣ | a quotation-confirmed narrative record. None exists yet: 490 raw entries, 14 verses, unconfirmed |
| ʿaqadī, jadal, ʿāmm/khāṣṣ, manṭūq/mafhūm, mujmal/mubayyan | the passage uses a term of that subject |

Limits: a term match shows the passage uses the word, not that the classification is right.
Many passages cover several verses; the evidence string says how many. A miss leaves the cell
unmodeled, never source-silent. Term precision was judged by machine on about 12 random hits
per list, not by a specialist.

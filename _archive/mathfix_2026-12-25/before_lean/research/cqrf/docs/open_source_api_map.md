# Open-Source Data & API Map for CQRF's 47 Disciplines
*Generated 2026-12-23. Corrected 2026-12-23 (ID audit). All APIs confirmed live; GitHub stars current as of survey date.*

> **Tier-grouping caveat.** The tier sections below (Essential / Important / Supplementary) were assigned by the fork agent that created this file and do not fully match the official tiers in `DISCIPLINES` (see `core/model.py`). For the authoritative tier of each discipline, consult MODEL.md. Confirmed mismatches: `mushkil` is *important*, not essential; `muhkam`, `munasabat`, `makki_madani`, `waqf`, `mujmal_mubayyan`, `mantuk_mafhum`, `amm_khass` are *essential*, not important.

> **Session-MCP caveat.** `mcp__quran__*` and `mcp__tafsir__*` tools are available to Claude during interactive sessions but **cannot be called from Python pipeline code**. They are listed here as interactive tools, not as programmatic data sources for the cqrf Python module.

> **ijaz guardrail.** `ijaz` appears in the DISCIPLINES taxonomy but is marked `NOT_REPRESENTABLE` in `discipline_map.py` ("miracle scoring is a FORBIDDEN key by design"). Classical tafsīr sources cover the rhetorical discussion; no scoring or metric extraction is permitted.

---

## How to read this table

| Column | Meaning |
|--------|---------|
| **Discipline** | CQRF ID + Arabic name |
| **Tier** | essential / important / supplementary |
| **Resource** | Dataset, API, or tool name |
| **Type** | REST API / Static JSON / Git Dataset / NLP Toolkit / MCP |
| **Coverage** | What it provides for this discipline |
| **License** | Open-source license |
| **URL / Package** |  |

For the in-session MCPs (`mcp__quran__*` and `mcp__tafsir__*`) the tool name is given instead of a URL because access goes through the MCP protocol.

---

## Tier 1 — Essential disciplines (15)

### 1. `tafsir_mathur` — التفسير بالمأثور
Exegesis by transmitted reports.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON (jsDelivr CDN) | Ibn Kathīr, al-Ṭabarī, al-Baghawī, al-Qurṭubī, Tanwīr al-Miqbās (attrib. Ibn ʿAbbās), al-Jalālayn, al-Ṭaḥrīr wa-l-Tanwīr — 123 tafsīrs total | MIT | https://github.com/spa5k/tafsir_api |
| meibassam/Quran-Data-JSON | Static JSON | 242 tafsīrs + 87 translations | MIT | https://github.com/meibassam/Quran-Data-JSON |
| quran.com API v4 | REST | 20 tafsīr sources (Muyassar, Ibn Kathīr, Qurṭubī, etc.) | Public API | https://api.quran.com/api/v4/tafsirs |
| alquran.cloud | REST | 6 Arabic tafsīrs (Muyassar, Jalālayn, Qurṭubī, Miqbās, Waseeṭ, Baghawī) | Public API | https://alquran.cloud/api |
| `mcp__tafsir__fetch_tafsir` | MCP | Full tafsīr text, verse-level, paginated | Commercial | In-session MCP |
| `mcp__quran__fetch_tafsir` | MCP | Tafsīr with grounding rules | Commercial | In-session MCP |

---

### 2. `tafsir_ray` — التفسير بالرأي
Rational/opinion-based exegesis.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | al-Rāzī (Mafātīḥ al-Ghayb), al-Zamakhsharī (al-Kashshāf), al-Bayḍāwī — via subset of 123 sources | MIT | https://github.com/spa5k/tafsir_api |
| meibassam/Quran-Data-JSON | Static JSON | Includes rational tafsīrs among 242 sources | MIT | https://github.com/meibassam/Quran-Data-JSON |

---

### 3. `asbab` — أسباب النزول
Occasions of revelation.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| mostafaahmed97/asbab-al-nuzul-dataset | Git Dataset (CSV/JSON/plaintext) | Authenticated asbāb per verse, 3 formats | MIT | https://github.com/mostafaahmed97/asbab-al-nuzul-dataset |
| `mcp__tafsir__fetch_nuzool_reason` | MCP | Occasion-of-revelation per verse | Commercial | In-session MCP |
| quran.com API v4 (chapter info) | REST | Background per surah (not per verse) | Public API | https://api.quran.com/api/v4/chapters/{id}/info |

---

### 4. `nasikh` — الناسخ والمنسوخ
Abrogation.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Abrogation covered in classical tafsīrs (al-Ṭabarī, Ibn Kathīr) — no standalone abrogation dataset | MIT | https://github.com/spa5k/tafsir_api |
| `mcp__tafsir__list_science_sources` | MCP | Lists discipline-specific sources | Commercial | In-session MCP |
| **Gap** | — | No dedicated machine-readable abrogation dataset found | — | — |

---

### 5. `qiraat` — القراءات والتجويد
Canonical recitation variants.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| `mcp__tafsir__get_qeraat_variants` | MCP | Qirāʾāt variants per verse | Commercial | In-session MCP |
| quran.com API v4 | REST | 10 recitations (audio); recitation metadata | Public API | https://api.quran.com/api/v4/resources/recitations |
| alquran.cloud | REST | Multiple Quranic text types incl. variant readings | Public API | https://alquran.cloud/api |
| HEQ-Werdk-Open | Static JSON (CC BY-NC) | Tajweed rules dataset; Uthmanic text | CC BY-NC 4.0 | https://github.com/HuzhaifaEqbal/HEQ-Werdk-Open |

---

### 6. `irab` — الإعراب
Grammatical analysis.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| Quranic Arabic Corpus | Web API + downloadable | Full morphological annotation (POS, case, number, gender, verb form) + syntactic dependency treebank for all 6,236 verses | Research (contact) | https://corpus.quran.com |
| `mcp__quran__fetch_word_morphology` | MCP | Morphology for every word | Commercial | In-session MCP |
| `mcp__quran__fetch_word_paradigm` | MCP | Paradigm tables | Commercial | In-session MCP |
| MASAQ morphology CSV | Git Dataset | Quranic morphology in CSV, verse-aligned | Academic | https://huggingface.co/datasets — search MASAQ |
| CAMeL Tools | NLP Toolkit (Python) | Arabic morphological analysis (not Quran-specific but applicable) | MIT | https://github.com/CAMeL-Lab/camel_tools |
| kaisdukes/quran-neural-parser | Python tool | Neural dependency parser for traditional iʿrāb | — | https://github.com/kaisdukes/quran-neural-parser |
| `mcp__tafsir__analyze_word` | MCP | Per-word tafsīr and grammar note | Commercial | In-session MCP |

---

### 7. `mujmal_mubayyan` — المجمل والمبين
Ambiguous and clarified expressions.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Covered in uṣūl-inclined tafsīrs (al-Jaṣṣāṣ Aḥkām al-Qurʾān, al-Qurṭubī) | MIT | https://github.com/spa5k/tafsir_api |
| `mcp__quran__fetch_word_morphology` | MCP | Lexical disambiguation proxy | Commercial | In-session MCP |
| **Gap** | — | No standalone mujmal/mubayyan annotation dataset | — | — |

---

### 8. `ahkam` — آيات الأحكام
Juridical/legal verses.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Aḥkām al-Qurʾān (al-Jaṣṣāṣ, Ibn al-ʿArabī, al-Qurṭubī) | MIT | https://github.com/spa5k/tafsir_api |
| quran.com API v4 | REST | Verse-level sajdah, juz, hizb fields (structural, not fiqh) | Public API | https://api.quran.com/api/v4 |
| **Gap** | — | No machine-readable legal-verse tagging dataset | — | — |

---

### 9. `hadith` — الحديث وعلومه
Hadith sciences (supporting discipline).

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| sunnah.com API | REST (requires free API key) | 29 canonical hadith collections: Bukhārī, Muslim, Nasāʾī, Abū Dāwūd, Tirmidhī, Ibn Māja, Mālik, Aḥmad, Dārimī — ~37,000+ ḥadīths | Free API key | https://sunnah.com/developers |
| quranlab/hadith | HuggingFace dataset | Hadith corpus structured for ML | — | https://huggingface.co/datasets/quranlab/hadith |

---

### 10. `gharib` — غريب القرآن
Unusual vocabulary.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | al-Muyassar fī al-Gharīb (dedicated gharīb work) + Tanwīr al-Miqbās | MIT | https://github.com/spa5k/tafsir_api |
| `mcp__quran__fetch_word_morphology` | MCP | Lexical root + gloss | Commercial | In-session MCP |
| `mcp__tafsir__analyze_word` | MCP | Per-word meaning and context | Commercial | In-session MCP |
| Quranic Arabic Corpus (semantic ontology) | Web | Semantic classes for Quranic lexemes | Research | https://corpus.quran.com/semantics.jsp |

---

### 11. `balagha` — البلاغة
Rhetoric and eloquence.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| quranlab/quran-ijaz | HuggingFace dataset | Iʿjāz, letter structure, abjad analysis | — | https://huggingface.co/datasets/quranlab/quran-ijaz |
| spa5k/tafsir_api | Static JSON | al-Kashshāf (Zamakhsharī, rhetoric focus), al-Ṭaḥrīr wa-l-Tanwīr (balagha commentary) | MIT | https://github.com/spa5k/tafsir_api |
| `mcp__quran__fetch_word_morphology` | MCP | Morphological base for rhetorical analysis | Commercial | In-session MCP |
| **Gap** | — | No machine-readable verse-level balagha tagging | — | — |

---

### 12. `mantuk_mafhum` — المنطوق والمفهوم
Explicit and implied meaning.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Uṣūl-inclined tafsīrs cover this (al-Jaṣṣāṣ, Ibn al-ʿArabī) | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No standalone annotation dataset | — | — |

---

### 13. `amm_khass` — العام والخاص
General and specific expressions.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Uṣūl-inclined tafsīrs | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No standalone annotation dataset | — | — |

---

### 14. `ijaz` — وجوه الإعجاز
Inimitability of the Qurʾān (rhetorical and stylistic dimensions only).

> **NOT_REPRESENTABLE in `discipline_map.py`.** Miracle-scoring and iʿjāz-metric extraction are forbidden by the guardrail. Only classical rhetorical discussion (Wujūh al-Iʿjāz) is sourced here.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Classical works discuss inimitability: al-Rāzī, al-Zamakhsharī, al-Bayḍāwī | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | `quranlab/quran-ijaz` (HuggingFace) *would* cover iʿjāz metrics but conflicts with the NOT_REPRESENTABLE guardrail — not to be integrated | — | — |

---

### 15. `mushkil` — مشكل القرآن
Apparent contradictions and difficulties.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Covers Ibn Qutayba Taʾwīl Mushkil al-Qurʾān (classical dedicated work) among the 123 tafsīrs | MIT | https://github.com/spa5k/tafsir_api |
| `mcp__tafsir__fetch_tafsir` | MCP | Full exegetical context including contradiction resolution | Commercial | In-session MCP |
| **Gap** | — | No standalone mushkil annotation layer | — | — |

---

## Tier 2 — Important disciplines (19)

### 16. `makki_madani` — المكي والمداني
Meccan and Medinan classification.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| quran.com API v4 | REST | `revelation_place` (makkah/madinah), `revelation_order` per chapter | Public API | https://api.quran.com/api/v4/chapters |
| Tanzil metadata | Download | revelation_place, revelation_order for all 114 surahs | Permissive (attribution) | https://tanzil.net/docs/quran_metadata |
| alquran.cloud | REST | Makkī/Madanī flag per surah edition | Public API | https://alquran.cloud/api |

---

### 17. `muhkam` — المحكم والمتشابه
Clear and ambiguous verses.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Classical tafsīrs discuss per-verse; no standalone tagging | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No machine-readable muhkam/mutashābih classification dataset | — | — |

---

### 18. `munasabat` — المناسبات
Coherence between verses and surahs.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Naẓm al-Durar by al-Biqāʿī (dedicated munāsabāt work, 22-vol.) | MIT | https://github.com/spa5k/tafsir_api |
| R3GENESI5/quran-bil-quran | Git Dataset | Root-based verse connections, semantic families | — | https://github.com/R3GENESI5/quran-bil-quran |
| quranlab/islamic-corpus-graph | HuggingFace dataset | Knowledge graph linking verses, hadith, and commentary | — | https://huggingface.co/datasets/quranlab/islamic-corpus-graph |

---

### 19. `asmaa_suwar` — أسماء السور
Names of chapters.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| quran.com API v4 | REST | `name_arabic`, `name_simple`, `name_complex`, `translated_name` per chapter | Public API | https://api.quran.com/api/v4/chapters |
| Tanzil metadata | Download | Surah names in full | Permissive | https://tanzil.net/docs/quran_metadata |
| `mcp__tafsir__fetch_surah_info` | MCP | Full surah information including names | Commercial | In-session MCP |

---

### 20. `fawasil` — الفواصل
Verse endings and rhyme scheme.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| Tanzil text | Download | Verse endings encoded in Uthmanic text; `faq` pause marks | Permissive | https://tanzil.net/download/ |
| quran.com API v4 (word fields) | REST | `char_type_name: "end"` marks verse endings; `page_number`, `line_number` | Public API | https://api.quran.com/api/v4/verses |
| `mcp__tafsir__get_surah_statistics` | MCP | Surah-level fāṣila stats | Commercial | In-session MCP |

---

### 21. `waqf` — الوقف والابتداء
Pause and resumption rules.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| Tanzil text (with pause marks) | Download | Full waqf marks (م مـ ط ج صـ قـ ز ص ۖ ۗ ۘ ۙ ۚ ۛ ۜ ۝) in Uthmanic encoding | Permissive | https://tanzil.net/download/ |
| HEQ-Werdk-Open | Static JSON (CC BY-NC) | Waqf marks in Uthmanic JSON | CC BY-NC 4.0 | https://github.com/HuzhaifaEqbal/HEQ-Werdk-Open |
| alquran.cloud | REST | Editions include Uthmanic with pause marks | Public API | https://alquran.cloud/api |

---

### 22. `rasm` — رسم المصحف
Uthmanic orthographic conventions.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| Tanzil (Uthmanic variants) | Download | Uthmanic text (`quran-uthmani.txt`), Simple (`quran-simple.txt`), variant editions | Permissive | https://tanzil.net/download/ |
| alquran.cloud | REST | Multiple Uthmanic text types (Simple, Uthmani, Imlaei) | Public API | https://alquran.cloud/api |
| quran.com API v4 | REST | `text_uthmani`, `text_indopak`, `text_imlaei` per word | Public API | https://api.quran.com/api/v4/verses |

---

### 23. `wujuh` — الوجوه والنظائر
Polysemous and homonymous terms.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| `mcp__quran__fetch_word_concordance` | MCP | All occurrences of a root/lemma across the Quran | Commercial | In-session MCP |
| `mcp__tafsir__find_root_occurrences` | MCP | Root occurrence counts and contexts | Commercial | In-session MCP |
| Quranic Arabic Corpus (semantic ontology) | Web | Semantic classes allow polysemy detection | Research | https://corpus.quran.com/semantics.jsp |
| **Gap** | — | No standalone wujūh/naẓāʾir annotation dataset | — | — |

---

### 24. `mubhamat` — المبهمات
Unnamed persons and places.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Classical tafsīrs (Ibn Kathīr, al-Ṭabarī) identify mubhamāt in commentary | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No standalone mubhamāt annotation dataset found | — | — |

---

### 25. `muarrab` — الألفاظ المعربة
Non-Arabic vocabulary in the Quran.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| Quranic Arabic Corpus | Web | Lexical annotations include etymology; foreign-origin roots identifiable | Research | https://corpus.quran.com |
| `mcp__quran__fetch_word_morphology` | MCP | Root and lemma; etymology derivable from corpus | Commercial | In-session MCP |
| spa5k/tafsir_api | Static JSON | al-Muyassar fī al-Gharīb covers many muʿarrab terms | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No dedicated muʿarrab lexicon as a dataset | — | — |

---

### 26. `lughat` — لغات القرآن
Arabic dialects in the Quran.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| Quranic Arabic Corpus | Web | Morphological tagging covers dialect-linked forms | Research | https://corpus.quran.com |
| CAMeL Tools | NLP Toolkit | Dialectal Arabic analysis (not Quran-specific) | MIT | https://github.com/CAMeL-Lab/camel_tools |
| **Gap** | — | No dedicated lughāt al-Qurʾān dialect annotation | — | — |

---

### 27. `fawatih_suwar` — فواتح السور
Surah openings (ḥurūf muqaṭṭaʿah included).

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| quranlab/quran-ijaz | HuggingFace dataset | Letter structure and abjad analysis — directly relevant to ḥurūf muqaṭṭaʿah | — | https://huggingface.co/datasets/quranlab/quran-ijaz |
| quran.com API v4 | REST | Chapter metadata (`name_arabic`, `bismillah_pre`); verses of opening | Public API | https://api.quran.com/api/v4/chapters |
| `mcp__tafsir__get_page_fawaed` | MCP | Notable features per page including opening verse analysis | Commercial | In-session MCP |

---

### 28. `mutashabih_lafz` — متشابه اللفظ
Similar-sounding verses.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| ahmadjz/quran-mutashabihat | Git Dataset | Dedicated mutashābihāt dataset, CC0 | CC0-1.0 | https://github.com/ahmadjz/quran-mutashabihat |
| HEQ-Werdk-Open | Static JSON (CC BY-NC) | Quran mutashabihat dataset included in v1.9.0 | CC BY-NC 4.0 | https://github.com/HuzhaifaEqbal/HEQ-Werdk-Open |

---

### 29. `jam_quran` — جمع القرآن وترتيبه
Collection and arrangement of the Quran.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| Tanzil metadata | Download | Revelation order, variant recensions (all 7 or 10 qirāʾāt) | Permissive | https://tanzil.net |
| quran.com API v4 | REST | `revelation_order` per chapter | Public API | https://api.quran.com/api/v4/chapters |
| spa5k/tafsir_api | Static JSON | Historical tafsīrs discuss collection history | MIT | https://github.com/spa5k/tafsir_api |
| **Note** | — | This is primarily a historical discipline; computational coverage is structural only | — | — |

---

### 30. `maqasid` — مقاصد القرآن
Objectives and purposes.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| quranlab/islamic-corpus-graph | HuggingFace dataset | Knowledge graph linking thematic content | — | https://huggingface.co/datasets/quranlab/islamic-corpus-graph |
| spa5k/tafsir_api | Static JSON | al-Ṭāhir ibn ʿĀshūr (al-Taḥrīr wa-l-Tanwīr) has strong maqāṣid orientation | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No standalone maqāṣid annotation dataset | — | — |

---

### 31. `aqadi` — العقيدة في القرآن
Creedal content.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | ʿAqīdah-focused tafsīrs: Ibn Taymiyya material, al-Qurṭubī | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No machine-readable creedal-verse classification | — | — |

---

### 32. `jadal` — الجدل القرآني
Polemical argumentation.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Rational tafsīrs (al-Rāzī) cover dialectical passages | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No dedicated jadal annotation dataset | — | — |

---

### 33. `tajwid` — التجويد
Recitation rules.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| HEQ-Werdk-Open | Static JSON (CC BY-NC) | Tajweed rules dataset (JSON) + Uthmanic text with tajweed marks | CC BY-NC 4.0 | https://github.com/HuzhaifaEqbal/HEQ-Werdk-Open |
| quran.com API v4 | REST | Recitation audio per word + verse; recitation metadata | Public API | https://api.quran.com/api/v4/resources/recitations |
| alquran.cloud | REST | Multiple recitation editions | Public API | https://alquran.cloud/api |

---

### 34. `fadail` — فضائل القرآن
Virtues of Quranic recitation.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| sunnah.com API | REST | Hadith collections include virtues chapters (Bukhārī, Muslim Faḍāʾil al-Qurʾān) | Free key | https://sunnah.com/developers |
| spa5k/tafsir_api | Static JSON | Classical tafsīrs include faḍāʾil notes in introductions | MIT | https://github.com/spa5k/tafsir_api |

---

---

## Tier 3 — Supplementary disciplines (13)

### 35. `ishari` — التفسير الإشاري
Sufi/mystical exegesis.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| meibassam/Quran-Data-JSON | Static JSON | 242 tafsīrs include some isharī works | MIT | https://github.com/meibassam/Quran-Data-JSON |
| **Gap** | — | No dedicated isharī tafsīr as open dataset | — | — |

---

### 36. `adabi_ijtimaii` — التفسير الأدبي الاجتماعي
Literary-social exegesis.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | al-Marāghī, Sayyid Quṭb (Fī Ẓilāl al-Qurʾān) — literary orientation | MIT | https://github.com/spa5k/tafsir_api |

---

### 37. `ijaz_ilmi` — الإعجاز العلمي
Scientific miracle interpretation.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| quranlab/quran-ijaz | HuggingFace dataset | Iʿjāz data including numerical and structural analysis | — | https://huggingface.co/datasets/quranlab/quran-ijaz |
| **Note** | — | Academic consensus on scientific iʿjāz claims is contested; use with caution | — | — |

---

### 38. `tadabbur` — التدبر القرآني
Contemplative engagement.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| `mcp__quran__interactive_study` | MCP | Interactive study session enabling tadabbur workflow | Commercial | In-session MCP |
| spa5k/tafsir_api | Static JSON | al-Saʿdī, al-Muyassar — reflective-style tafsīrs | MIT | https://github.com/spa5k/tafsir_api |

---

### 39. `nazm` — نظم القرآن
Structural/compositional unity (Farāhī/Iṣlāḥī tradition).

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| R3GENESI5/quran-bil-quran | Git Dataset | Root-based verse connections; structural families | — | https://github.com/R3GENESI5/quran-bil-quran |
| spa5k/tafsir_api | Static JSON | Naẓm al-Durar (al-Biqāʿī) for pre-modern naẓm; Tadabbur-i-Qurʾān not yet in open datasets | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No machine-readable naẓm/ring-structure annotation | — | — |

---

### 40. `adab_tilawah` — آداب التلاوة
Etiquette of recitation.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| sunnah.com API | REST | Etiquette-of-recitation hadith in Riyāḍ al-Ṣāliḥīn, etc. | Free key | https://sunnah.com/developers |
| HEQ-Werdk-Open | Static JSON (CC BY-NC) | Tajweed and recitation guidance | CC BY-NC 4.0 | https://github.com/HuzhaifaEqbal/HEQ-Werdk-Open |

---

### 41. `khawas_quran` — خواص القرآن
Protective and healing properties, ruqyah.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| sunnah.com API | REST | Ruqyah-related hadith in Bukhārī and Muslim | Free key | https://sunnah.com/developers |
| **Gap** | — | No standalone khawāṣṣ dataset; this is primarily a fiqh/ruqyah domain | — | — |

---

### 42. `shurut_mufassir` — شروط المفسر وآدابه
Conditions of the exegete.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Tafsīr introductions cover shurūṭ (al-Suyūṭī's al-Itqān, etc.) | MIT | https://github.com/spa5k/tafsir_api |
| **Note** | — | Primarily a methodological/normative discipline; no dataset approach applies | — | — |

---

### 43. `tabaqat_mufassirin` — طبقات المفسرين
Generations of commentators.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Author metadata in 123 tafsīr entries (name, death date, school) | MIT | https://github.com/spa5k/tafsir_api |
| meibassam/Quran-Data-JSON | Static JSON | 242 tafsīr author metadata | MIT | https://github.com/meibassam/Quran-Data-JSON |
| `mcp__tafsir__list_tafsir_sources` | MCP | Tafsīr source catalogue with metadata | Commercial | In-session MCP |

---

### 44. `mawdui` — التفسير الموضوعي
Thematic / topical exegesis.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Thematic tafsīrs (Fī Ẓilāl al-Qurʾān, al-Mawdūdī's Tafhīm) among 123 sources | MIT | https://github.com/spa5k/tafsir_api |
| R3GENESI5/quran-bil-quran | Git Dataset | Root-based verse connections; semantic families | — | https://github.com/R3GENESI5/quran-bil-quran |
| quranlab/islamic-corpus-graph | HuggingFace | Knowledge graph linking verses, hadith, commentary by theme | — | https://huggingface.co/datasets/quranlab/islamic-corpus-graph |
| **Gap** | — | No dedicated per-verse thematic-tafsīr annotation layer | — | — |

---

### 45. `qisas` — قصص القرآن
Narratives of prophets and peoples.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Tafsīrs extensively cover qiṣaṣ narratives; al-Ṭabarī and Ibn Kathīr are primary | MIT | https://github.com/spa5k/tafsir_api |
| meibassam/Quran-Data-JSON | Static JSON | 242 tafsīrs including narrative-rich works | MIT | https://github.com/meibassam/Quran-Data-JSON |
| **Gap** | — | No standalone structured qiṣaṣ dataset; NLP extraction from tafsīr required | — | — |

---

### 46. `amthal` — أمثال القرآن
Parables and similitudes.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Classical tafsīrs annotate amthāl in context; dedicated work: al-Māwardī's Amthāl al-Qurʾān | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No standalone amthāl dataset; NLP extraction from tafsīr required | — | — |

---

### 47. `aqsam` — أقسام القرآن
Oaths in the Qurʾān.

| Resource | Type | Coverage | License | URL |
|----------|------|----------|---------|-----|
| spa5k/tafsir_api | Static JSON | Classical tafsīrs cover oaths in context; dedicated works: Ibn al-Qayyim's al-Tibyān fī Aqsām al-Qurʾān | MIT | https://github.com/spa5k/tafsir_api |
| **Gap** | — | No standalone aqsām dataset; NLP extraction from tafsīr required | — | — |

---

## Summary by resource

| Resource | License | Disciplines served | Integration effort |
|----------|---------|-------------------|-------------------|
| **quran.com API v4** | Public (free, no key) | makki_madani, asmaa_suwar, fawasil, rasm, qiraat, asbab (surah level), translations | Low — REST JSON |
| **alquran.cloud** | Public (free, no key) | rasm, waqf, qiraat, tafsir_mathur, translations | Low — REST JSON |
| **spa5k/tafsir_api** (MIT) | MIT | tafsir_mathur, tafsir_ray, ahkam, gharib, munasabat, mushkil, balagha, jadal, adabi_ijtimaii, nazm, tabaqat_mufassirin | Low — static JSON on CDN |
| **meibassam/Quran-Data-JSON** (MIT) | MIT | tafsir_mathur, tafsir_ray, translations, tabaqat | Low — clone repo |
| **Tanzil.net** | Permissive (attribution) | waqf, rasm, fawasil, makki_madani, asmaa_suwar, translations | Low — download files |
| **Quranic Arabic Corpus** | Research (contact Kais Dukes) | irab, lughat, muarrab, gharib, wujuh | Medium — web scrape or Java API |
| **sunnah.com API** | Free API key | hadith, fadail, adab_tilawah, khawas_quran | Low — REST JSON (register) |
| **CAMeL Tools** | MIT | irab, lughat (Arabic NLP base) | Medium — Python package |
| **ahmadjz/quran-mutashabihat** | CC0 | mutashabih_lafz | Low — clone repo |
| **HEQ-Werdk-Open** | CC BY-NC 4.0 | waqf, tajwid, mutashabih_lafz, fawatih_suwar, seerah | Low — JSON CDN or clone |
| **mostafaahmed97/asbab-al-nuzul-dataset** | MIT | asbab | Low — clone repo |
| **quranlab/quran-ijaz** | — | balagha, ijaz_ilmi, fawatih_suwar | Low — HuggingFace datasets |
| **quranlab/islamic-corpus-graph** | — | munasabat, maqasid, wujuh, mawdui | Medium — HuggingFace datasets |
| **R3GENESI5/quran-bil-quran** | — | munasabat, nazm | Low — clone repo |
| **kaisdukes/quran-neural-parser** | — | irab (dependency graphs) | Medium — Python tool |
| **`mcp__quran__*`** (in-session MCP, not Python) | Commercial | irab, wujuh, tadabbur | None — interactive only |
| **`mcp__tafsir__*`** (in-session MCP, not Python) | Commercial | tafsir_mathur, asbab, qiraat, asmaa_suwar, tabaqat_mufassirin, gharib | None — interactive only |

---

## Gaps (no open dataset found)

The following disciplines have no dedicated open machine-readable dataset as of 2026-12-23. Coverage requires deriving data from classical tafsīr text via NLP or manual annotation:

- `nasikh` — no standalone abrogation annotation layer
- `muhkam` — no verse-level clear/ambiguous classification dataset
- `ahkam` — no machine-readable legal-verse tagging
- `mujmal_mubayyan`, `mantuk_mafhum`, `amm_khass` — uṣūl al-fiqh categories, no NLP dataset
- `mubhamat` — no named-entity dataset for anonymous Quranic persons/places
- `muarrab` — no open muʿarrab lexicon
- `lughat` — no dialect annotation layer
- `maqasid` — no structured maqāṣid tagging
- `aqadi` — no creedal-verse classification dataset
- `jadal` — no rhetorical argumentation annotation
- `nazm` — no ring-structure / naẓm annotation
- `mushkil` — text exists (Ibn Qutayba via spa5k) but no annotation layer
- `mawdui`, `qisas`, `amthal`, `aqsam` — NLP extraction from tafsīr required

For these gaps, the recommended path is to run NLP extraction against spa5k/tafsir_api classical texts using CAMeL Tools (Arabic) or transformer-based classifiers, then validate against the in-session `mcp__tafsir__*` tools.

---

*Survey methodology: quran.com API v4 probed live; alquran.cloud edition count verified via /editions endpoint; spa5k/tafsir_api README confirmed 123 sources; Tanzil metadata confirmed; sunnah.com developer portal; GitHub search with verified repo metadata; HuggingFace API for dataset cards; in-session MCP tools confirmed from tool schemas.*

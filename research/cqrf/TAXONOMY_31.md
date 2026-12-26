# The 31 layers, mapped into the model — 2026-12-23

Every layer from the traditional taxonomy supplied on 2026-12-23 now has a named row in
`research/cqrf/core/discipline_map.py::TAXONOMY` (57 sub-disciplines, 10 layers). Six were
missing and were added; five of the existing rows already covered the rest. Each row carries a
bucket measured from the corpus — `covered`, `partial`, `declared_only`, `absent`,
`not_representable` — never a claim.

*Note, 2026-12-24:* two rows below were wrong (waqf and fawāṣil were listed as absent). Counts
for all 57 rows, taken from the verse records only, are in `qmath/output/COVERAGE.md`. The code still
says `absent` for these two, because the al-Baqarah model counts those labels and cannot be rebuilt
without the Tafsir Center database.

| # | Layer (as supplied) | Taxonomy row(s) | Bucket |
|---|---|---|---|
| 1 | Tajwīd | Tajwīd | covered |
| 2 | Qirāʾāt & Aḥruf | Aḥruf Sabʿah wa Qirāʾāt | declared_only (measured from qirāʾāt store) |
| 3 | Waqf wa Ibtidāʾ | Waqf wa al-Ibtidāʾ | partial (al-Sarrāj's tiers 3,739 verses; printed marks 2,637; 2,833 with either pause statements or marks in the verse records; corrected 2026-12-24) |
| 4 | Rasm & Ḍabṭ | Rasm al-Muṣḥaf; Ḍabṭ wa al-Shakl | absent |
| 5 | Fawāṣil & Ruʾūs al-Āyāt | ʿIlm al-Fawāṣil | partial (verse endings for 6,236 verses; corrected 2026-12-24) |
| 6 | Ṣarf & Ishtiqāq | Ishtiqāq wa Ṣarf | covered |
| 7 | Naḥw & Iʿrāb | Naḥw wa Iʿrāb | covered |
| 8 | Gharīb al-Qurʾān | Mufradāt wa Gharīb al-Qurʾān | covered |
| 9 | Wujūh wa al-Naẓāʾir | Wujūh wa al-Naẓāʾir | partial |
| 10 | ʿIlm al-Maʿānī | ʿIlm al-Maʿānī | covered |
| 11 | ʿIlm al-Bayān | ʿIlm al-Bayān | covered |
| 12 | ʿIlm al-Badīʿ | ʿIlm al-Badīʿ | covered |
| 13 | Iʿjāz al-Qurʾān | Wujūh al-Iʿjāz | not_representable (miracle scoring is a forbidden key) |
| 14 | Makkī wa Madanī | Makkī wa Madanī | absent |
| 15 | Asbāb al-Nuzūl | Asbāb al-Nuzūl | covered |
| 16 | Nāsikh wa al-Mansūkh | Nāsikh wa al-Mansūkh | partial |
| 17 | Tafsīr bi-l-Maʾthūr | Tafsīr bi-l-Maʾthūr | covered |
| 18 | Qiṣaṣ & Isrāʾīliyyāt | Qaṣaṣ al-Qurʾān; Isrāʾīliyyāt Analysis | partial; absent |
| 19 | Āyāt al-Aḥkām | Āyāt al-Aḥkām | covered |
| 20 | ʿĀmm/Khāṣṣ, Muṭlaq/Muqayyad | ʿĀmm / Khāṣṣ; Muṭlaq / Muqayyad | absent; absent |
| 21 | Muḥkam wa al-Mutashābih | Muḥkam / Mutashābih | declared_only |
| 22 | Maqāṣid al-Sharīʿah | **Maqāṣid al-Sharīʿah** (new) | not_representable |
| 23 | Tafsīr ʿAqadī / Kalāmī | **Tafsīr ʿAqadī / Kalāmī** (new) | declared_only |
| 24 | Jadal wa Barāhīn | **Jadal wa Barāhīn** (new) | absent |
| 25 | ʿIlm al-Munāsabāt | ʿIlm al-Munāsabāt | covered |
| 26 | Naẓm al-Durar / Ring Composition | **Naẓm al-Durar / Ring Composition** (new) | declared_only |
| 27 | Tafsīr Mawḍūʿī | Tafsīr Mawḍūʿī | declared_only |
| 28 | Tadabbur & Tazkiyah | Tathābbul al-Qalb; Tazkiyat al-Nafs | not_representable |
| 29 | Tafsīr Ishārī | **Tafsīr Ishārī** (new) | absent |
| 30 | Tafsīr Adabī Ijtimāʿī | **Tafsīr Adabī Ijtimāʿī** (new) | absent |
| 31 | Iʿjāz ʿIlmī wa Kawnī | Al-Kawniyyāt wa al-Āfāq | not_representable |

## The comprehension models (a separate register)

The four classical models of *engagement*, not of sub-discipline, are carried in
`discipline_map.COMPREHENSION_MODELS` and returned by `reader_models()`:

- **Ibn ʿAbbās fourfold** — language; what no one is excused for not knowing; what scholars
  know; what only God knows.
- **Recitation to reflection** — tilāwah → tafsīr → tadabbur → fahm/istinbāṭ.
- **Ẓāhir / bāṭin** — the binding outer meaning and the allusive inner one, bounded by the outer.
- **Lafẓ / maʿnā / ishāra** — lexical, denotative, allusive.

Stages that are states of the reader (tadabbur, ishāra, the bāṭin) are recorded as
`not_representable`, not scored. This is the same rule as before: a framework that reads the
text cannot represent the reader, and claiming to would be the category error the bucket exists
to refuse.

## What changed in code

- `TAXONOMY`: 51 → **57** rows (the six bold names above).
- `COMPREHENSION_MODELS` + `reader_models()` added.
- Dependent artifacts rebuilt: `surah_002_1_286_cqrf.json` manifest discipline map (57),
  `BAQARAH_MATH_EXPLANATION.json` (57 sciences, 39 ABSTAIN, buildHash `5c6a571c…`).
- Tests updated: `test_discipline_map.py`, `test_quran_interlingua.py`,
  `test_baqarah_model.py`.

# Mathematical Framework of the Multi-Layer Corpus

Generated from the corpus annotation layers by `research/math/corpus`. Layers work from the morphological word list, the root inventory, the 20 verse clusters and the qiraat variants — complementary to the text-based `research/math/quran`. Every number is computed; nothing is hand-entered.

## 0. Scope

Descriptive only. These are measured properties of the corpus annotations, not claims about meaning. Layers are tiered `ENGINE`; semantic fields are `ABSENT`.

## 1. Corpus totals (computed)

- Words: **77,429**
- Letters (28-letter alphabet): **325,386**
- Rooted tokens: **49,967**
- Frameworks: **114** surahs

## 2. Invariants

**114/114** frameworks pass every structural invariant (measure decomposition, entropy bounds, Gershgorin bound on the root-graph spectral radius).

## 3. Aggregate statistics

- Root Zipf exponent γ: fitted for 113 surahs, mean **0.584** (range 0.104 … 1.589)
- Root co-occurrence graph spectral radius ρ: range 1.00 … 312.09; 169,881 root edges in total
- Semantic fields: no valid source; layer left empty
- Qiraat: **247** verses carry a documented variant (Hafs baseline)

## 4. Per-surah frameworks

| surah | name | words | roots | hapax | γ | ρ (roots) | cluster | variants |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | Al-Fatihah | 29 | 18 | 15 | 0.40 | 4.14 | 5 | 1 |
| 2 | Al-Baqarah | 6116 | 585 | 187 | 1.07 | 312.09 | 2 | 11 |
| 3 | Ali 'Imran | 3481 | 439 | 171 | 1.01 | 195.30 | 3 | 4 |
| 4 | An-Nisa | 3747 | 462 | 174 | 1.00 | 225.58 | 3 | 4 |
| 5 | Al-Ma'idah | 2804 | 422 | 168 | 0.93 | 169.12 | 3 | 3 |
| 6 | Al-An'am | 3050 | 421 | 162 | 0.96 | 180.13 | 14 | 4 |
| 7 | Al-A'raf | 3320 | 477 | 195 | 0.96 | 175.63 | 18 | 4 |
| 8 | Al-Anfal | 1233 | 266 | 130 | 0.80 | 70.40 | 3 | 2 |
| 9 | At-Tawbah | 2498 | 366 | 137 | 0.93 | 158.66 | 9 | 2 |
| 10 | Yunus | 1833 | 290 | 117 | 0.90 | 98.80 | 3 | 2 |
| 11 | Hud | 1917 | 348 | 156 | 0.84 | 92.31 | 2 | 2 |
| 12 | Yusuf | 1777 | 336 | 146 | 0.84 | 99.53 | 6 | 4 |
| 13 | Ar-Ra'd | 853 | 244 | 138 | 0.70 | 59.35 | 2 | 2 |
| 14 | Ibrahim | 830 | 225 | 121 | 0.73 | 63.10 | 4 | 2 |
| 15 | Al-Hijr | 655 | 201 | 121 | 0.64 | 20.96 | 8 | 2 |
| 16 | An-Nahl | 1844 | 358 | 176 | 0.86 | 81.73 | 9 | 2 |
| 17 | Al-Isra | 1556 | 342 | 160 | 0.81 | 63.66 | 2 | 3 |
| 18 | Al-Kahf | 1579 | 369 | 185 | 0.79 | 73.29 | 2 | 3 |
| 19 | Maryam | 961 | 239 | 122 | 0.78 | 44.45 | 6 | 2 |
| 20 | Taha | 1335 | 324 | 176 | 0.74 | 48.40 | 17 | 3 |
| 21 | Al-Anbya | 1169 | 284 | 173 | 0.77 | 42.10 | 13 | 2 |
| 22 | Al-Hajj | 1274 | 328 | 174 | 0.72 | 69.28 | 4 | 2 |
| 23 | Al-Mu'minun | 1050 | 271 | 157 | 0.71 | 35.71 | 13 | 2 |
| 24 | An-Nur | 1316 | 287 | 129 | 0.77 | 78.88 | 2 | 3 |
| 25 | Al-Furqan | 893 | 250 | 136 | 0.73 | 40.10 | 1 | 2 |
| 26 | Ash-Shu'ara | 1318 | 265 | 151 | 0.86 | 43.58 | 17 | 2 |
| 27 | An-Naml | 1151 | 265 | 137 | 0.79 | 56.26 | 2 | 2 |
| 28 | Al-Qasas | 1430 | 296 | 143 | 0.80 | 70.60 | 16 | 3 |
| 29 | Al-'Ankabut | 976 | 223 | 117 | 0.80 | 59.37 | 4 | 3 |
| 30 | Ar-Rum | 817 | 195 | 99 | 0.78 | 44.36 | 4 | 2 |
| 31 | Luqman | 546 | 184 | 118 | 0.60 | 35.43 | 4 | 2 |
| 32 | As-Sajdah | 372 | 131 | 81 | 0.58 | 21.66 | 10 | 2 |
| 33 | Al-Ahzab | 1287 | 282 | 125 | 0.79 | 94.06 | 3 | 3 |
| 34 | Saba | 883 | 221 | 127 | 0.75 | 53.99 | 2 | 2 |
| 35 | Fatir | 775 | 230 | 134 | 0.67 | 46.37 | 4 | 2 |
| 36 | Ya-Sin | 725 | 211 | 124 | 0.65 | 22.67 | 12 | 5 |
| 37 | As-Saffat | 860 | 240 | 143 | 0.70 | 19.59 | 8 | 3 |
| 38 | Sad | 733 | 235 | 138 | 0.62 | 26.68 | 5 | 3 |
| 39 | Az-Zumar | 1172 | 246 | 109 | 0.81 | 74.75 | 1 | 4 |
| 40 | Ghafir | 1219 | 257 | 123 | 0.82 | 65.65 | 4 | 3 |
| 41 | Fussilat | 794 | 203 | 99 | 0.70 | 44.71 | 2 | 2 |
| 42 | Ash-Shuraa | 860 | 206 | 95 | 0.70 | 46.37 | 2 | 2 |
| 43 | Az-Zukhruf | 830 | 225 | 129 | 0.70 | 28.92 | 8 | 3 |
| 44 | Ad-Dukhan | 346 | 122 | 76 | 0.59 | 11.52 | 5 | 3 |
| 45 | Al-Jathiyah | 488 | 132 | 68 | 0.73 | 35.01 | 4 | 2 |
| 46 | Al-Ahqaf | 643 | 177 | 102 | 0.71 | 46.53 | 14 | 3 |
| 47 | Muhammad | 539 | 164 | 98 | 0.67 | 39.35 | 9 | 2 |
| 48 | Al-Fath | 560 | 176 | 97 | 0.69 | 57.58 | 1 | 2 |
| 49 | Al-Hujurat | 347 | 112 | 68 | 0.66 | 36.19 | 3 | 1 |
| 50 | Qaf | 373 | 147 | 100 | 0.54 | 13.04 | 13 | 3 |
| 51 | Adh-Dhariyat | 360 | 141 | 100 | 0.52 | 11.45 | 5 | 2 |
| 52 | At-Tur | 312 | 133 | 95 | 0.47 | 10.35 | 5 | 2 |
| 53 | An-Najm | 360 | 120 | 73 | 0.56 | 17.64 | 5 | 3 |
| 54 | Al-Qamar | 342 | 140 | 94 | 0.59 | 15.63 | 13 | 3 |
| 55 | Ar-Rahman | 351 | 105 | 74 | 0.72 | 62.10 | 15 | 3 |
| 56 | Al-Waqi'ah | 379 | 141 | 90 | 0.58 | 7.90 | 5 | 4 |
| 57 | Al-Hadid | 574 | 175 | 101 | 0.69 | 49.89 | 4 | 4 |
| 58 | Al-Mujadila | 472 | 143 | 87 | 0.64 | 44.69 | 3 | 2 |
| 59 | Al-Hashr | 445 | 157 | 103 | 0.56 | 32.25 | 9 | 2 |
| 60 | Al-Mumtahanah | 348 | 107 | 69 | 0.66 | 41.98 | 3 | 2 |
| 61 | As-Saf | 221 | 81 | 55 | 0.60 | 20.95 | 4 | 2 |
| 62 | Al-Jumu'ah | 175 | 76 | 56 | 0.49 | 18.72 | 3 | 1 |
| 63 | Al-Munafiqun | 180 | 73 | 56 | 0.53 | 22.33 | 9 | 2 |
| 64 | At-Taghabun | 241 | 96 | 61 | 0.56 | 24.07 | 4 | 2 |
| 65 | At-Talaq | 287 | 97 | 51 | 0.62 | 35.78 | 4 | 2 |
| 66 | At-Tahrim | 249 | 96 | 61 | 0.58 | 34.91 | 3 | 2 |
| 67 | Al-Mulk | 333 | 127 | 91 | 0.53 | 17.94 | 17 | 2 |
| 68 | Al-Qalam | 300 | 123 | 88 | 0.49 | 11.02 | 5 | 2 |
| 69 | Al-Haqqah | 258 | 113 | 76 | 0.44 | 11.20 | 5 | 2 |
| 70 | Al-Ma'arij | 217 | 105 | 80 | 0.39 | 10.24 | 5 | 2 |
| 71 | Nuh | 226 | 87 | 55 | 0.57 | 13.85 | 17 | 2 |
| 72 | Al-Jinn | 285 | 100 | 64 | 0.58 | 14.48 | 2 | 2 |
| 73 | Al-Muzzammil | 199 | 91 | 63 | 0.50 | 37.35 | 5 | 2 |
| 74 | Al-Muddaththir | 255 | 109 | 78 | 0.46 | 26.65 | 5 | 2 |
| 75 | Al-Qiyamah | 164 | 73 | 51 | 0.44 | 5.48 | 5 | 2 |
| 76 | Al-Insan | 243 | 112 | 77 | 0.49 | 11.53 | 6 | 2 |
| 77 | Al-Mursalat | 181 | 79 | 60 | 0.45 | 5.26 | 5 | 2 |
| 78 | An-Naba | 173 | 100 | 81 | 0.37 | 12.64 | 5 | 2 |
| 79 | An-Nazi'at | 179 | 93 | 72 | 0.36 | 5.98 | 5 | 2 |
| 80 | 'Abasa | 133 | 70 | 56 | 0.33 | 3.65 | 5 | 2 |
| 81 | At-Takwir | 104 | 58 | 53 | 0.23 | 3.45 | 5 | 2 |
| 82 | Al-Infitar | 80 | 37 | 29 | 0.42 | 6.18 | 5 | 2 |
| 83 | Al-Mutaffifin | 169 | 68 | 45 | 0.44 | 5.61 | 8 | 2 |
| 84 | Al-Inshiqaq | 107 | 52 | 37 | 0.35 | 5.00 | 5 | 2 |
| 85 | Al-Buruj | 109 | 53 | 46 | 0.34 | 8.30 | 5 | 2 |
| 86 | At-Tariq | 61 | 33 | 27 | 0.34 | 3.00 | 5 | 2 |
| 87 | Al-A'la | 72 | 41 | 35 | 0.29 | 4.42 | 5 | 2 |
| 88 | Al-Ghashiyah | 92 | 50 | 42 | 0.29 | 3.83 | 5 | 2 |
| 89 | Al-Fajr | 137 | 64 | 46 | 0.44 | 8.06 | 5 | 2 |
| 90 | Al-Balad | 82 | 45 | 38 | 0.23 | 4.00 | 5 | 2 |
| 91 | Ash-Shams | 54 | 36 | 33 | 0.16 | 5.07 | 5 | 1 |
| 92 | Al-Layl | 71 | 41 | 35 | 0.27 | 3.00 | 5 | 1 |
| 93 | Ad-Duhaa | 40 | 23 | 20 | 0.33 | 3.04 | 1 | 1 |
| 94 | Ash-Sharh | 27 | 14 | 12 | 0.26 | 2.00 | 5 | 1 |
| 95 | At-Tin | 34 | 22 | 19 | 0.24 | 5.03 | 5 | 1 |
| 96 | Al-'Alaq | 72 | 32 | 22 | 0.52 | 4.09 | 5 | 1 |
| 97 | Al-Qadr | 30 | 16 | 13 | 0.43 | 6.23 | 11 | 1 |
| 98 | Al-Bayyinah | 94 | 42 | 29 | 0.43 | 12.22 | 5 | 1 |
| 99 | Az-Zalzalah | 36 | 18 | 12 | 0.51 | 8.14 | 10 | 1 |
| 100 | Al-'Adiyat | 40 | 23 | 22 | 0.10 | 2.17 | 5 | 1 |
| 101 | Al-Qari'ah | 36 | 19 | 15 | 0.37 | 4.32 | 5 | 1 |
| 102 | At-Takathur | 28 | 11 | 8 | 0.57 | 2.30 | 17 | 1 |
| 103 | Al-'Asr | 14 | 9 | 8 | 0.24 | 5.00 | 0 | 1 |
| 104 | Al-Humazah | 33 | 19 | 17 | 0.20 | 2.56 | 5 | 1 |
| 105 | Al-Fil | 23 | 17 | 16 | 0.13 | 5.00 | 8 | 1 |
| 106 | Quraysh | 17 | 11 | 10 | 0.20 | 3.00 | 5 | 1 |
| 107 | Al-Ma'un | 25 | 12 | 10 | 0.29 | 2.00 | 5 | 1 |
| 108 | Al-Kawthar | 10 | 7 | 7 | — | 2.00 | 17 | 1 |
| 109 | Al-Kafirun | 26 | 4 | 2 | 1.59 | 1.00 | 1 | 1 |
| 110 | An-Nasr | 19 | 15 | 14 | 0.15 | 5.18 | 2 | 1 |
| 111 | Al-Masad | 23 | 15 | 13 | 0.25 | 3.26 | 6 | 1 |
| 112 | Al-Ikhlas | 15 | 7 | 4 | 0.46 | 2.63 | 19 | 1 |
| 113 | Al-Falaq | 23 | 11 | 9 | 0.51 | 3.00 | 5 | 1 |
| 114 | An-Nas | 20 | 11 | 9 | 0.57 | 3.61 | 5 | 1 |

## 5. Caveats

- **Roots.** The `root` field comes from the quran.ai word morphology; particles and some function words carry no root and are counted as `rootless_token_count`, not as roots.
- **Semantic fields.** The tags in `word_corpus.json` are accidental substring matches, so the layer is empty rather than wrong. Verb forms and the definite-article rate are absent for the same reason.
- **Clusters.** Cluster ids come from `verse_clusters.json` (20 clusters over the 6,236 verses). A cluster id of `-1` (unassigned) is excluded from the distribution.
- **Qiraat.** Only the Hafs-baseline *differences* are stored in the corpus, so the count is a lower bound on transmission variation.

## 6. What This Does NOT Establish

Root counts and cluster distributions describe the *annotation files*, not the Quran. A high root-graph spectral radius means the corpus's own root annotations co-occur densely in that surah; it is not a theological or semantic claim.


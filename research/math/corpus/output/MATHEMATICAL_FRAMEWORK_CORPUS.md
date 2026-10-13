# Mathematical Framework of the Multi-Layer Corpus

Generated from the corpus annotation layers by `research/math/corpus`. Layers work from the morphological word list, the root inventory, the semantic-field tags, the 20 verse clusters and the qiraat variants — complementary to the text-based `research/math/quran`. Every number is computed; nothing is hand-entered.

## 0. Scope

Descriptive only. These are measured properties of the corpus annotations, not claims about meaning. All layers are tiered `ENGINE`.

## 1. Corpus totals (computed)

- Words: **77,647**
- Letters (28-letter alphabet): **325,386**
- Rooted tokens: **66,520**
- Frameworks: **114** surahs

## 2. Invariants

**114/114** frameworks pass every structural invariant (measure decomposition, entropy bounds, Gershgorin bound on the root-graph spectral radius).

## 3. Aggregate statistics

- Root Zipf exponent γ: fitted for 112 surahs, mean **0.516** (range 0.078 … 0.963)
- Root co-occurrence graph spectral radius ρ: range 2.00 … 401.84; 361,166 root edges in total
- Semantic fields: **20** distinct across the corpus; most frequent: الإيمان (6,493), الأسرة (3,464), القصص (3,299), الحج (3,038), التوحيد (2,465)
- Qiraat: **247** verses carry a documented variant (Hafs baseline)

## 4. Per-surah frameworks

| surah | name | words | roots | hapax | γ | ρ (roots) | fields | cluster | variants |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | Al-Fatihah | 29 | 23 | 20 | 0.33 | 7.04 | 3 | 5 | 1 |
| 2 | Al-Baqarah | 6136 | 1196 | 581 | 0.96 | 401.84 | 20 | 2 | 11 |
| 3 | Ali 'Imran | 3491 | 848 | 458 | 0.87 | 222.61 | 20 | 3 | 4 |
| 4 | An-Nisa | 3758 | 890 | 443 | 0.89 | 287.01 | 20 | 3 | 4 |
| 5 | Al-Ma'idah | 2812 | 742 | 409 | 0.86 | 234.02 | 20 | 3 | 3 |
| 6 | Al-An'am | 3059 | 801 | 419 | 0.85 | 181.57 | 20 | 14 | 4 |
| 7 | Al-A'raf | 3330 | 934 | 526 | 0.83 | 160.19 | 20 | 18 | 4 |
| 8 | Al-Anfal | 1237 | 437 | 273 | 0.73 | 96.92 | 20 | 3 | 2 |
| 9 | At-Tawbah | 2506 | 679 | 388 | 0.84 | 194.25 | 20 | 9 | 2 |
| 10 | Yunus | 1838 | 567 | 322 | 0.77 | 107.36 | 20 | 3 | 2 |
| 11 | Hud | 1923 | 643 | 378 | 0.76 | 101.04 | 20 | 2 | 2 |
| 12 | Yusuf | 1782 | 610 | 358 | 0.74 | 106.75 | 20 | 6 | 4 |
| 13 | Ar-Ra'd | 858 | 359 | 248 | 0.65 | 74.54 | 20 | 2 | 2 |
| 14 | Ibrahim | 832 | 368 | 243 | 0.61 | 66.94 | 20 | 4 | 2 |
| 15 | Al-Hijr | 656 | 310 | 223 | 0.60 | 23.91 | 19 | 8 | 2 |
| 16 | An-Nahl | 1850 | 583 | 337 | 0.77 | 98.38 | 20 | 9 | 2 |
| 17 | Al-Isra | 1561 | 592 | 350 | 0.69 | 71.78 | 20 | 2 | 3 |
| 18 | Al-Kahf | 1584 | 633 | 400 | 0.68 | 68.58 | 20 | 2 | 3 |
| 19 | Maryam | 964 | 429 | 271 | 0.61 | 35.56 | 20 | 6 | 2 |
| 20 | Taha | 1338 | 572 | 371 | 0.63 | 49.93 | 20 | 17 | 3 |
| 21 | Al-Anbya | 1172 | 447 | 274 | 0.69 | 39.22 | 20 | 13 | 2 |
| 22 | Al-Hajj | 1279 | 471 | 301 | 0.69 | 94.57 | 20 | 4 | 2 |
| 23 | Al-Mu'minun | 1052 | 448 | 292 | 0.62 | 39.60 | 20 | 13 | 2 |
| 24 | An-Nur | 1319 | 450 | 261 | 0.73 | 108.48 | 20 | 2 | 3 |
| 25 | Al-Furqan | 896 | 411 | 268 | 0.62 | 45.93 | 20 | 1 | 2 |
| 26 | Ash-Shu'ara | 1321 | 470 | 303 | 0.73 | 50.90 | 20 | 17 | 2 |
| 27 | An-Naml | 1155 | 459 | 291 | 0.67 | 51.63 | 20 | 2 | 2 |
| 28 | Al-Qasas | 1434 | 534 | 330 | 0.69 | 75.92 | 20 | 16 | 3 |
| 29 | Al-'Ankabut | 978 | 382 | 245 | 0.69 | 61.11 | 20 | 4 | 3 |
| 30 | Ar-Rum | 819 | 308 | 185 | 0.69 | 56.55 | 20 | 4 | 2 |
| 31 | Luqman | 547 | 258 | 192 | 0.55 | 45.33 | 20 | 4 | 2 |
| 32 | As-Sajdah | 374 | 212 | 162 | 0.46 | 25.96 | 19 | 10 | 2 |
| 33 | Al-Ahzab | 1291 | 473 | 288 | 0.70 | 112.44 | 20 | 3 | 3 |
| 34 | Saba | 886 | 361 | 233 | 0.65 | 59.19 | 20 | 2 | 2 |
| 35 | Fatir | 777 | 334 | 226 | 0.64 | 64.16 | 18 | 4 | 2 |
| 36 | Ya-Sin | 727 | 335 | 213 | 0.59 | 29.91 | 20 | 12 | 5 |
| 37 | As-Saffat | 864 | 380 | 255 | 0.63 | 27.56 | 20 | 8 | 3 |
| 38 | Sad | 736 | 334 | 229 | 0.61 | 36.13 | 20 | 5 | 3 |
| 39 | Az-Zumar | 1175 | 425 | 261 | 0.69 | 76.28 | 20 | 1 | 4 |
| 40 | Ghafir | 1222 | 438 | 262 | 0.71 | 76.14 | 20 | 4 | 3 |
| 41 | Fussilat | 798 | 354 | 222 | 0.61 | 50.59 | 19 | 2 | 2 |
| 42 | Ash-Shuraa | 863 | 317 | 197 | 0.72 | 69.58 | 20 | 2 | 2 |
| 43 | Az-Zukhruf | 832 | 381 | 255 | 0.61 | 33.12 | 20 | 8 | 3 |
| 44 | Ad-Dukhan | 347 | 183 | 127 | 0.50 | 13.61 | 20 | 5 | 3 |
| 45 | Al-Jathiyah | 489 | 233 | 164 | 0.58 | 33.57 | 20 | 4 | 2 |
| 46 | Al-Ahqaf | 644 | 296 | 202 | 0.60 | 56.11 | 20 | 14 | 3 |
| 47 | Muhammad | 541 | 259 | 184 | 0.59 | 59.48 | 20 | 9 | 2 |
| 48 | Al-Fath | 561 | 267 | 182 | 0.57 | 62.21 | 20 | 1 | 2 |
| 49 | Al-Hujurat | 348 | 169 | 124 | 0.56 | 42.05 | 19 | 3 | 1 |
| 50 | Qaf | 374 | 215 | 162 | 0.46 | 17.25 | 19 | 13 | 3 |
| 51 | Adh-Dhariyat | 361 | 201 | 143 | 0.49 | 14.48 | 20 | 5 | 2 |
| 52 | At-Tur | 313 | 190 | 153 | 0.40 | 14.18 | 19 | 5 | 2 |
| 53 | An-Najm | 362 | 190 | 145 | 0.49 | 24.92 | 20 | 5 | 3 |
| 54 | Al-Qamar | 343 | 189 | 145 | 0.53 | 22.99 | 18 | 13 | 3 |
| 55 | Ar-Rahman | 351 | 131 | 96 | 0.72 | 93.03 | 16 | 15 | 3 |
| 56 | Al-Waqi'ah | 380 | 210 | 160 | 0.48 | 11.40 | 17 | 5 | 4 |
| 57 | Al-Hadid | 575 | 261 | 183 | 0.63 | 62.56 | 19 | 4 | 4 |
| 58 | Al-Mujadila | 473 | 207 | 133 | 0.61 | 58.28 | 20 | 3 | 2 |
| 59 | Al-Hashr | 446 | 208 | 145 | 0.58 | 46.39 | 19 | 9 | 2 |
| 60 | Al-Mumtahanah | 349 | 180 | 128 | 0.53 | 56.44 | 19 | 3 | 2 |
| 61 | As-Saf | 221 | 123 | 84 | 0.49 | 36.18 | 19 | 4 | 2 |
| 62 | Al-Jumu'ah | 175 | 104 | 84 | 0.45 | 24.39 | 19 | 3 | 1 |
| 63 | Al-Munafiqun | 181 | 110 | 88 | 0.42 | 24.72 | 19 | 9 | 2 |
| 64 | At-Taghabun | 241 | 139 | 106 | 0.50 | 29.76 | 18 | 4 | 2 |
| 65 | At-Talaq | 287 | 161 | 116 | 0.49 | 45.65 | 19 | 4 | 2 |
| 66 | At-Tahrim | 249 | 151 | 117 | 0.44 | 39.57 | 19 | 3 | 2 |
| 67 | Al-Mulk | 333 | 186 | 143 | 0.46 | 20.93 | 18 | 17 | 2 |
| 68 | Al-Qalam | 300 | 185 | 142 | 0.42 | 12.54 | 19 | 5 | 2 |
| 69 | Al-Haqqah | 258 | 157 | 115 | 0.44 | 15.11 | 18 | 5 | 2 |
| 70 | Al-Ma'arij | 218 | 142 | 116 | 0.37 | 12.90 | 18 | 5 | 2 |
| 71 | Nuh | 226 | 137 | 106 | 0.46 | 14.57 | 17 | 17 | 2 |
| 72 | Al-Jinn | 285 | 166 | 125 | 0.46 | 21.81 | 19 | 2 | 2 |
| 73 | Al-Muzzammil | 200 | 121 | 92 | 0.40 | 47.13 | 19 | 5 | 2 |
| 74 | Al-Muddaththir | 255 | 155 | 125 | 0.42 | 37.25 | 20 | 5 | 2 |
| 75 | Al-Qiyamah | 164 | 102 | 82 | 0.43 | 9.64 | 17 | 5 | 2 |
| 76 | Al-Insan | 244 | 172 | 146 | 0.35 | 13.15 | 18 | 6 | 2 |
| 77 | Al-Mursalat | 181 | 114 | 94 | 0.45 | 20.00 | 16 | 5 | 2 |
| 78 | An-Naba | 173 | 120 | 100 | 0.35 | 13.94 | 19 | 5 | 2 |
| 79 | An-Nazi'at | 179 | 121 | 98 | 0.35 | 6.69 | 19 | 5 | 2 |
| 80 | 'Abasa | 133 | 105 | 94 | 0.19 | 5.28 | 15 | 5 | 2 |
| 81 | At-Takwir | 104 | 68 | 58 | 0.41 | 6.34 | 14 | 5 | 2 |
| 82 | Al-Infitar | 80 | 52 | 41 | 0.36 | 7.63 | 16 | 5 | 2 |
| 83 | Al-Mutaffifin | 169 | 98 | 70 | 0.48 | 9.11 | 17 | 8 | 2 |
| 84 | Al-Inshiqaq | 108 | 75 | 57 | 0.33 | 8.06 | 18 | 5 | 2 |
| 85 | Al-Buruj | 109 | 69 | 55 | 0.36 | 12.07 | 15 | 5 | 2 |
| 86 | At-Tariq | 61 | 42 | 32 | 0.32 | 4.00 | 12 | 5 | 2 |
| 87 | Al-A'la | 72 | 58 | 56 | 0.15 | 7.00 | 17 | 5 | 2 |
| 88 | Al-Ghashiyah | 92 | 68 | 59 | 0.28 | 6.40 | 14 | 5 | 2 |
| 89 | Al-Fajr | 137 | 89 | 69 | 0.41 | 12.10 | 18 | 5 | 2 |
| 90 | Al-Balad | 82 | 52 | 40 | 0.28 | 5.07 | 18 | 5 | 2 |
| 91 | Ash-Shams | 54 | 45 | 42 | 0.20 | 6.00 | 10 | 5 | 1 |
| 92 | Al-Layl | 71 | 52 | 42 | 0.33 | 6.07 | 14 | 5 | 1 |
| 93 | Ad-Duhaa | 40 | 31 | 27 | 0.30 | 4.35 | 10 | 1 | 1 |
| 94 | Ash-Sharh | 27 | 20 | 18 | 0.20 | 2.73 | 11 | 5 | 1 |
| 95 | At-Tin | 34 | 32 | 31 | 0.08 | 8.00 | 4 | 5 | 1 |
| 96 | Al-'Alaq | 73 | 42 | 31 | 0.46 | 5.33 | 17 | 5 | 1 |
| 97 | Al-Qadr | 30 | 20 | 18 | 0.31 | 6.06 | 10 | 11 | 1 |
| 98 | Al-Bayyinah | 94 | 57 | 41 | 0.42 | 19.13 | 16 | 5 | 1 |
| 99 | Az-Zalzalah | 36 | 25 | 16 | 0.39 | 8.46 | 8 | 10 | 1 |
| 100 | Al-'Adiyat | 41 | 31 | 28 | 0.18 | 4.00 | 12 | 5 | 1 |
| 101 | Al-Qari'ah | 36 | 23 | 17 | 0.38 | 5.00 | 7 | 5 | 1 |
| 102 | At-Takathur | 28 | 16 | 11 | 0.49 | 5.43 | 5 | 17 | 1 |
| 103 | Al-'Asr | 14 | 11 | 9 | 0.31 | 6.00 | 9 | 0 | 1 |
| 104 | Al-Humazah | 33 | 27 | 25 | 0.15 | 3.26 | 11 | 5 | 1 |
| 105 | Al-Fil | 23 | 19 | 18 | 0.12 | 5.18 | 5 | 8 | 1 |
| 106 | Quraysh | 17 | 14 | 14 | — | 4.00 | 5 | 5 | 1 |
| 107 | Al-Ma'un | 25 | 18 | 16 | 0.34 | 4.05 | 3 | 5 | 1 |
| 108 | Al-Kawthar | 10 | 8 | 8 | — | 2.00 | 10 | 17 | 1 |
| 109 | Al-Kafirun | 26 | 10 | 6 | 0.87 | 5.07 | 10 | 1 | 1 |
| 110 | An-Nasr | 19 | 17 | 16 | 0.13 | 6.00 | 4 | 2 | 1 |
| 111 | Al-Masad | 23 | 19 | 18 | 0.12 | 4.32 | 8 | 6 | 1 |
| 112 | Al-Ikhlas | 15 | 9 | 6 | 0.41 | 4.19 | 4 | 19 | 1 |
| 113 | Al-Falaq | 23 | 11 | 8 | 0.49 | 4.11 | 9 | 5 | 1 |
| 114 | An-Nas | 20 | 11 | 10 | 0.46 | 3.56 | 8 | 5 | 1 |

## 5. Caveats

- **Roots.** The `root` field is the corpus's own morphological annotation; particles and some function words carry no root and are counted as `rootless_token_count`, not as roots.
- **Semantic fields.** Tags come from the corpus's own `semantic_fields` list (WordNet + classical-lexicography derived); a word may carry several or none. Entropy is over tagged occurrences.
- **Clusters.** Cluster ids come from `verse_clusters.json` (20 clusters over the 6,236 verses). A cluster id of `-1` (unassigned) is excluded from the distribution.
- **Qiraat.** Only the Hafs-baseline *differences* are stored in the corpus, so the count is a lower bound on transmission variation.

## 6. What This Does NOT Establish

Root counts, field entropies and cluster distributions describe the *annotation files*, not the Quran. A high root-graph spectral radius means the corpus's own root annotations co-occur densely in that surah; it is not a theological or semantic claim.


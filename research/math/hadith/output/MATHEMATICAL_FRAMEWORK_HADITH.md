# Mathematical Framework of the Hadith Corpus

This document is **generated** from the hadith corpus by `research/math/hadith`. Every number below is computed from the stored text and isnad chains; nothing is hand-entered. The corpus is the 15152-hadith set from sahih_bukhari, sahih_muslim.

## 0. What this is, and what it is not

This is a *descriptive* framework: it measures the text. It does not claim to establish authenticity, meaning, or any theological proposition. Layers are tiered `ENGINE` when they are a fixed rule applied to the stored text.

## 1. Corpus totals (computed)

- Hadiths: **15,152**
- Words: **1,108,441**
- Letters (28-letter alphabet): **4,019,328**
- Books (frameworks): **155**

## 2. Invariants

**155/155** frameworks pass every structural invariant (measure decomposition, entropy bounds, Gershgorin bound on the narrator-graph spectral radius, probabilities summing to one).

## 3. Aggregate statistics

- Zipf exponent γ over vocabulary: fitted for 155 books, mean **0.817** (range 0.531 … 1.069)
- Narrator-graph spectral radius ρ: range 2.000 … 41.416; 60,954 narrator edges in total
- Isnad: mean chain length **3.19**, 418 zero-length chains, name-parse quality **100.0%** (see caveat §5)

## 4. Per-book frameworks

| book | hadiths | words | types | γ | mean isnad | ρ (narrators) | verse links |
|---|---:|---:|---:|---:|---:|---:|---:|
| sahih_bukhari #0 | 311 | 35,827 | 6,528 | 0.91 | 3.72 | 19.23 | 12 |
| sahih_bukhari #1 | 7 | 1,647 | 808 | 0.63 | 3.71 | 4.00 | 3 |
| sahih_bukhari #2 | 51 | 3,474 | 1,155 | 0.74 | 4.29 | 7.72 | 10 |
| sahih_bukhari #3 | 76 | 6,101 | 1,911 | 0.74 | 4.43 | 8.01 | 8 |
| sahih_bukhari #4 | 113 | 6,673 | 1,810 | 0.81 | 4.17 | 11.86 | 7 |
| sahih_bukhari #5 | 46 | 2,529 | 759 | 0.83 | 4.33 | 13.40 | 3 |
| sahih_bukhari #6 | 37 | 2,254 | 785 | 0.77 | 4.27 | 14.74 | 6 |
| sahih_bukhari #7 | 15 | 1,619 | 674 | 0.71 | 4.53 | 9.51 | 3 |
| sahih_bukhari #8 | 167 | 11,115 | 2,881 | 0.80 | 3.94 | 13.82 | 7 |
| sahih_bukhari #9 | 77 | 5,017 | 1,434 | 0.81 | 4.16 | 8.45 | 3 |
| sahih_bukhari #10 | 266 | 17,439 | 3,485 | 0.90 | 4.19 | 23.18 | 5 |
| sahih_bukhari #11 | 65 | 4,099 | 1,208 | 0.80 | 3.83 | 7.63 | 5 |
| sahih_bukhari #12 | 6 | 467 | 248 | 0.60 | 3.83 | 4.14 | 3 |
| sahih_bukhari #13 | 37 | 2,623 | 856 | 0.80 | 4.14 | 6.93 | 4 |
| sahih_bukhari #14 | 15 | 744 | 333 | 0.69 | 3.80 | 4.70 | 2 |
| sahih_bukhari #15 | 34 | 2,476 | 751 | 0.82 | 4.15 | 10.08 | 4 |
| sahih_bukhari #16 | 24 | 2,290 | 603 | 0.92 | 4.50 | 6.93 | 2 |
| sahih_bukhari #17 | 13 | 648 | 257 | 0.75 | 4.00 | 5.00 | 2 |
| sahih_bukhari #18 | 39 | 2,112 | 591 | 0.86 | 3.74 | 6.30 | 3 |
| sahih_bukhari #19 | 63 | 4,319 | 1,261 | 0.80 | 3.41 | 7.29 | 5 |
| sahih_bukhari #20 | 9 | 505 | 202 | 0.77 | 3.00 | 4.19 | 3 |
| sahih_bukhari #21 | 27 | 2,077 | 754 | 0.74 | 3.26 | 6.59 | 2 |
| sahih_bukhari #22 | 14 | 1,258 | 463 | 0.78 | 3.21 | 4.41 | 1 |
| sahih_bukhari #23 | 148 | 11,341 | 2,622 | 0.85 | 3.05 | 12.12 | 11 |
| sahih_bukhari #24 | 112 | 8,917 | 2,253 | 0.83 | 3.16 | 9.44 | 7 |
| sahih_bukhari #25 | 247 | 16,760 | 3,234 | 0.92 | 2.93 | 17.74 | 7 |
| sahih_bukhari #26 | 30 | 2,296 | 857 | 0.73 | 2.90 | 5.17 | 7 |
| sahih_bukhari #27 | 15 | 971 | 360 | 0.78 | 3.47 | 5.51 | 3 |
| sahih_bukhari #28 | 46 | 3,221 | 1,060 | 0.75 | 2.89 | 5.31 | 4 |
| sahih_bukhari #29 | 24 | 1,514 | 562 | 0.75 | 3.29 | 5.46 | 2 |
| sahih_bukhari #30 | 112 | 7,398 | 1,728 | 0.88 | 3.28 | 10.27 | 5 |
| sahih_bukhari #31 | 6 | 442 | 206 | 0.68 | 3.00 | 3.53 | 2 |
| sahih_bukhari #32 | 11 | 693 | 289 | 0.73 | 3.09 | 4.32 | 2 |
| sahih_bukhari #33 | 21 | 1,615 | 498 | 0.85 | 3.62 | 5.46 | 2 |
| sahih_bukhari #34 | 184 | 11,826 | 2,845 | 0.80 | 3.09 | 19.34 | 8 |
| sahih_bukhari #35 | 16 | 909 | 259 | 0.91 | 3.31 | 7.85 | 1 |
| sahih_bukhari #36 | 3 | 197 | 122 | 0.53 | 3.00 | 3.00 | 1 |
| sahih_bukhari #37 | 25 | 1,948 | 803 | 0.68 | 3.08 | 4.30 | 3 |
| sahih_bukhari #38 | 3 | 198 | 82 | 0.70 | 2.33 | 2.00 | 2 |
| sahih_bukhari #39 | 9 | 1,213 | 598 | 0.63 | 2.89 | 3.26 | 3 |
| sahih_bukhari #40 | 18 | 1,850 | 746 | 0.70 | 3.56 | 4.32 | 3 |
| sahih_bukhari #41 | 28 | 2,200 | 862 | 0.70 | 3.36 | 5.36 | 4 |
| sahih_bukhari #42 | 31 | 2,316 | 790 | 0.77 | 3.68 | 5.47 | 4 |
| sahih_bukhari #43 | 24 | 1,724 | 648 | 0.72 | 3.29 | 5.60 | 5 |
| sahih_bukhari #44 | 15 | 1,166 | 481 | 0.71 | 3.27 | 4.70 | 2 |
| sahih_bukhari #45 | 15 | 1,295 | 461 | 0.80 | 4.07 | 6.00 | 3 |
| sahih_bukhari #46 | 43 | 3,341 | 1,245 | 0.69 | 3.12 | 5.63 | 3 |
| sahih_bukhari #47 | 22 | 1,791 | 744 | 0.67 | 3.09 | 5.37 | 4 |
| sahih_bukhari #48 | 8 | 492 | 227 | 0.68 | 2.12 | 3.00 | 1 |
| sahih_bukhari #49 | 41 | 2,751 | 863 | 0.79 | 3.05 | 5.13 | 4 |
| sahih_bukhari #50 | 6 | 639 | 263 | 0.74 | 2.67 | 3.65 | 1 |
| sahih_bukhari #51 | 68 | 5,032 | 1,505 | 0.77 | 3.29 | 7.29 | 6 |
| sahih_bukhari #52 | 50 | 4,906 | 1,631 | 0.74 | 3.42 | 6.19 | 6 |
| sahih_bukhari #53 | 20 | 2,105 | 872 | 0.68 | 2.80 | 3.00 | 3 |
| sahih_bukhari #54 | 24 | 3,835 | 1,476 | 0.70 | 3.00 | 4.73 | 5 |
| sahih_bukhari #55 | 44 | 3,373 | 1,129 | 0.76 | 3.43 | 6.16 | 7 |
| sahih_bukhari #56 | 294 | 21,936 | 4,992 | 0.81 | 3.22 | 11.58 | 13 |
| sahih_bukhari #57 | 63 | 6,378 | 2,139 | 0.71 | 3.05 | 5.41 | 8 |
| sahih_bukhari #58 | 30 | 2,989 | 1,177 | 0.69 | 3.20 | 6.16 | 6 |
| sahih_bukhari #59 | 131 | 8,643 | 2,321 | 0.80 | 3.32 | 11.16 | 6 |
| sahih_bukhari #60 | 154 | 14,458 | 3,876 | 0.79 | 3.50 | 15.93 | 9 |
| sahih_bukhari #61 | 151 | 11,423 | 3,223 | 0.76 | 3.19 | 7.53 | 8 |
| sahih_bukhari #62 | 120 | 10,234 | 2,794 | 0.79 | 3.17 | 8.63 | 9 |
| sahih_bukhari #63 | 172 | 15,262 | 4,133 | 0.78 | 3.16 | 16.79 | 12 |
| sahih_bukhari #64 | 488 | 44,734 | 9,193 | 0.84 | 3.15 | 23.54 | 13 |
| sahih_bukhari #65 | 499 | 43,363 | 8,890 | 0.85 | 3.22 | 25.03 | 14 |
| sahih_bukhari #66 | 87 | 6,019 | 1,684 | 0.81 | 3.29 | 9.59 | 7 |
| sahih_bukhari #67 | 183 | 13,494 | 3,299 | 0.83 | 3.38 | 25.48 | 9 |
| sahih_bukhari #68 | 95 | 6,622 | 1,789 | 0.84 | 3.06 | 9.11 | 6 |
| sahih_bukhari #69 | 22 | 1,878 | 736 | 0.72 | 3.45 | 4.87 | 5 |
| sahih_bukhari #70 | 95 | 6,083 | 1,735 | 0.80 | 3.40 | 9.40 | 4 |
| sahih_bukhari #71 | 9 | 568 | 269 | 0.67 | 3.11 | 3.09 | 1 |
| sahih_bukhari #72 | 69 | 4,387 | 1,263 | 0.83 | 3.46 | 7.87 | 2 |
| sahih_bukhari #73 | 30 | 1,888 | 635 | 0.80 | 3.27 | 5.56 | 3 |
| sahih_bukhari #74 | 65 | 3,754 | 1,128 | 0.79 | 3.08 | 6.28 | 6 |
| sahih_bukhari #75 | 37 | 2,871 | 969 | 0.76 | 3.27 | 5.28 | 5 |
| sahih_bukhari #76 | 93 | 6,536 | 1,817 | 0.80 | 3.32 | 9.45 | 5 |
| sahih_bukhari #77 | 185 | 10,781 | 2,605 | 0.83 | 3.10 | 13.38 | 8 |
| sahih_bukhari #78 | 250 | 16,678 | 3,901 | 0.80 | 3.31 | 13.84 | 12 |
| sahih_bukhari #79 | 75 | 5,560 | 1,739 | 0.74 | 3.33 | 7.91 | 7 |
| sahih_bukhari #80 | 106 | 7,543 | 2,071 | 0.81 | 3.17 | 10.29 | 7 |
| sahih_bukhari #81 | 181 | 12,480 | 2,988 | 0.84 | 3.22 | 12.09 | 9 |
| sahih_bukhari #82 | 26 | 1,839 | 727 | 0.71 | 3.58 | 8.63 | 5 |
| sahih_bukhari #83 | 84 | 5,759 | 1,702 | 0.78 | 3.33 | 8.26 | 9 |
| sahih_bukhari #84 | 15 | 1,343 | 526 | 0.72 | 3.53 | 4.81 | 3 |
| sahih_bukhari #85 | 47 | 2,832 | 946 | 0.77 | 3.34 | 8.34 | 4 |
| sahih_bukhari #86 | 81 | 6,321 | 1,767 | 0.82 | 3.22 | 9.51 | 8 |
| sahih_bukhari #87 | 55 | 3,880 | 1,284 | 0.75 | 2.93 | 6.27 | 6 |
| sahih_bukhari #88 | 21 | 2,000 | 773 | 0.71 | 2.95 | 5.32 | 3 |
| sahih_bukhari #89 | 13 | 844 | 440 | 0.59 | 2.77 | 4.00 | 2 |
| sahih_bukhari #90 | 28 | 2,189 | 842 | 0.73 | 3.32 | 6.06 | 4 |
| sahih_bukhari #91 | 61 | 5,530 | 1,546 | 0.83 | 3.03 | 7.03 | 5 |
| sahih_bukhari #92 | 83 | 5,482 | 1,746 | 0.76 | 3.16 | 7.61 | 10 |
| sahih_bukhari #93 | 84 | 6,530 | 2,017 | 0.76 | 3.12 | 7.94 | 10 |
| sahih_bukhari #94 | 20 | 1,374 | 545 | 0.72 | 3.10 | 4.52 | 5 |
| sahih_bukhari #95 | 21 | 1,494 | 647 | 0.66 | 3.14 | 4.42 | 4 |
| sahih_bukhari #96 | 97 | 7,597 | 2,371 | 0.74 | 3.14 | 8.47 | 12 |
| sahih_bukhari #97 | 188 | 15,907 | 3,852 | 0.84 | 3.33 | 15.70 | 10 |
| sahih_muslim #0 | 344 | 21,648 | 3,438 | 0.93 | 1.48 | 15.79 | 7 |
| sahih_muslim #1 | 436 | 38,348 | 5,489 | 1.00 | 3.35 | 36.40 | 13 |
| sahih_muslim #2 | 143 | 8,697 | 1,724 | 0.94 | 3.43 | 19.57 | 7 |
| sahih_muslim #3 | 157 | 9,948 | 1,882 | 0.96 | 3.25 | 18.11 | 6 |
| sahih_muslim #4 | 321 | 20,370 | 2,970 | 1.02 | 3.25 | 22.16 | 7 |
| sahih_muslim #5 | 396 | 25,913 | 3,895 | 1.00 | 3.31 | 23.25 | 6 |
| sahih_muslim #6 | 377 | 23,806 | 3,447 | 1.03 | 3.10 | 20.81 | 9 |
| sahih_muslim #7 | 93 | 5,194 | 1,175 | 0.91 | 3.60 | 17.87 | 5 |
| sahih_muslim #8 | 22 | 1,529 | 597 | 0.75 | 3.18 | 5.50 | 3 |
| sahih_muslim #9 | 19 | 1,197 | 429 | 0.78 | 2.95 | 4.96 | 2 |
| sahih_muslim #10 | 29 | 2,824 | 789 | 0.89 | 3.17 | 5.17 | 3 |
| sahih_muslim #11 | 135 | 9,039 | 1,816 | 0.94 | 3.31 | 12.87 | 5 |
| sahih_muslim #12 | 229 | 18,367 | 3,378 | 0.94 | 3.29 | 17.05 | 11 |
| sahih_muslim #13 | 285 | 18,080 | 2,449 | 1.06 | 2.99 | 15.20 | 9 |
| sahih_muslim #14 | 11 | 635 | 212 | 0.86 | 3.36 | 5.58 | 3 |
| sahih_muslim #15 | 583 | 39,670 | 4,986 | 1.06 | 2.97 | 41.42 | 9 |
| sahih_muslim #16 | 168 | 10,979 | 2,123 | 0.95 | 3.01 | 12.93 | 5 |
| sahih_muslim #17 | 84 | 5,658 | 1,223 | 0.94 | 3.15 | 14.01 | 3 |
| sahih_muslim #18 | 86 | 8,196 | 1,900 | 0.91 | 2.85 | 9.83 | 6 |
| sahih_muslim #19 | 27 | 2,342 | 678 | 0.85 | 3.00 | 6.56 | 4 |
| sahih_muslim #20 | 30 | 2,130 | 595 | 0.88 | 3.00 | 9.25 | 2 |
| sahih_muslim #21 | 158 | 7,695 | 1,178 | 1.07 | 2.80 | 11.98 | 3 |
| sahih_muslim #22 | 178 | 11,015 | 2,024 | 0.97 | 3.01 | 13.46 | 8 |
| sahih_muslim #23 | 23 | 1,208 | 412 | 0.81 | 2.61 | 4.46 | 3 |
| sahih_muslim #24 | 41 | 2,367 | 582 | 0.93 | 2.85 | 5.72 | 2 |
| sahih_muslim #25 | 31 | 2,235 | 650 | 0.86 | 3.06 | 6.58 | 2 |
| sahih_muslim #26 | 17 | 1,181 | 402 | 0.82 | 3.59 | 5.79 | 1 |
| sahih_muslim #27 | 88 | 5,934 | 1,295 | 0.93 | 3.02 | 11.25 | 4 |
| sahih_muslim #28 | 56 | 4,463 | 1,178 | 0.84 | 3.00 | 7.12 | 1 |
| sahih_muslim #29 | 70 | 5,242 | 1,283 | 0.89 | 2.74 | 9.07 | 6 |
| sahih_muslim #30 | 28 | 1,737 | 546 | 0.83 | 3.25 | 6.22 | 2 |
| sahih_muslim #31 | 19 | 1,684 | 562 | 0.80 | 3.16 | 6.15 | 5 |
| sahih_muslim #32 | 178 | 18,890 | 4,059 | 0.87 | 2.96 | 12.14 | 10 |
| sahih_muslim #33 | 257 | 16,769 | 2,951 | 0.95 | 3.03 | 18.21 | 11 |
| sahih_muslim #34 | 92 | 5,368 | 1,200 | 0.93 | 2.79 | 6.88 | 1 |
| sahih_muslim #35 | 59 | 3,568 | 881 | 0.90 | 3.07 | 6.73 | 3 |
| sahih_muslim #36 | 255 | 15,481 | 2,567 | 0.99 | 2.82 | 17.55 | 3 |
| sahih_muslim #37 | 184 | 10,317 | 1,849 | 0.99 | 2.82 | 12.45 | 8 |
| sahih_muslim #38 | 59 | 4,123 | 1,014 | 0.89 | 2.92 | 7.12 | 3 |
| sahih_muslim #39 | 210 | 13,314 | 2,389 | 0.96 | 3.13 | 24.76 | 7 |
| sahih_muslim #40 | 23 | 1,082 | 292 | 0.91 | 3.30 | 7.36 | 1 |
| sahih_muslim #41 | 10 | 548 | 176 | 0.87 | 4.40 | 6.67 | 0 |
| sahih_muslim #42 | 40 | 2,453 | 614 | 0.93 | 2.83 | 7.54 | 2 |
| sahih_muslim #43 | 217 | 15,234 | 2,962 | 0.93 | 2.95 | 16.27 | 9 |
| sahih_muslim #44 | 324 | 26,741 | 4,587 | 0.95 | 3.11 | 26.76 | 11 |
| sahih_muslim #45 | 210 | 12,840 | 2,330 | 0.95 | 3.10 | 31.96 | 9 |
| sahih_muslim #46 | 52 | 3,899 | 1,041 | 0.87 | 3.19 | 7.62 | 5 |
| sahih_muslim #47 | 29 | 1,851 | 559 | 0.83 | 2.69 | 4.79 | 4 |
| sahih_muslim #48 | 124 | 7,814 | 1,580 | 0.95 | 3.06 | 14.94 | 8 |
| sahih_muslim #49 | 15 | 1,125 | 464 | 0.72 | 3.00 | 4.37 | 1 |
| sahih_muslim #50 | 63 | 6,397 | 1,783 | 0.82 | 3.10 | 8.91 | 6 |
| sahih_muslim #51 | 21 | 1,749 | 635 | 0.76 | 2.57 | 4.37 | 4 |
| sahih_muslim #52 | 79 | 5,328 | 1,265 | 0.90 | 3.06 | 9.46 | 5 |
| sahih_muslim #53 | 102 | 7,217 | 1,618 | 0.90 | 3.06 | 15.12 | 3 |
| sahih_muslim #54 | 158 | 13,235 | 2,869 | 0.89 | 3.10 | 17.11 | 8 |
| sahih_muslim #55 | 79 | 6,195 | 1,768 | 0.80 | 3.19 | 12.03 | 4 |
| sahih_muslim #56 | 39 | 2,501 | 798 | 0.81 | 3.23 | 11.59 | 2 |

## 5. Caveats

- **Isnad layer.** Chain entries are stored as raw strings and carry the transmitted-form prefix (`: حَدَّثَنَا …`). Names are normalised by stripping diacritics only, so the same narrator may appear under more than one node. The narrator graph is therefore a *lower bound* on the true transmission network, not a canonical one. This is why H4 is reported with a parse-quality figure.
- **Vocabulary layer.** Tokenisation is whitespace-splitting of the diacritised Arabic with combining marks removed; it is not a morphological segmentation. Type counts are consequently larger than a stemmed count would give.
- **Verse linkage.** Uses the corpus's `all_related_verses` field verbatim; where the corpus records no link, none is inferred.
- **Zero-length chains** are counted, not dropped: they are a property of the corpus (the text itself does not always carry an explicit isnad), and dropping them would bias the measure.

## 6. What This Does NOT Establish

A high narrator-graph spectral radius or a low Zipf exponent is a fact about the *digitised text and its metadata*, not about the religion, the authenticity of any narration, or the meaning of any passage. Nothing in this framework grades, ranks, or authenticates hadith; the `grade` field is carried through verbatim from the source and is not computed here.

